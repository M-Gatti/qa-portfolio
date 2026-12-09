# qa-engine: one command per QA step, so AI writes and scripts execute

> ✅ **Applied in practice** · own project, public, running daily in CI · December 2026
> Code: [github.com/M-Gatti/qa-engine](https://github.com/M-Gatti/qa-engine) · Live daily report: [m-gatti.github.io/qa-engine](https://m-gatti.github.io/qa-engine/)
> Demonstrated on two public practice sites (TodoMVC and OWASP Juice Shop) and on a fictional portal used in the engine's own tests. No client data, names or screens.
> Built with AI assistance: the specs, decisions and review are mine; much of the code was written by the AI from them.

## The problem

In a real QA project with an AI coding assistant, most of a monthly AI budget went into building structure rather than testing. Looking at where it went, three habits stood out:

1. **The agent did mechanical work step by step**: run the tests, copy the videos, build the PDF, attach files to the work item. Each step re-sent the whole conversation.
2. **Long logs were pasted into the chat**, so every following message carried them.
3. **Rules were only requests.** "Never attach without approval" written in a prompt is a wish; nothing enforced it.

The question became: what is the smallest piece of AI work in a QA cycle, and what can a plain script do instead?

## The decision

**The script executes, the AI writes, the QA approves.**

| Step | Who does it |
|---|---|
| Read the story, list doubts, write test cases | AI, one short chat per step |
| Write the Playwright tests (starting from a recorded flow) | AI |
| Log in per profile, run, build evidence (video per profile + PDF) | `qa rodar <story>` |
| Plan what will be attached to the QA task, with a hash | `qa plano <story> --task <id>` |
| Approve | the QA, reading the plan |
| Attach, then read the work item back to confirm | `qa aplicar <story> --hash <h>` |

Each command prints at most ~15 lines and exits with `0` (ok), `1` (test or step failed) or `2` (a guard stopped it), so an agent, a button or a pipeline can act on the result without reading logs.

```mermaid
flowchart LR
  A[Story] --> B[AI: cases and tests]
  B --> C[qa rodar]
  C --> D{passed?}
  D -- no --> E[failure type + history] --> B
  D -- yes --> F[qa plano: hash]
  F --> G[QA approves]
  G --> H[qa aplicar: attach + read back]
```

## Who decides what

| Step | Script (no AI) | AI | Me (QA) |
|---|---|---|---|
| Read the story and raise questions | | suggests questions and risks | I decide what goes to the PO |
| Test cases | `qa revisao` compares draft and approved | writes the draft | I approve, adjust, drop or add |
| Automated tests | | writes the code | I review and decide what becomes automated |
| Run and evidence | runs, records video and PDF | | I check the result |
| Attach and record | plan with a hash, writes and reads back | | I approve the plan before it writes |

Since 2026-12-09 the AI's draft of test cases is kept and cannot be edited; `qa revisao` shows what I kept, adjusted, dropped or added, and the dashboard shows it for each suite. The two daily suites predate this record and show "AI draft not recorded". The idea came from a comment by Pedro Crosatte (Senior QA) on the portfolio post.

## Guards in code, not in prompts

| Guard | Why |
|---|---|
| Only GET, POST and PATCH; only the configured host, project and the work item in the plan | an agent cannot delete or wander |
| Token only from an environment variable, never in logs | secrets stay out of chats |
| Attach only to a work item of the configured type and title prefix | evidence lands in the right place |
| `aplicar` rebuilds the plan from disk and refuses if the hash, a file or the work item changed | approval means exactly what was approved |
| `test /rev` on the update | someone else edited the item: nothing is written |
| Read-back of names and sizes after attaching | "done" is a state, not a claim |
| A failed run marks evidence `_REPROVADO` | a failing run cannot pass as evidence of approval |

## Telling flaky from broken

Retries make a suite look green while hiding instability. Every run appends one line per test to a history file, and the tool reports:

- **failure type**, from the error message: element not found, assertion, timeout, session/login, network, test data;
- **flaky**: passed and failed in the last 5 runs, or passed only on retry;
- **always failing**: failed in the last 3 runs in a row.

The first real use proved the point: two failures in the public suite were mine (a wrong base path and an ambiguous locator), and both came back already classified as *timeout* and *element not found*.

## Keeping evidence only as long as needed

Evidence belongs in the work item, not on a laptop. `qa limpar` reads the work item, lists the local files whose name and size match an attachment, and deletes them only with an approved hash. The latest run stays. Rule files, tests, sessions and secrets are never touched. This is data minimization (LGPD) as a command, not a policy page.

## Running every day on its own

A scheduled GitHub Actions workflow runs two suites with the same `qa` commands, the public [TodoMVC](https://demo.playwright.dev/todomvc) demo and the OWASP Juice Shop store (MIT licence, in a Docker copy inside the Action itself, with test data created by the tests), and publishes a dashboard with 30-day pass rate, tests per day, failures by type, flaky tests, videos, PDFs and the Playwright reports.

## What I would show in an interview

- **Spec first**: each version started from a spec with acceptance criteria, checked one by one.
- **Tested tooling**: 34 tests without a browser plus an end-to-end test against the fictional portal and a fake Azure DevOps server.
- **Honest limits**: mobile is still recorded by hand; automated test-data generation for date-dependent cases is the next spec.

## Stack

Python CLI · Playwright Test · Azure DevOps REST API · GitHub Actions and Pages · ffmpeg for one video per profile · fpdf2 for the summary PDF
