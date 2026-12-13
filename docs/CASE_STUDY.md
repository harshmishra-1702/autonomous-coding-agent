# Case study: building an autonomous coding agent

## Summary

I built an agent that takes a coding task in plain English, writes the code, runs it inside a locked-down Docker container, reads the errors, and fixes them until the task works. It uses LangGraph for the loop, Groq as the main LLM with a Google fallback, and runs entirely on free tiers. The interesting part was not getting it to work once, but measuring how well it works and finding out why it sometimes did not.

## Problem and goals

- **Safe by construction:** generated code is untrusted, so it must never run on the host.
- **Zero cost:** no GPU and no paid services, so inference is remote and free-tier.
- **Measurable:** "it seems to work" is not enough, so every claim needs a number.

The full requirements are in [SRS.md](SRS.md), and the architecture diagram is in the [README](../README.md).

## Key decisions

| Decision | Alternative considered | Why |
|---|---|---|
| Build the ReAct loop by hand first, then port it to LangGraph | Start with a prebuilt agent | I wanted to understand the loop. The port kept plain-message state, so my own fallback, compaction, and logging carried over |
| Compact old tool outputs into one-line stubs | Sliding window, or LLM summaries | It keeps the order of events, needs no extra API calls, and is easy to test |
| `edit_file` requires a unique match | Rewrite whole files with `write_file` | Far fewer tokens, and it cannot silently change the wrong spot. An ambiguous match returns an error the model can act on |
| Hardened sandbox: no network, all capabilities dropped, process and memory limits, workspace-only mount, stale-container cleanup | A plain container | Generated code is untrusted |
| Retry with backoff, then fail over to a second provider | Fail on rate limits | Free tiers rate-limit constantly, and short waits usually fix it |
| Grade results by running them in the sandbox | Trust the agent's own summary | Agent summaries can be wrong |
| No UI for v1.0 | Web interface | A web UI is out of scope in the SRS, and a command-line tool is the norm for coding agents |

## How I measured it

- **A 10-task evaluation suite**, each task run 3 times and graded by executing the result in the sandbox.
- **A trajectory report** that prints any run as one line per step, so a failure becomes something I can read instead of guess at.
- **A held-out check:** 5 tasks written after development and never used to tune the agent.
- **A formal acceptance run** of the scenario from the SRS, with each criterion checked independently.

## What went wrong, and what I learned

1. **A slow task was my own misconfiguration.** The trajectory report showed history compaction firing on every step of tiny runs, because I had left the context budget at a debug value. The agent kept losing what it had just read and re-reading files. It also kept trying to run `pytest`, which the sandbox does not have. After fixing both, the weakest task went from 2 of 3 passing at 49 to 85 seconds to 3 of 3 at about 27 seconds in two targeted runs.
2. **A fresh clone found what my own machine could not.** My `requirements.txt` contained a stray line from another file, and the tests needed an API key just to import. Both would have broken the README quick start for anyone else. Only a clean environment showed it.
3. **Failover broke on history from the other provider.** When Groq failed mid-run, Google rejected the tool calls Groq had written, because it expects a signature on each one. I reproduced the failure in isolation, tested placeholder values against the live API, and added regression tests with fake providers.
4. **The spec had drifted from the product.** The SRS promised a Docker health check I never built. I corrected the document instead of leaving the claim.
5. **My first held-out failure was my own wording.** One task asked for totals without saying how to format numbers, and the agent printed `45.0` instead of `45`. I recorded it as a failure and left it, because changing tasks after seeing results defeats the point of holding them out.

## Results

| Measure | Result |
|---|---|
| Main suite (10 tasks, 3 runs each) | 30/30 |
| Held-out suite (5 tasks, 3 runs each) | 14/15 |
| Acceptance criteria from the SRS | 5 of 5 met |
| Unit tests | 49 |

The main suite guided development, so 30/30 is a best case. The held-out score is the more honest number. Details are in [EVALS.md](EVALS.md) and [ACCEPTANCE.md](ACCEPTANCE.md).

## Limitations and next steps

- Tested on Windows with Docker Desktop only, and not yet in CI.
- Only small tasks have been tried, within a 15-step limit.
- Free-tier models vary from run to run, and the sandbox has no network.
- Next: continuous integration, a larger held-out set, and a viewer for run logs.

## How I built it

I worked through this over about 21 sessions of roughly an hour each, with an AI assistant (Claude) proposing designs and code. I chose between the options at each step, ran and debugged everything locally, and verified the results independently with a fresh clone, held-out tasks, and an acceptance run.