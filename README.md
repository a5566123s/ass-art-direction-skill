# ASS Art Direction Skill

[简体中文](README.zh-CN.md) · [Skill](SKILL.md) · [Design decisions](references/aesthetics.md) · [24 failure cases](references/anti-patterns.md)

A Codex skill for designing and reviewing Advanced SubStation Alpha (ASS) lyrics in animation, music videos and live performances. It connects a shot, a lyric and a reason to move. The guide and examples are written in Simplified Chinese. Ask for the critique in your preferred language.

## A small experiment

![A gold accent travels outside the line in A and beneath the words in B](examples/anchor.gif)

Both accents have the same brightness, shape and speed. Only the horizontal anchor changes. Which one helps you follow the word *light*? Which one could lead your eye toward a lamp about to switch on? [Inspect the ASS and reproduce the render](examples/contrast.md).

## Use it

The GitHub repository is `ass-art-direction-skill`. Install it in a directory named `ass-art-direction` and invoke it with `$ass-art-direction`. Choose one installation method.

**Windows PowerShell**

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
git clone https://github.com/a5566123s/ass-art-direction-skill.git (Join-Path $codexRoot 'skills/ass-art-direction')
```

**macOS / Linux**

```sh
git clone https://github.com/a5566123s/ass-art-direction-skill.git "${CODEX_HOME:-$HOME/.codex}/skills/ass-art-direction"
```

**Manual installation**　Download the repository ZIP, extract it, rename the folder containing `SKILL.md` to `ass-art-direction`, and place it under `$CODEX_HOME/skills/` (default `~/.codex/skills/`).

If upgrading, update the existing public skill files and rename its installation folder instead of installing a second copy. Start a new session and attach a clip and subtitles as needed.

## Example prompts

> Use `$ass-art-direction` to review the chorus. Give timecodes, a competing explanation for each issue and one test. Do not edit the files.

> Use `$ass-art-direction` to make two previews of the same shot. Keep the timing and color identical. Change only the placement of the accent.

Without a skill host, use the [guide](references/aesthetics.md) and [prompts](prompts/review.md) directly. Reading the skill needs no additional package. Rendering the included sample needs FFmpeg with libass and a suitable font. The skill supplies design guidance, not a bundled renderer. Media access and export capabilities depend on the host.

## Explore

- [ASS command-line tools](references/ass-tool.md) for size analysis, libass benchmarks, verified vector compaction and frame comparisons. Run `python scripts/ass_tool.py --help` with Python 3.10+. Rendering requires a local libass shared library. Video timestamps require ffprobe.

- [Case study in Chinese · Karaoke timing, camera motion and occlusion in My Dress-Up Darling Season 2](references/doll.md)
- [Shot concepts](examples/scenes.md) and [visual storytelling](references/visual-storytelling.md)
- [Motion](references/motion-design.md), [color](references/color-and-light.md) and [typography](references/typography.md)
- [ASS implementation](references/ass-techniques.md) and [quality checks](references/quality-checks.md)
- Prompts for [creation](prompts/creation.md), [review](prompts/review.md) and [revision](prompts/refinement.md)

## Contribute

Describe the viewing context, observed problem, one controlled change and what would disprove your interpretation. Use original examples or assets you have permission to share. Exclude personal paths, private footage and embedded fonts.

[MIT License](LICENSE)
