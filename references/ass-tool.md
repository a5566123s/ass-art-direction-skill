# ASS 工具使用说明

从 Skill 根目录运行 [ass_tool.py](../scripts/ass_tool.py)。从其他工作目录运行时，把命令中的脚本路径换为 Skill 内脚本的绝对路径，素材路径按当前工作目录填写。详细选项见各子命令的 `--help`。

## 准备

- Python 3.10+，仅使用标准库。保留 scripts 下的配套模块。只统计文件时无需 libass 或视频。
- 测速、比较及压缩需要与 Python 架构匹配、可供 ctypes 加载的 libass 共享库及其依赖。用 `--libass` 指定可信的完整路径，或设置环境变量 `LIBASS_PATH`。未指定时，Linux 和 macOS 通过系统查找，Windows 会查找 Skill 内的 `runtime/libass-9.dll`。公开仓库不分发二进制库。FFmpeg 支持 ASS 滤镜也可能只包含静态链接的 libass。
- 有片源时使用 PATH 中的 ffprobe。使用第一路视频解码后的显示帧时间戳，将首帧视作零点，保留变帧率间隔，量化到毫秒。适用于常规方形像素且已对齐的片源。检查实际字幕时间基准和旋转、裁切、变形宽银幕设置。
- 仅在可信本地素材上运行。需要额外字体时添加 `--fonts "字体目录"`，核查 stderr 中的字体选择与回退。字幕要求 UTF-8，可带 BOM。输入、输出、报告均可用含空格的路径。输出目录应已存在，使用新的文件名。

## 一次完整操作

以下用项目内的 op.ass 和 op.mp4 举例。把尺寸改为实际交付、预览尺寸。不传 `--size` 时使用原片尺寸，传参后只检查列出的尺寸。

```sh
python scripts/ass_tool.py stats op.ass --report size.json
python scripts/ass_tool.py compact op.ass -o op.compact.ass --deep --video op.mp4 --size 1920x1080 --size 1280x720 --report compact.json
python scripts/ass_tool.py verify op.ass op.compact.ass --video op.mp4 --size 1920x1080 --size 1280x720 --report verify.json
python scripts/ass_tool.py bench op.ass op.compact.ass --video op.mp4 --rounds 6 --report bench.json
```

- **stats** 按 Effect、Style、Name 统计事件和字节数。文件总大小另含头部、样式、附件和注释。
- **compact** 只精简单块覆盖标签后跟 m/l/b 矢量绘图的标准 ASS v4+ 事件。普通文本及复杂混排原样保留。默认做语法精简。`--deep` 额外试验静态遮罩去留、局部坐标、相邻事件合并及公共样式，可能改变绘图事件的样式名和行号。对每个候选做完整轨道验证，逐级回退，只另存更小且通过所选画面检查的版本。压缩不会自动放宽画质，也不承诺提速。
- **verify** 可独立比较任意两份字幕。按绘制顺序检查可见层的位置、尺寸、颜色和有效位图，忽略行尾填充。报告差异帧数和最前 20 处的零基帧号与毫秒时间。分层不同但合成后相同的画面也可能报差异。零差异只适用于测试过的时间点、尺寸、字体和渲染器。
- **bench** 支持单版或 A/B 两版。预热后每轮重建渲染器，双版交替顺序。报告含各轮及中位数，track 0 是第一份，track 1 是第二份。load_ms 只计内存解析，mean_ms、P95、P99 计顺序调用 ass_render_frame 的耗时。hotspots 列出按秒聚合最慢的五个区间。对照[验收方法](libass-performance.md)复核，尤其关注耗时回退和字体差异。编辑器界面、视频解码及图层混合另测。

结果以 JSON 输出，`--report` 可另存一份。退出码 0 表示成功，1 表示发现画面差异或未获得合格的压缩文件，2 表示参数、文件或运行环境错误。若正式版和预览版有不同运动曲线，分别以各自原稿验证，勿把预览误差带入正式版。

## 无片源试跑与自检

只有 ASS 时，明确给出原始尺寸、帧率和时长，例中生成 60 个采样点。此方式无法证明实际变帧率片源逐帧一致。

```sh
python scripts/ass_tool.py bench examples/anchor.ass --storage 720x240 --fps 20 --duration 3
python scripts/test_ass_tool.py
```

自检使用临时目录和随附样例，检查多尺寸比较、位移差异、保留注释、拒绝覆盖和双版计时。自检依靠环境变量或默认位置加载 libass。
