# ASS Art Direction Skill · ASS 字幕视觉导演

[English](README.md) · [技能入口](SKILL.md) · [审美决策手册](references/aesthetics.md) · [24 条反例](references/anti-patterns.md)

给动画 OP、ED、MV、现场演出及纯歌词视频做字幕设计与审片的 Codex 技能。适合拿着视频和歌词，决定哪里应该动、动到什么程度、什么时候收手。也可以直接阅读或复制提示词。主体文档为简体中文。

## 先做一个小实验

![相同光线分别位于句外和词下](examples/anchor.gif)

两条光线的亮度、形状和速度相同，只改了水平位置。要强调 light，你会看哪一条？要为右边即将亮起的灯引导视线，答案会变吗？

[打开源字幕](examples/anchor.ass) · [复现这个对照](examples/contrast.md)

## 安装与调用

GitHub 仓库名为 `ass-art-direction-skill`，安装目录名为 `ass-art-direction`，调用时使用 `$ass-art-direction`。任选一种方式安装。

**Windows PowerShell**

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
git clone https://github.com/a5566123s/ass-art-direction-skill.git (Join-Path $codexRoot 'skills/ass-art-direction')
```

**macOS / Linux**

```sh
git clone https://github.com/a5566123s/ass-art-direction-skill.git "${CODEX_HOME:-$HOME/.codex}/skills/ass-art-direction"
```

**手动安装**　下载仓库 ZIP，解压后将包含 `SKILL.md` 的目录改名为 `ass-art-direction`，放到 `$CODEX_HOME/skills/` 下。未设置 `CODEX_HOME` 时使用 `~/.codex/skills/`。

已安装旧版的用户可先更新通用版文件，再将原安装目录改为新名称，避免重复安装。打开新会话，按需附上视频和字幕。

## 调用示例

> 使用 `$ass-art-direction` 审查这个副歌。找出三处最影响观看的地方，给时间码、画面依据、建议及验证方式。先不改文件。

> 使用 `$ass-art-direction` 在 ASS 副本上试做这一句。做两段等长原速预览，保持亮度速度一致，只比较强调线的位置。

阅读和调用指南无需额外 Python 依赖。渲染示例需要带 libass 的 FFmpeg 和可用字体。技能提供设计、实现与审片方法，实际读片和渲染取决于宿主环境。只给字幕时，可以先讨论节奏与排版，无法确认与原画的配合。

## 按问题查阅

| 我现在遇到的问题 | 推荐阅读 |
|---|---|
| 统计体积、测试 libass 耗时、精简矢量事件或逐帧验证 | [命令行工具](references/ass-tool.md) · [验收方法](references/libass-performance.md) |
| 想增加特效，但说不清为什么 | [审美决策](references/aesthetics.md) · [叙事](references/visual-storytelling.md) |
| 太淡、突兀、廉价、花哨、难读 | [反例库](references/anti-patterns.md) · [光色](references/color-and-light.md) |
| 多种动效、逐字跟唱与遮挡换位 | [《更衣人偶》第二季 OP 案例](references/doll.md) |
| 想把人物动作变成排版 | [原创分镜](examples/scenes.md) · [运动](references/motion-design.md) |
| 双语、署名、末字与裁切 | [文字](references/typography.md) · [实现](references/ass-techniques.md) |
| 需要比较版本和交付 | [质量检查](references/quality-checks.md) |

独立提示词可直接复制到其他助手中。[创作](prompts/creation.md) · [审片](prompts/review.md) · [局部修改](prompts/refinement.md)

## 贡献案例

欢迎提供能复现的问题。请写明观看尺寸、镜头事实、主观感受、一次只改的变量和推翻判断的条件。使用原创或有权公开的素材，移除本机路径、未公开片段、字体附件与个人信息。

[MIT 许可证](LICENSE)
