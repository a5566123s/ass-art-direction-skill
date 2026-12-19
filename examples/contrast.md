# 锚点对照 · Anchor study

![A/B](anchor.gif)

两行使用相同文字、路径、速度、色值和持续时间。相对于各自的行，唯一变量是短光线的水平起点。A 在句外，B 在当前词下。先关注歌词，再单独看光线。上下位置本身会影响观看顺序，做严谨比较时应交换行位再看一次。

若目标是强调 light，B 更靠近阅读路径。若要预告画面右侧即将亮灯，A 可能更合适。将亮度加倍之前，先验证落点。示例没有音轨，不能据此判断跟唱同步。

从仓库根目录执行下列命令重建三秒动图。需要带 libass 和 lavfi 的 FFmpeg。可在副本中替换 Arial，字宽变化时重新检查线条位置。

```sh
ffmpeg -f lavfi -i "color=c=0x101B2B:s=720x240:r=20:d=3" -vf "ass=examples/anchor.ass,split[a][b];[a]palettegen[p];[b][p]paletteuse" -loop 0 examples/anchor.gif
```

[源字幕](anchor.ass) · [相关反例](../references/anti-patterns.md)
