# 来自深渊 · 第六层 ｜ 本地渲染交接

> **开源版说明**：这是 Astra 交给本地渲染的交接包，原样保留。公开仓库删去了三样东西：画集原图 `reference/ArtBook-II.webp`（版权原因）、`preview/` 预剪视频，以及 128 MB 的 `scene/VI-57.blend`。工程文件请从 GitHub Releases 下载，放回 `scene/VI-57.blend`。
> 本机只有 Blender 5.1 时，用 `run51.cmd` 和 `tools/pipeline51.py`（Claude Code 做的 5.1 适配，剪辑表为 `story/shots-b51.json`）。`checks/` 是 V5.9 预剪时的核验脚本和日志。


把整个 AbyssVI 目录解压到可写的 SSD 目录。建议先留出 15 GB，用样帧大小估算实际用量。Windows 11 推荐 Blender 4.3.2 和支持 OptiX 的 NVIDIA 驱动。脚本使用 Blender 自带 Python 和视频编辑器。若装在其他位置，在 PowerShell 设置 $env:BLENDER_EXE 为 blender.exe 的完整路径，再在同一窗口运行命令。新版 Blender 的剪辑接口可能不同。

## 快速开始

- 先看 preview/VI-59-Timing.mp4。这是 80 秒无声预剪，分辨率 960×540。preview/VI-59-Compare.jpg 和 reference/hd0.png 至 hd2.png 可用于判断画质。
- 有本地可使用的配乐时，把一首至少 80 秒的曲子放进 music，双击 00-Music-Test.cmd 试听 MusicTest.mp4。曲目需要自行提供。没有音乐也可先完成渲染。
- 双击 01-Benchmark.cmd。检查 run.log 内的 GPU 名称、预计时间和三张样帧。优先 OptiX，其次 CUDA。未找到设备会停下。仅在明确指定 --device CPU 时用 CPU。首次编译可能让估时偏高。
- 双击 02-Render.cmd 可续渲 1056 张 PNG。默认 1080p、24 fps、Cycles 8 采样并启用合成。样帧可复用，意外中断后再运行会跳过通过完整性检查的帧。
- 双击 03-Export.cmd 生成可编辑 Master.blend 和带音乐的 Master.mp4。默认输出在 output/main_1920x1080_s8/。重复导出会重新生成时间线，请把手改的剪辑另存，并在 Blender 中单独导出。
- 若由本地助手接手，让它先读 AGENTS.md。在根目录运行 PowerShell 命令。不要直接运行 archive 中的历史脚本。

## 素材位置

- scene/VI-57.blend 为可编辑三维源工程，01 为画集构图，02 为动画路线。scene/routes.json 为路线记录。V5.9 是剪辑版本，preview/edit/VI-59.blend 及其相邻短片供对照。
- reference/ArtBook-II.webp 为原画，Main.png 为复刻。story/board.html 可离线查看分镜，shots.json 与 shots.csv 提供帧号。
- archive/history.html 可浏览阶段记录。archive/v54 到 v57 是历史脚本快照，部分依赖当时环境与未收录的中间文件。制作史由阶段静帧组成，未保存全程录屏。
- 本包不含原声音乐、网站源码、全量高清序列和 Blender 安装程序。开头、结尾和历史部分沿用静帧，高清重渲覆盖 44 秒的三维运动镜头。

## 验证范围

Blender 4.3.2 Linux CPU 实渲三个低分辨率样帧。用这些帧重复填充序列及临时测试音，验证了 1920 帧剪辑、H.264 + AAC 导出与续渲跳过。未在 Windows 或 RTX 实机执行。测试素材未收录。SHA256SUMS.txt 列出初始文件校验值。
