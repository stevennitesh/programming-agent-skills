# Acknowledgments

I did not invent every good idea in this pack. It draws on public work from:

- [Matt Pocock's engineering skills](https://github.com/mattpocock/skills),
  especially short named workflows, issue shaping, tight implementation loops,
  and clear instructions for agents.
- [pstack by poteto](https://github.com/cursor/plugins/tree/main/pstack),
  especially its focus on understanding code deeply, designing from clear data
  shapes, keeping interfaces small, and proving behavior through real callers.
  Its [Unslop guidance](https://github.com/cursor/plugins/blob/c6a1d764ee9eb0308ee099e17c04e566c76128b9/pstack/skills/unslop/SKILL.md)
  inspired the check for portfolio prose that could describe any project.
- [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/about_STE.html)
  informed the use of plain explanations and precise terminology in portfolio work.
- [gstack's design review](https://github.com/garrytan/gstack/blob/15c8500e8dfd88ab857821c0c7e93c43171f8a48/design-review/SKILL.md)
  inspired the first-impression check for portfolio readers.
  Its [GBrain setup](https://github.com/garrytan/gstack/blob/15c8500e8dfd88ab857821c0c7e93c43171f8a48/setup-gbrain/SKILL.md)
  illustrates why Wizard checks endpoint overrides before credential entry.
- [ECC's agent security guidance](https://github.com/affaan-m/ECC/blob/4adeee6732a12d1540f49a4d50a38ce8c97f9a53/skills/agent-security-hardening/SKILL.md)
  inspired Wizard's use of a distinctive dummy secret to check for leaks.
- [Ponytail by Dietrich Gebert](https://github.com/DietrichGebert/ponytail),
  especially its YAGNI ladder: avoid building when possible, reuse the
  codebase, prefer language and platform capabilities, and write only the code
  the task needs.
- [Superpowers](https://github.com/obra/superpowers), especially skill-based
  planning, debugging, verification, and delegated development workflows.
- [Tstack by Theo Browne](https://github.com/t3dotgg/tstack/tree/7de017b3fc9d50c03cf3ecb98fb71e0ca65a78bd),
  especially receiving unfinished work while preserving contributor credit,
  reassessing old PRs before rebasing, explicit delivery endpoints, and bounded
  review feedback. These ideas are adapted into takeover and the existing
  delivery and review owners. Its watcher and fixed model or bot policies are not
  included. [Later Tstack workflows](https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414)
  informed takeover's read-only assessment and the limits on review and repair rounds.
- [Andrej Karpathy's observations on coding agents](https://x.com/karpathy/status/2015883857489522876),
  especially the warnings about hidden assumptions, unnecessary abstractions,
  unrelated edits, and work that is never meaningfully verified.
- [Addy Osmani's "Getting the most out of Opus 5.5 in Claude and Claude Code"](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/),
  especially whole-task finish lines, explicit keep-going versus stop conditions,
  removing generic "think hard" prompt cargo cults, and durable progress state for
  genuinely long runs.
- [OpenAI's "Rethinking skills and prompts for GPT-6 Astra"](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra),
  especially compact discovery metadata, progressive disclosure, subtraction of
  legacy model scaffolding, proportionate verification, and verified repository
  facts that reduce unnecessary approval turns.

These are influences, not affiliations. This repository is independent and is
not endorsed, sponsored, or maintained by the people or projects above.
