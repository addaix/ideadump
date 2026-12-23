# For AI agents

`ideadump` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `ideadump`

Capture an idea the owner tells you, in their own words, research it a little (more if it looks promising), tag and link it, and find it again later, with the ideadump command. Use whenever the owner shares an idea unrelated to the current task or asks you to keep one (“I have an idea”, “idea:”, “jot this down”, “dump this idea”, “note this idea for later”, “remind me of this idea”), asks about their ideas (“what ideas do I have about X”, “list my ideas”, “show the idea about Y”, “research that idea deeper”, “that one is promising”, “park that idea”), or asks whether anything they have been working on relates to their ideas (“is any of my recent work related to my ideas”, “anything in my ideas worth doing now”), typically during spare token budget. Ideas are stored in a local folder or a private git repository, never in the current project.

```bash
gh skill install addaix/ideadump ideadump --agent claude-code
```

Source: [`ideadump/data/skills/ideadump`](https://github.com/addaix/ideadump/tree/HEAD/ideadump/data/skills/ideadump) (bundled with the pip package).

The bundled skills are also on disk after `pip install ideadump`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Instruction files

Files agents read before working in this repository.

- [`.claude/CLAUDE.md`](https://github.com/addaix/ideadump/tree/HEAD/.claude/CLAUDE.md): read by Claude Code

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://addaix.github.io/ideadump/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`ideadump.md`](https://addaix.github.io/ideadump/ideadump.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://addaix.github.io/ideadump/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)
