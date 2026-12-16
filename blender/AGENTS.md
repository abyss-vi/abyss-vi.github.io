# 本地助手任务

读 README.md。目标是制作超过一分钟的 3D 场景展示，保持动画背景美术感，展示真实空间环绕、自由机位及建模过程。保留原工程、参考和历史，新增日志写入 output。不要改动线上站点。

## 执行顺序

1. 在本目录用 PowerShell 执行下方检查及基准命令。确认 Blender 4.3.2、显存占用、磁盘余量、GPU 名称和估时。查看三个机位的样帧，重点排查背面穿帮、剪裁、噪点和人物朝向。再看连续帧检查闪烁。若异常，先修复再批量跑。
2. 默认 8 采样是起点。比较 16 采样的连续帧后选档。全程使用相同的 --take、--width 和 --samples。宽度需为 32 的倍数，画幅固定 16:9。若更换源文件或调整合成设置，换新 --take 名，仅用字母数字。保留已有结果。只在 render 上使用 --limit 或 --shot。
3. 在 music 查找用户提供的单首可用音乐。若缺失，继续渲染并用 --silent 做审片，明确告知还需配乐。不要自行下载 OST。用 music-test 先配预剪，按听感调入点和音量，导出时复用参数。默认淡入 1 秒、淡出 3 秒。脚本不自动踩点。
4. 完成后检查 80 秒、24 fps、1920 帧、音轨、中文字体、切点、音量和尾部淡出，报告成片路径、耗时和遗留瑕疵。若手工调剪，先 build，再另存工程后渲染，避免 encode 重建覆盖。

~~~powershell
.\run.cmd check
.\run.cmd bench
.\run.cmd render --shot orbit --limit 8
.\run.cmd music-test --offset 0 --volume 0.68
.\run.cmd render
.\run.cmd encode --offset 0 --volume 0.68
~~~

备选命令，按需选择。使用 16 采样时，后续的 build 或 encode 也需加 --samples 16 --take final16。

~~~powershell
.\run.cmd bench --samples 16 --take final16
.\run.cmd render --samples 16 --take final16
.\run.cmd build --samples 16 --take final16 --silent
.\run.cmd encode --samples 16 --take final16
~~~

## 剪辑设计

|秒|内容|源帧|
|---|---|---|
|0–4|原画|静帧|
|4–8|复刻对照|静帧|
|8–32|井心 360° 环绕 orbit|1–576|
|32–44|穿过内拱 arch|97–384|
|44–52|三人登岸 team|385–576|
|52–76|八个建模阶段|每张 3 秒|
|76–80|回到主视角淡出|静帧|

tools/pipeline.py 以场景 02 的三台相机为准。若调整时长，同时核对 PLAN、序列起点、story/shots.json、配乐长度和淡出关键帧。
