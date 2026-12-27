#!/bin/bash
# Reference fix: the upstream markdown-it-py change for this issue.
set -euo pipefail
cd /repo
git apply /solution/gold.patch
