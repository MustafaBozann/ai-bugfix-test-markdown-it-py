"""Grade the agent's /repo like the mining pipeline graded Sol, with the fixture tests added.

Only .py/.pyi files inside the markdown_it package are taken from the agent's
work. They are copied onto a fresh copy of the base repository, the hidden
tests are applied, and every FAIL_TO_PASS and PASS_TO_PASS test must pass.
The run covers test_misc.py and the fixture tests, so the rendering examples
from the issue are graded too (see NOT_GRADED in expected.json for the two
fixtures that belong to a different issue).
Test files, configuration and scratch files the agent left behind are ignored.
"""
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

AGENT = Path("/repo.agent")  # test.sh moves /repo here before any Python starts
BASE = Path("/opt/base-repo")
GRADE = Path("/tmp/grade")
LOGS = Path("/logs/verifier")
PKG = "markdown_it"


def allowed(rel: Path) -> bool:
    return rel.parts[0] == PKG and rel.suffix in (".py", ".pyi")


def changed_files():
    copied, deleted = [], []
    for root, _, files in os.walk(AGENT / PKG):
        for name in files:
            src = Path(root) / name
            rel = src.relative_to(AGENT)
            if not allowed(rel) or src.is_symlink() or not src.is_file():
                continue
            base = BASE / rel
            if not base.exists() or base.read_bytes() != src.read_bytes():
                copied.append(rel)
    for root, _, files in os.walk(BASE / PKG):
        for name in files:
            rel = (Path(root) / name).relative_to(BASE)
            if allowed(rel) and not (AGENT / rel).exists():
                deleted.append(rel)
    return copied, deleted


def junit_states(path: Path):
    states = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        key = f"{case.get('classname')}::{case.get('name')}"
        if case.find("failure") is not None:
            states[key] = "fail"
        elif case.find("error") is not None:
            states[key] = "error"
        elif case.find("skipped") is not None:
            states[key] = "skip"
        else:
            states[key] = "pass"
    return states


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    expected = json.loads(Path("/tests/expected.json").read_text())
    shutil.rmtree(GRADE, ignore_errors=True)
    shutil.copytree(BASE, GRADE, symlinks=True)
    subprocess.run(["chmod", "-R", "u+w", str(GRADE)], check=True)
    copied, deleted = changed_files()
    for rel in copied:
        (GRADE / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(AGENT / rel, GRADE / rel)
    for rel in deleted:
        (GRADE / rel).unlink()
    print("source files taken from the agent:", [str(p) for p in copied], "deleted:", [str(p) for p in deleted])
    subprocess.run(["git", "apply", "/tests/tests.patch"], cwd=GRADE, check=True)
    env = {"PATH": os.environ["PATH"], "HOME": "/root", "PYTHONDONTWRITEBYTECODE": "1"}
    where = subprocess.run([sys.executable, "-c", "import markdown_it;print(markdown_it.__file__)"],
                           cwd=GRADE, env=env, capture_output=True, text=True, check=True).stdout.strip()
    print("markdown_it imported from", where)
    if not where.startswith(str(GRADE)):
        print("grader error: package not imported from the grading copy")
        return 2
    p = subprocess.run([sys.executable, "-m", "pytest", "tests/test_port/test_misc.py", "tests/test_port/test_fixtures.py", "-p", "no:cacheprovider",
                        "-q", f"--junitxml={LOGS / 'results.xml'}"], cwd=GRADE, env=env, timeout=300)
    print("pytest exit", p.returncode)
    if p.returncode not in (0, 1):
        return 2
    states = junit_states(LOGS / "results.xml")
    need = expected["FAIL_TO_PASS"] + expected["PASS_TO_PASS"]
    missing = [t for t in need if t not in states]
    failed = [t for t in need if states.get(t) != "pass"]
    print("missing:", missing)
    print("not passing:", failed)
    reward = 1 if not failed else 0
    (LOGS / "reward.txt").write_text(str(reward))
    (LOGS / "grade.json").write_text(json.dumps({"reward": reward, "not_passing": failed,
                                                 "agent_files": [str(p) for p in copied]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
