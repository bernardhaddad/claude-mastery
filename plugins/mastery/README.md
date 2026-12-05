# mastery — the one plugin

Everything needed to go from "I want X" to planned, built, tested, reviewed,
verified, committed work, installed into any repo with one command.

## No download needed (web and phone)

Open a session on any repository that `/do` created or wired, in the Claude
app or at claude.ai/code. The repository carries the whole setup in its
`.claude/` folder (skills, agents, workflows, hooks) and turns on the nine
official plugins through its settings, so everything works with nothing
installed. New projects go under `projects/<name>` in the current repository by
default for the same reason. The two third-party plugins (`claude-mem`,
`guard-pack`) load only in the installed Claude Code, because web sessions
accept plugins from Anthropic's official catalog only. The cloud docs
(checked 2026-10-05) say web sessions do not install a repository's plugins
at all; here the nine official ones did load, so count that as a bonus that
may stop. The skills, agents, workflows and hooks in `.claude/` always load.

To have Claude review pull requests and answer `@claude` comments on a
repository, add a routine at claude.ai/code/routines with a GitHub trigger
(for example "pull request opened" with the prompt `/do review this pull
request`), or use the GitHub workflows described under "GitHub automation"
below. Routines run on your subscription.

## Install (for the installed Claude Code)

```
/plugin marketplace add anthropics/claude-plugins-official
/plugin marketplace add thedotmack/claude-mem
/plugin marketplace add karanb192/claude-code-hooks
/plugin marketplace add bernardhaddad/claude-mastery
/plugin install mastery@claude-mastery
```

The first three lines register the marketplaces the eleven dependency
plugins come from. Skip them and `mastery` installs but fails to load, so its
first-run hook never runs (checked 2026-12-05 on Claude Code 2.1.337). With
them, the install pulls in all eleven dependencies at once. The next session
start then sets the subagent caps that let workflows run unattended, and
installs any dependency a later version adds. It re-runs only when the plugin version changes, so later
additions arrive on their own. Log: `~/.claude/mastery/bootstrap.log` (or
the plugin data directory).

Every project `/do` creates or wires also gets the `@claude` and PR-review
GitHub workflows. They stay idle until the repository has the secret
`CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`, on your subscription).
That secret is the one thing Claude cannot create for you.

In a checkout that reaches the plugin's files through symlinks under
`.claude/` (as its development workspace does), do not also install it.

## One command

```
/mastery:do <anything>
```

Say what you want in plain words. `/do` routes it: a new project idea
becomes a scaffolded, tested, committed walking skeleton; a repo that is
not yet wired gets wired first; a task in a repo goes through classify →
model and effort per step → docs research → plan → build with agents →
tests → adversarial review → run it → commit → automate; a question about
Claude itself (what's new, which model) is answered from the verified map.
It never presents a menu; it decides and records the decision.

## Installed with it, used by `/do`

Installing `mastery` also installs these (declared as dependencies; free, no API key). The first nine come from Anthropic's official marketplace:

| Plugin | `/do` uses it for |
|---|---|
| `claude-security` | Scanning a high-risk change before commit |
| `security-guidance` | Warnings on risky patterns while editing |
| `code-review`, `pr-review-toolkit` | PR review; silent-failure, test-coverage and simplifier agents after building |
| `commit-commands` | Commit messages from the diff; commit-push-PR when shipping |
| `claude-md-management` | Folding what a session learned back into CLAUDE.md |
| `pyright-lsp` | Type feedback on every Python edit |
| `playwright` | Opening and screenshotting the app to verify it |
| `context7` | Version-accurate library docs in the main session; since 2026-11 its server asks for a sign-in before its tools load. The `docs-researcher` agent reads the official docs over the web, so it works either way |
| `claude-mem` (thedotmack) | Memory that carries across sessions, on top of auto memory |
| `guard-pack` (karanb192/claude-code-hooks) | Seven more guards: secrets, protected branches, test deletion, config tampering, spawn caps, dangerous and case-collision deletes |

## What is inside (all reached through `/do`; hidden from the `/` menu)

| Kind | Name | What it does |
|---|---|---|
| Skill | `do` | The router and the task loop above |
| Skill | `new-project` | Idea to a verified, committed walking skeleton (python, node, go, static, generic) |
| Skill | `adopt` | Same wiring for an existing repo, never overwriting what exists |
| Skill | `claude-ecosystem` | Verified map of every Claude surface and mechanism, the model and effort table, the power-user playbook, the new-project recipe |
| Skill | `claude-updates` | Weekly sweep of 12 primary sources into a dated digest of what to adopt |
| Skill | `verify` | The gate Claude Code runs right before every commit: the repo's check command must pass |
| Skill | `project-kickstart` | Define → Plan → Build → Verify → Review → Ship lifecycle and the verified tool catalog |
| Agent | `planner` | Ordered, verifiable plan; read-only; inherits the session model at xhigh |
| Agent | `builder` | One task, failing test first, lint clean, tests green; inherits the session model |
| Agent | `tester` | Edge-case and regression tests; Sonnet |
| Agent | `reviewer` | Adversarial correctness review; Opus at xhigh, read-only, remembers the codebase's patterns |
| Agent | `security-reviewer` | Injection, auth, secrets, SSRF, dependencies; Opus at xhigh, read-only |
| Agent | `docs-researcher` | Current official docs for the library in use; Sonnet |
| Agent | `ecosystem-scout` | Live-docs answers about Claude itself |
| Workflow | `/mastery:review-verify [diff target]` | Four finders, three refuters per finding, majority decides |
| Workflow | `/mastery:design-panel "<brief>"` | Three designs from different angles, two judges each, one synthesised plan |
| Hook | PreToolUse(Bash) | Blocks force-push, hard reset, `rm -rf` of the repo, `branch -D`, curl-pipe-shell |
| Hook | PostToolUse(Edit\|Write) | Lints the edited file (ruff, tsc, gofmt/vet) and feeds problems back |
| Hook | SessionStart | One-line banner: spec and plan status, latest digest, the commands |

Which model for which task, with effort, is in
`skills/claude-ecosystem/references/new-project-recipe.md` Part 2 and is
what the agents above encode.

## Other repositories and plugins

Which official and community repositories, marketplaces and plugins are worth
adding, watching, or skipping, with verdicts and install commands, lives in
`skills/claude-ecosystem/references/repos-and-plugins.md` and is re-verified
by the weekly sweep. A repository can turn the recommended official plugins on
for everyone through `enabledPlugins` in its `.claude/settings.json`.

## Connectors beyond the plugin

The Playwright and Context7 servers come from the official plugins above. Account-level connectors
(GitHub, Slack, Linear, Notion, Google Drive, and the rest of the Claude
Marketplace) are enabled once at claude.ai and then reach every Claude Code
session signed in with that account, including cloud routines. See
`skills/claude-ecosystem/references/building-blocks.md` §3 for how each kind
of connector is added.

## Test

```bash
python3 plugins/mastery/scripts/test_guard_bash.py
bash plugins/mastery/skills/new-project/scripts/test_scaffold.sh
claude plugin validate plugins/mastery --strict
claude plugin validate .   # the marketplace
```

## GitHub automation

Three workflows in `.github/workflows/`:

| File | Runs when | Does |
|---|---|---|
| `claude.yml` | `@claude` in an issue or PR comment, or in a new issue's title/body | Claude reads the thread, edits, tests, pushes commits, replies in a comment (30 min, 40 turns cap) |
| `claude-code-review.yml` | a PR is opened, updated, reopened or marked ready | Official `code-review` plugin posts inline review comments |
| `mastery-ci.yml` | every push and PR; the eval job only on manual dispatch | The Test commands above plus `claude plugin validate --strict`; evals when you press "Run workflow" |

Everything runs on your Claude subscription, not the API. Do once, per repository:

1. Install the [Claude GitHub App](https://github.com/apps/claude) on the
   repository (admin access needed).
2. On your own machine run `claude setup-token`, then add the token as the
   repository secret `CLAUDE_CODE_OAUTH_TOKEN`. All three workflows read that
   secret; nothing here uses `ANTHROPIC_API_KEY`.
3. Or let Claude Code do 1 and 2: run `/install-github-app` in a session
   opened in the repository (needs `gh auth login`) and choose the
   subscription token when asked. It installs the app, stores the secret and
   opens a PR with the workflows.

Usage note: each `@claude` run, PR review, and eval run draws on your plan's
usage limits like an interactive session. The eval job is manual for that
reason, and the mention workflow is capped at 40 turns.

Known limits: on a public repository GitHub withholds secrets from fork PRs,
so the review workflow runs only for branches in the same repository. The
workflows deliberately do not pass `github_token`; Claude commits as the app,
which is what lets `mastery-ci.yml` run on its pushes.
