# Website engineering and design instructions

The official public Android game website is static HTML/CSS on GitHub Pages. The private game source repository is separate; only approved promotional assets belong here. No build tooling or paid dependencies are needed.

## Design skills

- **frontend-design**: Anthropic official skill, retrieved from [upstream](https://github.com/anthropics/skills/tree/main/skills/frontend-design), blob `a5333457c414d20d625f307df945842c0952ecc3`. Original SKILL.md and its Apache 2.0 license are included under both `.claude/skills` and `.agents/skills` for project-local discovery by Claude Code and Codex.
- **Web design guidelines**: Vercel's [official skill](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines), skill blob `6e67f6e080d104973fe89a7903464c74d980edca`; its [pinned review reference](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md) was read and applied. Upstream redistribution terms were not established, so the full source is not vendored here.
- **marcianitos-web**: project-specific skill covering design, verifiable claims, i18n, privacy and review. Included for both agents.

Use the relevant project-local skills before changing the design. Keep all URLs relative, test at mobile and desktop widths, and never publish personal credentials or private source code. Update privacy disclosures only to reflect actual verified behavior. Do not enable public release, purchases, analytics or online services from this repository.

## Artwork provenance

The six files under assets/ are byte-identical copies of approved promotional images from the game repository at commit be3e3b7949e8688194f383b6649c1a79595e811b. Screenshots are game-engine captures, not a claim about a human player or physical Bluetooth testing. Do not expose the private repo or replace the screenshots with generated gameplay.
