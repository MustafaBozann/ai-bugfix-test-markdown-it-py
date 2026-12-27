# ai-bugfix-test-markdown-it-py

A coding task for AI agents, made from a real bug in [markdown-it-py](https://github.com/executablebooks/markdown-it-py),
the Python Markdown parser. A weekend project from December 2026.

| Model | Runs | Passed |
|---|---|---|
| GPT-5.6 Sol | 10 | 3 |
| Nemotron-3.5 Super 120B | 10 | 0 |

The bug: an unclosed `[` earlier on a line could turn a later code span into plain text. markdown-it-py
fixed it in November 2026 ([issue #438](https://github.com/executablebooks/markdown-it-py/issues/438),
[PR #439](https://github.com/executablebooks/markdown-it-py/pull/439)). The bug report, the fix and the
tests are theirs. I packaged it as a Harbor task with a Docker environment and a grader, ran the models,
and read every failed run.

What I learned: every graded run fixed the bug you can see. The failures all come from one sentence in the
issue, about a backtick run that crosses the parser's `posMax` limit. While writing this README I also found
that my own grader never checked the visible bug. I fixed it, regraded every patch, and no result changed
(finding 1 in the table near the end).

## About me

I'm Mustafa. I build test environments for AI agents, and I try to break them myself before a model gets to
them. The others:

| Environment | What it tests | What happened |
|---|---|---|
| [ai-bugfix-test-fonttools](https://github.com/MustafaBozann/ai-bugfix-test-fonttools) | a real fontTools bug as a coding task | GPT-5.6 Sol passed 0 of 9 runs, Nemotron 0 of 10 |
| [finance-ops-agent-gym](https://github.com/MustafaBozann/finance-ops-agent-gym) | finance back-office work | GPT-6.2 Sol passes 11 of 12 at normal size, 2 of 5 with six times the data |
| [mcp-office-agent-benchmark](https://github.com/MustafaBozann/mcp-office-agent-benchmark) | an office with chat, mail, calendar and docs | Sol handled every tricky rule, then failed a plain invoice check 9 times out of 9 |
| [agent-terminal-tasks](https://github.com/MustafaBozann/agent-terminal-tasks) | 18 terminal tasks in the Harbor format | nobody could cheat them, but Sol solved all 18 |
| [ecommerce-returns-policy-env](https://github.com/MustafaBozann/ecommerce-returns-policy-env) | a returns desk with a written policy | an open model followed a leaked grading hint 12 times out of 12 |

## The bug

In markdown-it-py 4.2.0, a `[` or `![` that never closes can turn a valid code span later on the same line
into plain text:

```python
from markdown_it import MarkdownIt

MarkdownIt("commonmark").render("[foo `bar` baz`")
# 4.2.0:    <p>[foo `bar` baz`</p>
# expected: <p>[foo <code>bar</code> baz`</p>
```

The backtick rule keeps a cache of backtick runs, and that cache got filled while the parser was looking
ahead for the end of the link label. The upstream fix ports the rework from markdown-it 15.0.1 (JS commit
5e9b1cc). It builds the cache from the whole line in one pass, and it measures a backtick run in full even
when the run crosses `posMax`.

## The task

The agent gets markdown-it-py in `/repo`, at the commit the fix was based on (`1c70dce`), plus the issue
text. The rules are the ones my mining pipeline gave Sol: no network, 80 turns, 15 minutes, 60 seconds per
command, and no edits to tests or configuration. When the agent stops, the grader:

1. moves `/repo` away before any Python starts, so nothing the agent left there can load,
2. copies only the changed `.py` files under `markdown_it/` onto a read-only copy of the base repo,
3. applies the hidden tests and runs `tests/test_port/test_misc.py` and `tests/test_port/test_fixtures.py`.

Three tests must start passing and 290 must keep passing. The three are the two issue examples (an unclosed
link label and an unclosed image label, as fixtures) and
`test_backtick_closer_must_end_within_pos_max[closer-measured-in-full]`.

That last test is the debatable part. It calls the backtick rule directly, with `posMax` set inside a
backtick run. The core rules never do that, so no rendered output depends on it. I count it because the
issue states the requirement in words, but keep it in mind when you read the numbers.

Two other new fixtures also fail before the fix. They cover padding in code spans that hold only spaces. The
issue says that change "may deserve its own issue", so they are not graded (`NOT_GRADED` in
`task/tests/expected.json`).

## Run it

```bash
harbor run -p task -a oracle -e docker      # the upstream fix: reward 1
harbor run -p task -a nop -e docker         # no change: reward 0
harbor run -p task -a terminus-2 -m <provider/model> -e docker
```

| Check | Result |
|---|---|
| Oracle (`solution/solve.sh` applies the upstream fix) | reward 1.0 |
| `nop` agent | reward 0.0, and exactly the 3 expected tests fail |
| Network in a running trial container | `none` |

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/charts/checks-dark.svg">
  <img alt="Runs that passed each hidden check. GPT-5.6 Sol: issue examples 10/10, posMax measurement 4/10, closer past posMax rejected 8/10, other tests 10/10, whole task 3/10. Nemotron Super: issue examples not graded, posMax measurement 0/10, others 10/10, whole task 0/10." src="docs/charts/checks-light.svg">
</picture>

| Model | Effort | How it ran | Runs | Passed |
|---|---|---|---|---|
| `gpt-5.6-sol` | xhigh | my MCP harness, 22-24 Dec 2026 | 10 | 3 |
| `nvidia/nemotron-3.5-super-vl-120b-a12b` | default | this Harbor task with Terminus-2, 26 Dec 2026 | 10 | 0 |
| `gpt-5.6-terra` | medium | my MCP harness, 22 Dec 2026 | 1 | 0 |
| `gpt-5.6-luna` | medium | my MCP harness, 22 Dec 2026 | 1 | 0 |

The GPT models ran in my mining pipeline before this Harbor port existed. That harness is Codex CLI with
file, search and command tools served over MCP into a Docker container with no network. It uses the same
instructions and limits: 80 tool calls, 15 minutes, 60 seconds per command. I regraded all 12 of their final
patches with the grader in this repo.

Nemotron ran through this repo on NVIDIA's free API, before I widened the grader. Its code was not saved, so
its first row is not graded. Adding tests can only turn a pass into a fail, so its 0 of 10 stands.

Where the runs went wrong:
- Sol, 5 of its 7 failed runs: the closer search still measured backtick runs only up to `posMax`. With the
  text ```` ``a``` `` ```` and `posMax` at 5, it took the first two backticks of a three-backtick run as the
  closer.
- Sol, the other 2 failed runs: accepted a closer that ends past `posMax`. One of them also failed the case
  above.
- Nemotron, all 10 counted runs: the same `posMax` case as Sol. Every run rewrote `backticks.py`, one also
  changed `state_inline.py`, and no other graded test broke.
- Terra and Luna: the same `posMax` case, after fixing the issue examples.

These are small samples, at most 10 runs per model. They show where the difficulty sits; they are not a
leaderboard.

## What we found in our own pipeline, and how we fixed it

| # | Problem | How we found it | Fix |
|---|---|---|---|
| 1 | The grader never checked the visible bug. The hidden test run covered only `test_misc.py`, so the two issue examples, which live in the fixture file, never ran. The only failing test was the internal `posMax` one. | Re-reading the hidden tests while writing this README | The grader now also runs `test_fixtures.py`, so 3 tests must start passing instead of 1. I regraded all 12 GPT patches: every one renders the issue examples correctly, so no result changed. |
| 2 | Two other new fixtures, for all-space code spans, also fail before the fix, but the issue puts them out of scope | The same regrade | Not graded. They are listed with the reason under `NOT_GRADED` in `expected.json`. |
| 3 | The first oracle run failed with "patch does not apply" | Harbor oracle run | The copied files had Windows line endings. All task files are LF now, and `.gitattributes` keeps them that way. |
| 4 | Harbor's `network_mode = "no-network"` would not start on my machine, because its egress check failed | First Harbor run | A task-level `docker-compose.yaml` sets `network_mode: none`. I checked a running trial container: its network mode is `none`. |
| 5 | Three Nemotron runs hit the 15-minute limit. In one of them a single API response took more than 10 minutes. | Reading the step timings in the trial logs | Counted as limit errors, not model failures, and replaced with three new runs |
| 6 | An agent could edit the tests, or leave a `sitecustomize.py` in `/repo` that loads in the grader | Design review | `test.sh` moves `/repo` away before Python starts, and the grader copies only changed `.py` files under `markdown_it/` onto a read-only base copy |

## Credits and license

The bug report, the reference fix (`task/solution/gold.patch`) and the hidden tests
(`task/tests/tests.patch`) come from [markdown-it-py](https://github.com/executablebooks/markdown-it-py).
The fix and the tests stay under markdown-it-py's MIT license; see [NOTICE](NOTICE). The issue text in
`task/instruction.md` is quoted from issue #438.

Everything else in this repo (the environment, the grader, the instructions, this README and the charts) is
my work, under [CC BY-NC 4.0](LICENSE). You can use it for research and other non-commercial work. For
commercial use, open an issue here and ask first.

I design the tasks and check every result myself. AI coding tools help me write the code.

## Layout

```
task/task.toml            Harbor task config: limits, user, resources
task/instruction.md       the rules and the issue text the agent sees
task/environment/         Dockerfile (markdown-it-py at 1c70dce), pinned requirements, no-network compose file
task/tests/grade.py       the grader; test.sh runs it, expected.json lists the graded tests
task/solution/            the upstream fix and solve.sh for the oracle
docs/charts/              make_charts.py regenerates the figure, no dependencies
```
