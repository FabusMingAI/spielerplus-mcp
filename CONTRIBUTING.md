# Contributing

Use fictional ICS/HTML fixtures only. Do not commit private URLs or account data.

From the repository root, create a venv and run:

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_repository.py
python -m pytest -q
ruff check spielerplus_mcp packages/client/spielerplus_client tests scripts
```

Update canonical client code under `packages/client/spielerplus_client`, with tests.
Client and MCP have independent package versions; update the MCP dependency pin
when adopting a new client release. Build both wheels and verify installation into
an empty venv, outside the checkout. CI also tests a real stdio client/server session.
Tag MCP releases as `vX.Y.Z`; the release workflow uploads both distributions and
SHA256SUMS. No PyPI publication is configured. A client change reaches HA only
through a reviewed vendor update in that repository; see the architecture guide.

The original MIT copyright is retained. The extraction source is documented in README.
