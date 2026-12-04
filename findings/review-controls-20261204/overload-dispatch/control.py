import json
import sys
from pathlib import Path

from oracle.chains.polkadot import ContractsNodeChain
from oracle.runner import DifferentialRunner
from oracle.spec import load_test_spec

root = Path(__file__).resolve().parent
mode = sys.argv[1]
original = ContractsNodeChain._encode_message
records = []


def encode(self, message, args):
    if mode == "legacy":
        values = self._encode_args_dict(message.get("args", []), args)
        data = self.contract.metadata.generate_message_data(
            name=message["label"], args=values
        )
    else:
        data = original(self, message, args)
    records.append(
        {
            "label": message["label"],
            "arity": len(args),
            "selected_selector": message["selector"],
            "input": data.to_hex(),
        }
    )
    return data


ContractsNodeChain._encode_message = encode
report = DifferentialRunner(
    load_test_spec(str(root / "original_spec.json")),
    workdir=str(root / (mode + "-control-work")),
).run()
(root / (mode + "-control.report.json")).write_text(json.dumps(report, indent=2))
(root / (mode + "-control.inputs.json")).write_text(json.dumps(records, indent=2))
print(mode, report["verdict"])
print(json.dumps(records, indent=2))
print(
    [
        (
            s["function"],
            s["evm"]["dry_run"]["return_value"],
            s["polkadot"]["dry_run"]["return_value"],
        )
        for s in report["steps"]
    ]
)
