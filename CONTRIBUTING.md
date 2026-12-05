# Contributing to Claude Mastery

Thanks for helping. Small, focused pull requests are merged fastest.

## Set up

```bash
git clone https://github.com/bernardhaddad/claude-mastery
cd claude-mastery
bash plugins/mastery/scripts/selfcheck.sh
```

To try your changes in Claude Code, add the three dependency marketplaces
from the README's install block, then your checkout as a local marketplace:

```
/plugin marketplace add /path/to/claude-mastery
/plugin install mastery@claude-mastery
```

## Layout

| Path | What lives there |
|---|---|
| `plugins/mastery/skills/` | One folder per skill; `SKILL.md` is the entry point |
| `plugins/mastery/agents/` | Subagent definitions |
| `plugins/mastery/workflows/` | Multi-agent workflow scripts |
| `plugins/mastery/hooks/hooks.json`, `plugins/mastery/scripts/` | Hooks and the scripts they run |
| `plugins/mastery/evals/` | Plugin eval cases (`claude plugin eval`) |
| `.claude-plugin/marketplace.json` | Makes this repo installable as a marketplace |

## Before you open a pull request

1. `bash plugins/mastery/scripts/selfcheck.sh` ends with `selfcheck: all green`.
2. A behavior change comes with a test (hook or script) or an eval case (skill routing).
3. Facts about Claude (flags, settings, models, prices) cite the official doc URL
   they came from. Put them in `plugins/mastery/skills/claude-ecosystem/references/`.
4. Bump `version` in `plugins/mastery/.claude-plugin/plugin.json` when the
   plugin's behavior changes.

## Reporting bugs

Open an issue with the command you ran, what you expected, what happened, and
your Claude Code version (`claude --version`).

## Conduct

Be kind and assume good faith. Harassment or personal attacks get you removed
from the project.
