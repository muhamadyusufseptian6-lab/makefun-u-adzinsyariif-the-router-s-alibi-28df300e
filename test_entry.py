"""TDD-lite checks for the Router's Alibi entry (kit gate, written first).

Checks, one per kit requirement:
  1. main.py runs with exit code 0 and writes entry.txt.
  2. entry.txt is UTF-8 text of 1-140 characters, not only whitespace.
  3. entry.txt is a single line (no hidden line break).
  4. Two runs produce byte-identical output (deterministic).
  5. main.py imports stdlib only.
"""

import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = HERE / "main.py"

STDLIB = set(sys.stdlib_module_names)


def _run_main(out_dir: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["OUTPUT_DIR"] = str(out_dir)
    return subprocess.run(
        [sys.executable, str(MAIN)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_main_runs_and_writes_entry():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        result = _run_main(out)
        assert result.returncode == 0, f"exit {result.returncode}: {result.stderr}"
        assert (out / "entry.txt").is_file(), "entry.txt was not written"


def test_entry_is_valid_text():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        _run_main(out)
        raw = (out / "entry.txt").read_bytes()
        text = raw.decode("utf-8")  # raises if not UTF-8
        assert 1 <= len(text) <= 140, f"{len(text)} chars, must be 1-140"
        assert text.strip(), "entry is only whitespace"
        assert "\n" not in text.strip(), "entry must be a single line"


def test_entry_is_deterministic():
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp) / "one"
        second = Path(tmp) / "two"
        first.mkdir()
        second.mkdir()
        _run_main(first)
        _run_main(second)
        a = (first / "entry.txt").read_bytes()
        b = (second / "entry.txt").read_bytes()
        assert a == b, "two runs produced different bytes"


def test_main_imports_stdlib_only():
    tree = ast.parse(MAIN.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    non_stdlib = imported - STDLIB
    assert not non_stdlib, f"non-stdlib imports: {non_stdlib}"
