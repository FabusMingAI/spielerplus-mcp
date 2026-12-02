"""Check package pins, source independence, docs and private-URL leaks."""

import ast
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
client = ROOT / "packages/client"
meta = tomllib.loads((client / "pyproject.toml").read_text())
mcp = tomllib.loads((ROOT / "pyproject.toml").read_text())
assert (
    f"spielerplus-client=={meta['project']['version']}"
    in mcp["project"]["dependencies"]
)
version = (
    ast.parse((client / "spielerplus_client/__init__.py").read_text())
    .body[-1]
    .value.value
)
assert version == meta["project"]["version"]
for path in (client / "spielerplus_client").glob("*.py"):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(
                not alias.name.startswith(("homeassistant", "mcp"))
                for alias in node.names
            )
        if isinstance(node, ast.ImportFrom):
            assert not (node.module or "").startswith(("homeassistant", "mcp"))
for path in ROOT.rglob("*"):
    if not path.is_file() or any(
        x.startswith(".")
        or x in {"build", "dist", "__pycache__"}
        or x.endswith(".egg-info")
        for x in path.relative_to(ROOT).parts
    ):
        continue
    if path.suffix not in {".py", ".md", ".json", ".yml", ".yaml", ".example"}:
        continue
    text = path.read_text()
    for token, user in re.findall(
        r"spielerplus[.]de/events/ics[?]t=([A-Za-z0-9_-]+)&u=([A-Za-z0-9_-]+)", text
    ):
        assert token in {"EXAMPLE", "PRIVATE", "DEIN_TOKEN"} and user in {
            "EXAMPLE",
            "PRIVATE",
            "DEIN_TOKEN",
        }, path
    if path.suffix == ".json":
        json.loads(text)
    if path.suffix == ".md":
        for target in re.findall(r"\]\(([^)]+)\)", text):
            target = target.split("#", 1)[0]
            if target and not re.match(r"[a-z]+:", target):
                assert (path.parent / target).exists(), (path, target)
print("Package pins, core independence, documentation links and credential scan: OK")
