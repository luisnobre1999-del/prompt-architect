# prompt-architect

**[Português](README.md)** · English

[![Validar](https://github.com/luisnobre1999-del/prompt-architect/actions/workflows/validar.yml/badge.svg)](https://github.com/luisnobre1999-del/prompt-architect/actions/workflows/validar.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Claude Code](https://img.shields.io/badge/tested%20on-Claude%20Code-orange)
![Orca](https://img.shields.io/badge/tested%20on-Orca-blue)

![Comic: without the skill, the robot rewrites 47 files with the project on fire; with the skill, it changes 1 line, the tests pass and it goes for a coffee](docs/capa.svg)

**You talk like a madman. The agent understands like a person.**

An open `SKILL.md` skill that turns rough ideas, voice dictation and drafts into **lean, verifiable** prompts and task specs for coding agents. The goal: spend fewer tokens, get it right the first time and avoid security risks. It also builds coordinator prompts and worker Task Specs for [Orca](https://github.com/stablyai/orca), and audits instruction files (`CLAUDE.md`, `AGENTS.md`, skills, system prompts).

> The skill itself, its references and its replies are in Brazilian Portuguese. This page is a translation of the [main README](README.md) so you can evaluate it. The jokes did not survive the translation unharmed.

## Before and after

You, at 11:47 pm, writing whatever comes out:

```
/prompt-architect #direto renomeia a função getUser pra fetchUser no src/api.ts e roda os testes
```

(In English: "rename the function getUser to fetchUser in src/api.ts and run the tests". `#direto` means "go straight to the answer, don't ask me questions".)

The skill returns something an agent can run without quitting, with scope, limits and a definition of done. The real output is in Portuguese; in English it reads like this:

```
Rename the function `getUser` to `fetchUser`, defined in src/api.ts. Also update every
reference to it in the repository (imports, calls, mocks and tests) so nothing breaks.

Limits: do not change behavior or signature, nor functions or symbols with similar
names (e.g. `getUserById`). Do not touch files with no reference to `getUser`.

Find the test command in package.json (or the project config) and run the full suite.
If there is a typecheck or lint step, run it too.

Done when: `grep -rw getUser` returns nothing outside history, node_modules and dist, and
the tests pass. Report the changed files and the test result in a few lines. If a test
was already failing before the change, say which one and do not fix it.
```

Below the prompt, the skill states the recommended agent, model and effort. You reply `executa` ("run it") in the same conversation and the agent runs.

![Animation: the messy request is typed, the skill answers with the finished prompt and the calibration](docs/demo.gif)

*Animation built from a real skill response (in Portuguese); it is not a screen recording.*

## The four modes

| Mode | When | What you get |
|---|---|---|
| Single agent | A localized task, the common case | A short prompt with goal, limits, verification and a definition of done |
| Coordinator in Orca | Two or more independent workstreams on non-overlapping files | A coordinator prompt following the installed Orca contract |
| Worker Task Spec | One workstream of a split job | A self-contained, 6-field specification |
| Context audit | You hand over a `CLAUDE.md`, `AGENTS.md` or system prompt | A lean version: what to keep, cut, move to a hook, or move to an on-demand file |

If something that changes the result is missing, the skill asks first (1 to 4 questions with options) instead of guessing and hoping. Add `#direto` to skip the questions; the assumptions are stated in the reply.

## Install

Easiest: open Claude Code and ask

> Install the skill from this repository following the README: https://github.com/luisnobre1999-del/prompt-architect

Or with the open `skills` CLI (it finds the skill in this repository and installs it into your project; Claude Code gets a symlink):

```bash
npx skills add luisnobre1999-del/prompt-architect
```

Or manually, in a bash-like terminal (Mac, Linux, Git Bash on Windows):

```bash
git clone https://github.com/luisnobre1999-del/prompt-architect.git
cd prompt-architect
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/hooks
cp -r skills/prompt-architect ~/.claude/skills/
cp agents/prompt-architect.md ~/.claude/agents/    # optional: dedicated subagent
cp hooks/prompt-lint.py ~/.claude/hooks/           # optional: see the main README, "Hook"
```

Then, in Claude Code: `/reload-skills` and `/skills`.

The optional hook (`hooks/prompt-lint.py`) runs on every message, without an LLM: it blocks API keys pasted by mistake and gives light hints on vague requests. Setup is in the [main README](README.md#hook-opcional).

Other agents (experimental): point their skills folder at the same directory instead of copying. Outside Claude Code, the header fields `context`, `model`, `when_to_use`, `argument-hint`, `background` and `disallowed-tools` may be ignored, so the skill runs in the main conversation, without isolation and without the write block.

## Usage

```
/prompt-architect <rough idea, draft or dictation>
/prompt-architect @file.txt
/prompt-architect audit this CLAUDE.md: <content>
```

The skill runs isolated and only sees the text passed in the command: write the request in the same message. Short, direct commands ("run the tests") do not need it.

## Limitations

- **Tested on Claude Code and Orca.** On other agents it is experimental.
- **The tests measure the shape of the generated prompt** (definition of done, Orca only when relevant, length), not whether the agent that receives the prompt gets the task right.
- **Prices and model parameters change.** The table in `modelos-e-custo.md` is dated (2026-12-23); check the vendor's page.
- **The Orca contract changes between versions.** Coordinator prompts tell the agent to load the installed version's guide, which prevails over the reference.
- **The example hooks** were run with simulated inputs, not in a real session. A hook is a guardrail, not isolation.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md). Version history is in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
