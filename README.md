# Harvest Python source review

Existing AST-based structural acceptance module for a restricted Python audit-function format. Checks source size, entrypoint, function signature, selected syntax nodes, calls and recursion hints. Returns a source hash and structural observations without executing submitted code.

Python 3.10+, standard library only. Run: python -m unittest -v

    from pure_source_gate import validate
    print(validate(b"def audit(baseline, candidate, protected):\n    return []\n"))

This is a heuristic syntax gate, NOT a sandbox or security boundary. Passing it does not prove safety, termination, correctness, resource bounds or approval. Never execute untrusted code on the basis of this check; separate isolation and behavioral tests are needed. This preview does not include any execution engine.

Research report (unreviewed): https://github.com/resoarc/harvest-research/blob/main/HARVEST_JA.md

AI-assisted development; synthetic tests. No open-source license assigned to this preview yet.
