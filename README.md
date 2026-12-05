# Claude Mastery

**One Claude Code plugin, one command.** Say what you want in plain words and
`/mastery:do` takes it from request to planned, built, tested, reviewed,
verified and committed work, picking the model and effort for each step.

```
/plugin marketplace add anthropics/claude-plugins-official
/plugin marketplace add thedotmack/claude-mem
/plugin marketplace add karanb192/claude-code-hooks
/plugin marketplace add bernardhaddad/claude-mastery
/plugin install mastery@claude-mastery
```

The first three lines register the marketplaces that `mastery`'s eleven
dependency plugins come from; without them it installs but does not load.
Already added any of them? Skip that line.

Then:

```
/mastery:do add rate limiting to the /login endpoint
/mastery:do new project: a CLI that tracks my reading list
/mastery:do what changed in Claude Code this week?
```

## Why

Claude Code has skills, subagents, hooks, workflows, routines, plugins and
connectors. Wiring them into a reliable loop takes many hours, and most setups
skip the steps that catch bugs: an independent review, a check that actually
passes before commit, and running the thing to see it work. `mastery` gives
you that loop in one install and keeps its knowledge of Claude current.

## What `/do` does

`/do` routes your request and then runs the whole loop:

| You say | It does |
|---|---|
| An idea for something new | Scaffolds a walking skeleton (python, node, go, static) with CLAUDE.md, spec, plan, tests, hooks and CI, then verifies and commits it |
| A task in a repo that isn't wired yet | Wires the repo first (`adopt`): real check command, hooks, CI. It never overwrites existing files |
| A task in a wired repo | Classify → model and effort per step → docs research → plan → build with agents → tests → adversarial review → run it → commit → automate |
| A question about Claude | Answers from a verified map of the Claude ecosystem that a weekly sweep keeps current |

## What's inside

- **7 skills**: `do`, `new-project`, `adopt`, `claude-ecosystem`, `claude-updates`, `verify`, `project-kickstart`
- **7 agents**: planner, builder, tester, reviewer, security-reviewer, docs-researcher, ecosystem-scout
- **2 workflows**: `review-verify` (four finders, three refuters per finding, majority decides) and `design-panel` (three designs, two judges each, one plan)
- **3 hooks**: a Bash guard (blocks force-push, hard reset, `rm -rf` of the repo, curl-pipe-shell), lint-after-edit, and a session banner
- **11 dependency plugins** that install themselves on first start: nine from Anthropic's official marketplace (security, code review, commit, CLAUDE.md, Pyright, Playwright, Context7) plus `claude-mem` and `guard-pack`

The full table, GitHub automation setup and test commands are in
[plugins/mastery/README.md](plugins/mastery/README.md).

## Requirements

- Claude Code (CLI, desktop, web or IDE) on a Claude plan. Nothing here needs an API key.
- Python 3 for the hooks and scripts. `ruff`, `node` and `go` are used when present.

## Development

```bash
bash plugins/mastery/scripts/selfcheck.sh                  # tests, lint, manifests, workflow syntax
bash plugins/mastery/scripts/selfcheck.sh --with-scaffold  # also the end-to-end scaffold test
```

CI runs the same checks on every push and pull request.

## Contributing

Bug reports, ideas and pull requests are welcome. Start with
[CONTRIBUTING.md](CONTRIBUTING.md) and the issues labeled
[`good first issue`](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

## License

[MIT](LICENSE)
