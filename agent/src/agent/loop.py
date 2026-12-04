"""Hunt loop orchestration: generate -> run -> triage -> minimize -> dedup."""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from typing import Any

from .config import AgentConfig
from .corpus import spec_id
from .executor import (
    Executor,
    OracleRunner,
    divergence_kinds,
    divergence_signatures,
    earliest_signature,
)
from .generator import generate_spec, validate_spec_dict
from .hypotheses import load_notebook, summary_counts
from .llm import ChatClient, LLMClient, LLMError, NullChatClient
from .minimize import ReduceConfig, minimize
from .mutate import llm_mutants, programmatic_mutants
from .preflight import invalid_report, preflight
from .reflect import reflect_notebook
from .seeds import Seed, load_seeds, pick_seed
from .stop import LoopState, StopPolicy
from .store import FindingStore, fingerprint
from .triage import triage_report

# Ranking used to pick a batch round's headline outcome.
_CATEGORY_RANK = {
    "error": 0,
    "invalid_probe": 0,
    "pass": 1,
    "oracle_artifact": 2,
    "known_semantic": 3,
    "bug_candidate": 4,
}


class HuntLoop:
    def __init__(
        self,
        cfg: AgentConfig,
        *,
        client: ChatClient | None = None,
        executor: OracleRunner | None = None,
        store: FindingStore | None = None,
        rng_seed: int | None = None,
        log: Callable[[str], None] = print,
    ):
        self.cfg = cfg
        self.client = client or (
            LLMClient(cfg) if cfg.requires_llm() else NullChatClient()
        )
        self.executor = executor or Executor(
            cfg.parallel, execution_mode=cfg.execution_mode
        )
        self.store = store or FindingStore(cfg.findings_dir)
        self.rng = random.Random(rng_seed)
        self.log = log

    def _same_witness(
        self, original_report: dict[str, Any], candidate_report: dict[str, Any]
    ) -> bool:
        """Post-minimization acceptance under the configured predicate."""
        if self.cfg.predicate == "signature":
            sig = earliest_signature(original_report)
            return sig is not None and earliest_signature(candidate_report) == sig
        return divergence_kinds(original_report) <= divergence_kinds(candidate_report)

    def _known_witness(self, report: dict[str, Any]) -> bool:
        """Tier-1 dedup: cheapest possible check — is this report's earliest
        signature already a stored finding's? Skips the minimize spend."""
        sig = earliest_signature(report)
        return sig is not None and sig in self.store.known_signatures()

    def _is_resolved(self, seed_id: str) -> bool:
        """A seed is resolved when it has hypotheses and none are open."""
        nb = load_notebook(self.store.root, seed_id)
        return bool(nb["hypotheses"]) and all(
            h["status"] != "open" for h in nb["hypotheses"]
        )

    def _generate(self, seed, notebook: dict[str, Any]) -> dict[str, Any]:
        if self.cfg.generation_backend == "template":
            from .template_generator import generate_template_spec

            return generate_template_spec(
                seed,
                self.rng,
                recent_probes=self.store.recent_probes(),
                notebook=notebook,
            )
        return generate_spec(self.client, seed, self.store.recent_probes(), notebook)

    def _feedback(
        self,
        seed: Seed,
        notebook: dict[str, Any],
        spec: dict[str, Any],
        report: dict[str, Any],
        phase_ms: dict[str, float],
        *,
        mutation: bool = False,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """Keep feedback decisions tied to the archived input and evidence."""
        reference = spec.get("profile", "legacy") == "reference"
        prior = self.store.matching_assessment(spec, report) if reference else None
        if (
            prior
            and self.cfg.triage_backend == "llm"
            and prior["triage"].get("triage_deferred")
        ):
            prior = None
        t0 = time.perf_counter()
        triage = (
            dict(prior["triage"])
            if prior
            else triage_report(
                self.client, spec, report, backend=self.cfg.triage_backend
            )
        )
        phase_ms["triage_ms"] = (
            phase_ms.get("triage_ms", 0.0) + (time.perf_counter() - t0) * 1000.0
        )
        report["triage"] = triage
        feedback = {
            "triage": "reused_exact_evidence" if prior else "fresh",
            "source_probe_id": prior["probe_id"] if prior else None,
            "reflection": "disabled",
        }
        open_question = any(h["status"] == "open" for h in notebook["hypotheses"])
        relevant = (
            report.get("verdict") == "DIVERGENCE"
            and triage["category"] == "bug_candidate"
        ) or (report.get("verdict") == "PASS" and open_question)
        if not reference:
            relevant = triage["category"] != "error" and not report.get("preflight")
            if mutation:
                relevant = relevant and report.get("verdict") == "DIVERGENCE"
        prior_reflection = (prior or {}).get("feedback") or {}
        if (
            prior
            and not open_question
            and prior_reflection.get("reflection")
            in ("reviewed", "repeated_evidence_no_open_question")
        ):
            relevant = False
            feedback["reflection"] = "repeated_evidence_no_open_question"
        elif not relevant:
            feedback["reflection"] = "no_relevant_question"
        report["feedback"] = feedback
        if relevant and self.cfg.reflect != "never":
            t0 = time.perf_counter()
            notebook = reflect_notebook(
                self.client, self.store.root, seed, spec, report, triage, log=self.log
            )
            phase_ms["reflect_ms"] = (
                phase_ms.get("reflect_ms", 0.0) + (time.perf_counter() - t0) * 1000.0
            )
            if feedback["reflection"] != "failed":
                feedback["reflection"] = "reviewed"
        report["feedback"] = feedback
        return triage, notebook

    def _corpus_feedback(
        self,
        seed_id: str,
        spec: dict[str, Any],
        report: dict[str, Any],
        category: str,
        origin: str,
        parent: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        corpus = self.store.corpus
        outcome = None
        energy_before = parent["energy"] if parent else None
        if parent:
            outcome = corpus.classify_offspring(
                parent=parent, spec=spec, report=report, category=category
            )
            corpus.record_offspring(parent["id"], outcome)
        known = (
            fingerprint(divergence_signatures(report))
            in self.store.known_fingerprints()
        )
        entry = corpus.admit(
            spec=spec,
            report=report,
            seed_id=seed_id,
            parent_id=parent["id"] if parent else None,
            origin=origin,
            category=category,
            known_finding=known,
            admit_all=self.cfg.admission == "off",
        )
        if entry:
            self.log(f"[corpus] admitted {entry['id']} ({entry['admitted_by']})")
        retained = next((e for e in corpus.entries() if e["id"] == spec_id(spec)), None)
        return {
            "entry_id": retained["id"] if retained else None,
            "admitted_by": entry["admitted_by"] if entry else None,
            "mutation_eligible": retained.get("mutation_eligible", True)
            if retained
            else False,
            "disposition": "known_finding" if known else category,
            "offspring_outcome": outcome,
            "parent_energy_before": energy_before,
            "parent_energy_after": parent["energy"] if parent else None,
        }

    def round(self, only_seeds: list[str] | None = None) -> dict[str, Any]:
        """One generate-run-triage-reflect cycle. Returns a probe summary."""
        t_round = time.perf_counter()
        phase_ms: dict[str, float] = {}
        usage_mark = self.client.usage_marker()
        seeds = load_seeds(self.cfg.seeds_dir)
        resolved = {s.id for s in seeds if self._is_resolved(s.id)}
        seed = pick_seed(
            seeds, self.store.seed_stats(), self.rng, only=only_seeds, resolved=resolved
        )
        self.log(f"[seed] {seed.id}: {seed.title}")

        notebook = load_notebook(self.store.root, seed.id)

        # Two-level scheduling: topic level (pick_seed above) -> input level
        # (corpus parent selection). A selected parent produces a whole batch
        # of mutants; no parent (or p_mutate=0) is the generation-only path.
        parent = None
        if self.cfg.p_mutate > 0 and self.rng.random() < self.cfg.p_mutate:
            parent = self.store.corpus.select_parent(seed.id, self.rng)

        if parent is not None:
            return self._mutation_round(seed, notebook, parent, usage_mark, t_round)

        t0 = time.perf_counter()
        try:
            spec = self._generate(seed, notebook)
        except LLMError as e:
            phase_ms["generate_ms"] = (time.perf_counter() - t0) * 1000.0
            self.log(f"[generate] failed: {e}")
            return {
                "seed": seed.id,
                "category": "generation_failed",
                "error": str(e),
                "timing": phase_ms,
                "usage": self.client.usage_since(usage_mark)["totals"],
            }
        phase_ms["generate_ms"] = (time.perf_counter() - t0) * 1000.0
        parent_id = None
        origin = "generated"
        spec["meta"] = {"parent_id": parent_id, "origin": origin}

        self.log(f"[run] {spec.get('name')} ({len(spec.get('steps', []))} steps)")
        t0 = time.perf_counter()
        problems = preflight(spec)
        report = invalid_report(problems) if problems else self.executor.run(spec)
        phase_ms["oracle_ms"] = (time.perf_counter() - t0) * 1000.0
        verdict = report.get("verdict")
        kinds = divergence_kinds(report)
        self.log(f"[run] verdict={verdict} kinds={sorted(kinds) or '-'}")

        triage, notebook = self._feedback(seed, notebook, spec, report, phase_ms)
        category = triage["category"]
        report["triage"] = triage
        self.log(
            f"[triage] {category}: {triage.get('summary', triage.get('rationale'))}"
        )

        phase_ms["round_ms"] = (time.perf_counter() - t_round) * 1000.0
        usage = self.client.usage_since(usage_mark)["totals"]
        corpus_decision = self._corpus_feedback(seed.id, spec, report, category, origin)
        probe_id = self.store.record_probe(
            spec=spec,
            report=report,
            seed_id=seed.id,
            category=category,
            timing=phase_ms,
            usage=usage,
            oracle_runs_total=self.executor.runs,
            llm_calls_total=self.client.calls,
            llm_tokens_total=self.client.usage_totals()["totals"]["total_tokens"],
            parent_id=parent_id,
            origin=origin,
            corpus_decision=corpus_decision,
        )
        self.store.note_seed_result(
            seed.id,
            kinds,
            repeated=report["feedback"]["triage"] == "reused_exact_evidence",
        )

        corpus = self.store.corpus
        corpus.decay()
        corpus.save()

        summary: dict[str, Any] = {
            "seed": seed.id,
            "name": spec.get("name"),
            "verdict": verdict,
            "category": category,
            "kinds": sorted(kinds),
            "parent_id": parent_id,
            "origin": origin,
            "hypotheses_open": sum(
                1 for h in notebook["hypotheses"] if h["status"] == "open"
            ),
            "timing": phase_ms,
            "usage": usage,
        }

        if category == "bug_candidate":
            if self._known_witness(report):
                self.log("[finding] known earliest signature; skipping minimize")
                summary["finding_id"] = None
                phase_ms["round_ms"] = (time.perf_counter() - t_round) * 1000.0
                return summary
            self.log("[minimize] shrinking reproducer ...")
            t0 = time.perf_counter()
            small_spec, minimality = minimize(
                spec,
                report,
                self.executor.run,
                self.client,
                config=ReduceConfig.from_agent_config(self.cfg),
            )
            small_report = self.executor.run(small_spec)
            phase_ms["minimize_ms"] = (time.perf_counter() - t0) * 1000.0
            summary["usage"] = self.client.usage_since(usage_mark)["totals"]
            summary["timing"] = phase_ms
            if self._same_witness(report, small_report):
                finding_id = self.store.add_finding(
                    spec=small_spec,
                    report=small_report,
                    triage=triage,
                    seed_id=seed.id,
                    timing=phase_ms,
                    usage=summary["usage"],
                    oracle_runs_total=self.executor.runs,
                    llm_calls_total=self.client.calls,
                    minimality=minimality,
                    original_spec=spec,
                    origin_probe_id=probe_id,
                )
                if finding_id:
                    self.log(f"[finding] NEW {finding_id}: {triage.get('summary')}")
                    summary["finding_id"] = finding_id
                else:
                    self.log("[finding] duplicate of an existing finding")
                    summary["finding_id"] = None
            else:
                self.log(
                    "[minimize] divergence lost during minimization; kept original"
                )
                finding_id = self.store.add_finding(
                    spec=spec,
                    report=report,
                    triage=triage,
                    seed_id=seed.id,
                    timing=phase_ms,
                    usage=summary["usage"],
                    oracle_runs_total=self.executor.runs,
                    llm_calls_total=self.client.calls,
                    origin_probe_id=probe_id,
                )
                summary["finding_id"] = finding_id
        phase_ms["round_ms"] = (time.perf_counter() - t_round) * 1000.0
        return summary

    def _mutation_round(
        self,
        seed,
        notebook: dict[str, Any],
        parent: dict[str, Any],
        usage_mark: int,
        t_round: float,
    ) -> dict[str, Any]:
        """One mutation round: batch of mutants from a corpus parent.

        Batch shape: free programmatic mutants + one LLM batch-mutation call,
        executed together via `Executor.run_many`. LLM reflect runs per
        divergent mutant, minimize per bug_candidate (fingerprint dedup
        first); discarded invalid LLM mutants are recorded as full probes.
        """
        phase_ms: dict[str, float] = {}
        parent_id = parent["id"]
        parent_spec = parent["spec"]
        corpus = self.store.corpus

        t0 = time.perf_counter()
        prog, prog_failures = programmatic_mutants(
            parent_spec,
            self.rng,
            k=self.cfg.prog_mutants_per_round,
            ops_per_mutant=self.cfg.prog_ops_per_mutant,
        )
        if prog_failures:
            self.log(f"[mutate] {prog_failures} programmatic operator failure(s)")
        for i, m in enumerate(prog):
            m["name"] = f"{parent_spec.get('name', 'mutant')}-p{i}"
        outcome = parent["outcome"]
        outcome_str = (
            f"{outcome.get('verdict')}/{outcome.get('category')} "
            f"kinds={','.join(outcome.get('kinds') or []) or '-'}"
        )
        valid: list[dict[str, Any]] = []
        invalid: list[dict[str, Any]] = []
        if self.cfg.llm_mutants_per_round > 0:
            try:
                valid, invalid = llm_mutants(
                    self.client,
                    parent_spec,
                    outcome_str,
                    seed,
                    notebook,
                    self.cfg.llm_mutants_per_round,
                )
            except LLMError as e:
                self.log(f"[mutate] LLM batch failed: {e}")
        phase_ms["mutate_ms"] = (time.perf_counter() - t0) * 1000.0

        batch = [(m, "mutated_prog") for m in prog] + [
            (m, "mutated_llm") for m in valid
        ]
        self.log(
            f"[mutate] parent {parent_id}: {len(prog)} programmatic + "
            f"{len(valid)} LLM mutants ({len(invalid)} discarded)"
        )
        if not batch:
            self.log("[mutate] empty batch; falling back to generation")
            t0 = time.perf_counter()
            try:
                spec = self._generate(seed, notebook)
            except LLMError as e:
                phase_ms["generate_ms"] = (time.perf_counter() - t0) * 1000.0
                return {
                    "seed": seed.id,
                    "category": "generation_failed",
                    "error": str(e),
                    "timing": phase_ms,
                    "usage": self.client.usage_since(usage_mark)["totals"],
                }
            spec["meta"] = {"parent_id": None, "origin": "generated"}
            batch = [(spec, "generated")]

        for spec, origin in batch:
            spec["meta"] = {"parent_id": parent_id, "origin": origin}

        # Discarded invalid LLM mutants: full probe records (no oracle run),
        # and the parent's energy is penalized per the corpus rules.
        for cand in invalid:
            cand["meta"] = {"parent_id": parent_id, "origin": "mutated_llm"}
            report = {
                **invalid_report([]),
                "validation_problems": validate_spec_dict(cand),
            }
            corpus_decision = self._corpus_feedback(
                seed.id, cand, report, "invalid_probe", "mutated_llm", parent
            )
            self.store.record_probe(
                spec=cand,
                report=report,
                seed_id=seed.id,
                category="invalid_probe",
                parent_id=parent_id,
                origin="mutated_llm",
                oracle_runs_total=self.executor.runs,
                llm_calls_total=self.client.calls,
                llm_tokens_total=self.client.usage_totals()["totals"]["total_tokens"],
                corpus_decision=corpus_decision,
            )

        t0 = time.perf_counter()
        problems = [preflight(s) for s, _ in batch]
        executed = iter(
            self.executor.run_many(
                [s for (s, _), p in zip(batch, problems, strict=True) if not p]
            )
        )
        reports = [invalid_report(p) if p else next(executed) for p in problems]
        phase_ms["oracle_ms"] = (time.perf_counter() - t0) * 1000.0

        triages = []
        per_mutant: list[dict[str, Any]] = []
        probe_ids: list[str] = []
        union_kinds: set[str] = set()
        for (spec, origin), report in zip(batch, reports, strict=True):
            feedback_mark = self.client.usage_marker()
            probe_phase_ms: dict[str, float] = {}
            triage, notebook = self._feedback(
                seed, notebook, spec, report, probe_phase_ms, mutation=True
            )
            triages.append(triage)
            for key, elapsed in probe_phase_ms.items():
                phase_ms[key] = phase_ms.get(key, 0.0) + elapsed
            verdict = report.get("verdict")
            kinds = divergence_kinds(report)
            union_kinds |= kinds
            category = triage["category"]
            self.log(
                f"[run] {spec.get('name')} verdict={verdict} "
                f"kinds={sorted(kinds) or '-'} category={category}"
            )
            corpus_decision = self._corpus_feedback(
                seed.id, spec, report, category, origin, parent
            )
            probe_id = self.store.record_probe(
                spec=spec,
                report=report,
                seed_id=seed.id,
                category=category,
                parent_id=parent_id,
                origin=origin,
                oracle_runs_total=self.executor.runs,
                timing=probe_phase_ms,
                usage=self.client.usage_since(feedback_mark)["totals"],
                llm_calls_total=self.client.calls,
                llm_tokens_total=self.client.usage_totals()["totals"]["total_tokens"],
                corpus_decision=corpus_decision,
            )
            probe_ids.append(probe_id)
            self.store.note_seed_result(
                seed.id,
                kinds,
                repeated=report["feedback"]["triage"] == "reused_exact_evidence",
            )
            per_mutant.append(
                {
                    "probe_id": probe_id,
                    "name": spec.get("name"),
                    "origin": origin,
                    "verdict": verdict,
                    "category": category,
                    "kinds": sorted(kinds),
                }
            )
        corpus.decay()
        corpus.save()

        finding_ids: list[str] = []
        t0 = time.perf_counter()
        for (spec, _), report, triage, probe_id in zip(
            batch, reports, triages, probe_ids, strict=True
        ):
            if triage["category"] != "bug_candidate":
                continue
            if self._known_witness(report):
                self.log(f"[finding] {spec.get('name')} has a known earliest signature")
                continue
            self.log(f"[minimize] shrinking {spec.get('name')} ...")
            small_spec, minimality = minimize(
                spec,
                report,
                self.executor.run,
                self.client,
                config=ReduceConfig.from_agent_config(self.cfg),
            )
            small_report = self.executor.run(small_spec)
            kept_spec, kept_report, kept_minimality = (
                (small_spec, small_report, minimality)
                if self._same_witness(report, small_report)
                else (spec, report, None)
            )
            finding_id = self.store.add_finding(
                spec=kept_spec,
                report=kept_report,
                triage=triage,
                seed_id=seed.id,
                timing=phase_ms,
                usage=self.client.usage_since(usage_mark)["totals"],
                oracle_runs_total=self.executor.runs,
                llm_calls_total=self.client.calls,
                minimality=kept_minimality,
                original_spec=spec,
                origin_probe_id=probe_id,
            )
            if finding_id:
                self.log(f"[finding] NEW {finding_id}: {triage.get('summary')}")
                finding_ids.append(finding_id)
            else:
                self.log("[finding] duplicate of an existing finding")
        phase_ms["minimize_ms"] = (time.perf_counter() - t0) * 1000.0

        phase_ms["round_ms"] = (time.perf_counter() - t_round) * 1000.0
        usage = self.client.usage_since(usage_mark)["totals"]
        best = max(per_mutant, key=lambda m: _CATEGORY_RANK.get(m["category"], 0))
        return {
            "seed": seed.id,
            "name": best["name"],
            "verdict": best["verdict"],
            "category": best["category"],
            "kinds": sorted(union_kinds),
            "parent_id": parent_id,
            "origin": "mutated",
            "mutants": per_mutant,
            "mutants_invalid": len(invalid) + sum(bool(p) for p in problems),
            "finding_id": finding_ids[0] if finding_ids else None,
            "finding_ids": finding_ids,
            "hypotheses_open": sum(
                1 for h in notebook["hypotheses"] if h["status"] == "open"
            ),
            "timing": phase_ms,
            "usage": usage,
        }

    def default_policy(self, max_rounds: int | None = None) -> StopPolicy:
        """Policy from config defaults; callers may build their own instead."""
        return StopPolicy(
            max_rounds=max_rounds,
            oracle_runs_budget=self.cfg.oracle_runs_budget,
            llm_calls_budget=(
                self.cfg.llm_calls_budget if self.cfg.requires_llm() else None
            ),
            saturation_window=self.cfg.saturation_window,
        )

    def hunt(
        self, policy: StopPolicy | None = None, only_seeds: list[str] | None = None
    ) -> dict[str, Any]:
        """Run rounds until the stop policy fires. Returns a hunt summary."""
        if policy is None:
            policy = self.default_policy()
        t_hunt = time.perf_counter()
        state = LoopState()
        findings_before = len(self.store.findings())
        seen_kinds: set[str] = set()
        seeds = load_seeds(self.cfg.seeds_dir)
        prev_counts = summary_counts(
            [load_notebook(self.store.root, s.id) for s in seeds]
        )
        stop = None
        while True:
            state.oracle_runs = self.executor.runs
            state.llm_calls = self.client.calls
            if (reason := policy.check(state)) is not None:
                stop = reason
                break
            summary = self.round(only_seeds=only_seeds)
            state.rounds += 1
            totals = self.client.usage_totals()["totals"]
            self.log(
                f"[budget] llm_calls={self.client.calls}/{policy.llm_calls_budget} "
                f"oracle_runs={self.executor.runs}/{policy.oracle_runs_budget} "
                f"tokens={totals['total_tokens']} cost=${totals['cost_usd']:.6f}"
            )
            kinds = set(summary.get("kinds") or [])
            notebooks = [load_notebook(self.store.root, s.id) for s in seeds]
            counts = summary_counts(notebooks)
            signal = bool(
                summary.get("finding_id") or kinds - seen_kinds or counts != prev_counts
            )
            seen_kinds |= kinds
            prev_counts = counts
            state.signal_history.append(signal)
        notebooks = [load_notebook(self.store.root, s.id) for s in seeds]
        return {
            "rounds": state.rounds,
            "stop_reason": stop,
            "new_findings": len(self.store.findings()) - findings_before,
            "llm_calls": self.client.calls,
            "oracle_runs": self.executor.runs,
            "elapsed_ms": (time.perf_counter() - t_hunt) * 1000.0,
            "usage": self.client.usage_totals(),
            "hypotheses": summary_counts(notebooks),
        }
