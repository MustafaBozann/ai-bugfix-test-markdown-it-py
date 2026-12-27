#!/bin/bash
set -uo pipefail
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.txt
unset PYTHONPATH PYTHONHOME
# The editable install points at /repo. Move it away before any Python starts,
# so nothing the agent left there (a sitecustomize.py, say) can load in the grader.
mv /repo /repo.agent
python3 -I /tests/grade.py
status=$?
mv /repo.agent /repo
[ -f /logs/verifier/reward.txt ] || echo 0 > /logs/verifier/reward.txt
exit $status
