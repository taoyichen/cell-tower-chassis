# Contributing to `cell-tower-chassis`

Contributions from open builders, distributed-systems engineers, and accessibility advocates are welcome under [LEGAL_CONTRACT.md](LEGAL_CONTRACT.md).

1. **Full-Word Identifiers & Mature Wheels Only:** Write self-explanatory full-word identifiers and build on real Nginx, `asn1tools`, `httpx`, and `open-contract-verifier` (`0` hand-rolled HTTP proxies).
2. **Pre-Submit Verification:**
   ```bash
   python3 -m pip install -e ".[development]"
   pytest -v
   open-contract-verifier check-publish-readiness --repo-root .
   python3 guards/verify_clean_repository_perimeter.py .
   ```
