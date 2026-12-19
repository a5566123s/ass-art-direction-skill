# ASS Lyric Art Direction

[简体中文](README.zh-CN.md) · [Skill](SKILL.md) · [Design decisions](references/aesthetics.md) · [24 failure cases](references/anti-patterns.md)

A Codex skill for designing and reviewing Advanced SubStation Alpha (ASS) lyrics in animation, music videos and live performances. It connects a shot, a lyric and a reason to move. The guide and examples are written in Simplified Chinese. Ask for the critique in your preferred language.

## A small experiment

![A gold accent travels outside the line in A and beneath the words in B](examples/anchor.gif)

Both accents have the same brightness, shape and speed. Only the horizontal anchor changes. Which one helps you follow the word *light*? Which one could lead your eye toward a lamp about to switch on? [Inspect the ASS and reproduce the render](examples/contrast.md).

## Use it

Copy this repository as a folder named `ass-lyric-art-direction` under `$CODEX_HOME/skills/` (normally `~/.codex/skills/`). Keep SKILL.md directly inside that folder. In a new session, attach a clip and its subtitles if available, then try one of these prompts.

> Use $ass-lyric-art-direction to review the chorus. Give timecodes, a competing explanation for each issue and one test. Do not edit the files.

> Use $ass-lyric-art-direction to make two previews of the same shot. Keep the timing and color identical. Change only the placement of the accent.

Without a skill host, use the [guide](references/aesthetics.md) and [prompts](prompts/review.md) directly. Reading the skill needs no additional package. Rendering the included sample needs FFmpeg with libass and a suitable font. The skill supplies design guidance, not a bundled renderer. Media access and export capabilities depend on the host.

## Explore

- [Shot concepts](examples/scenes.md) and [visual storytelling](references/visual-storytelling.md)
- [Motion](references/motion-design.md), [color](references/color-and-light.md) and [typography](references/typography.md)
- [ASS implementation](references/ass-techniques.md) and [quality checks](references/quality-checks.md)
- Prompts for [creation](prompts/creation.md), [review](prompts/review.md) and [revision](prompts/refinement.md)

## Contribute

Describe the viewing context, observed problem, one controlled change and what would disprove your interpretation. Use original examples or assets you have permission to share. Exclude personal paths, private footage and embedded fonts.

[MIT License](LICENSE)
