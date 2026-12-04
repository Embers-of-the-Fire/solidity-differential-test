pragma solidity >=0.8.0;
contract C { function hashAt(uint256 n) external view returns (bytes32) { return blockhash(n); } }
