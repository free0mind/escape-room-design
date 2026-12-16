# 十二号站制作文件

先读[主题与交付件](../README.md)和[真人密室创作准则](../.agents/skills/live-escape-direction/SKILL.md)。`production` 存源稿、生成程序和检查。可带走的成品在 [deliverables](../deliverables/)。文件内的演出请求只供排练，程序与场内执行器无接口。

## 只看交付件

双击 [index.html](../deliverables/index.html)，无需 Python、Blender 或网络。查看和修改三维源场景需 Blender。查看分层 CAD 可用支持 DXF 的软件，审图以对应 PDF 上的中文说明和图例为准。

在仓库根目录运行下行，可用 Python 标准库对照交付清单。它只读文件。默认忽略额外的本地笔记，`--strict` 会报告额外的普通文件。清单本身不计入哈希。

```sh
python3 production/verify.py --strict
```

## 按改动找源文件

| 改哪里 | 首先改什么 | 顺带复核 |
| --- | --- | --- |
| 故事、断句、演员动作 | [导演稿](design/director.txt)、[分段](design/cues.txt)、[节拍](design/beats.txt)、[演员提示](design/players.txt) | [全轨编排](scripts/score.py)、[全台本](scripts/showbook.py)、[导演本](scripts/director.py)、[演员分本](scripts/sides.py) |
| 对讲、旧带与现场音 | [话路](design/bridge.txt)、[录制词](design/voice.txt)、[拟音表](design/sonic.txt) | [音源](scripts/sound.py)、[声场](scripts/ambience.py)、[听排](scripts/hearing.py)、[话路抽查](scripts/signals.py)、[旧带](scripts/tape.py) |
| 窗、门、触点和站位 | [平面基准](scripts/plan.py)、[触点](design/touches.txt)、[全员走位](scripts/circulation.py)、[人员](scripts/dispatch.py) | [人工让门](scripts/portals.py)、[检修廊](scripts/lane.py)、[北闸](scripts/north.py)、[端盆](scripts/basin.py)、[能否够到](scripts/reach.py) |
| 舞台光、镜头与视线 | [灯表](design/light.txt)、[试排停点](design/pickups.txt)、[光位](scripts/lighting.py) | [压光](scripts/lowlight.py)、[场景图](scripts/views.py)、[遮挡](scripts/sight.py)、[移动盆沿](scripts/basinview.py)、[亮度码值](scripts/level.py) |
| 模型、骨骼、动画 | [总装](scripts/blend.py)、[袖口接力](scripts/relay.py)、[独立库](scripts/artfiles.py) | [演出沙盘](scripts/blocking.py)、[独立模型检查](scripts/studio.py)、[替影动画](scripts/backflow.py)、[原生回读](scripts/nativecheck.py) |
| 跟随玩家的空间排练 | [网格和骨架](scripts/walkpack.py)、[每段的注视点](scripts/walk.py)、[版式](design/walk.html) | [眼高与转向](design/walkgl.js)、[手臂](design/arms.js)、[路线和握盆](scripts/walkmath.cjs)、[交互](scripts/walkcheck.cjs) |
| 图纸、运动、电控 | [CAD](scripts/cad.py)、[展图](scripts/elevations.py)、[机械剖面](scripts/mechanics.py)、[运动时程](scripts/motion.py) | [传动装配](scripts/kinematics.py)、[动作示意](scripts/machine.py)、[门体](scripts/transfer.py) |
| 戏内平面和影片 | [旧带源镜头](scripts/archive.py)、[井壁](scripts/shaft.py)、[印刷品](scripts/printroom.py)、[影版调度](scripts/relief.py) | [听觉段落](scripts/foley.py)、[静帧与相机号](scripts/shots.py)、[介绍片的特写](scripts/inserts.py) |
| 对外材料与审片 | [海报创作说明](art/poster_prompts.txt)、[介绍片字幕](design/film.txt)、[剪辑程序](scripts/trailer.py)、[竖屏镜头](scripts/vertical.py)、[无剧透剪辑与配乐](scripts/tease.py) | [镜头编码](scripts/video.py)、[总览模板](design/home.html)、[目录编排](scripts/home.py) |

**动作与台词的约定**　分段用四位分秒表示，每条节拍第一列为事件号去掉 Q，后续为段内秒和动作。A/B 在同一时钟上并行。开始计入，终点交给下一段。`@P`、`@F`、`@V`、`@M` 指现场开口，后缀 1、2 用于一段内的两次发言。`!` 对应录制词，`^` 对应提出效果请求的动作。灯表与开口都需落到实际节拍。考察先后关系时保留小数秒。不能把 63:57 当作小时与分钟。

**资产约定**　西南角为零点，X 向东、Y 向北、Z 向上。CAD 模型空间以毫米为单位，Blender 与编排坐标以米为单位。单件原点是装配锚点。资产的名称、原点与文件名见[清单](../deliverables/04_Blender/inventory.json)。人员走位沙盘 24 帧每秒，以 1 加 24 倍演出秒定位。主场景里的八个片段各占 240 帧，帧号不能当作七十分钟的演出时钟。

## 复建

此版编排在 macOS 上试制。环境为 Python 3.13、Blender 5.2.3 LTS、FFmpeg / FFprobe 9、Poppler 的 pdftoppm、Zstandard 和带 C++17 的编译器。FFmpeg 须能编码 H.264 与 AAC。字体取自本机的 STHeiti Light、STHeiti Medium、Menlo、Arial Bold、Arial Black、Arial Narrow Bold 等系统字库。换平台时先调整字体定位与字面编号，再复核折行、出血和 PDF 页数。仓库不带字库安装文件。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r production/requirements.txt
.venv/bin/python production/rebuild.py --name review source model parts planning check3d
.venv/bin/python production/rebuild.py --name review sound plates stills
.venv/bin/python production/rebuild.py --name review film edit release
```

等效完整流程为 `.venv/bin/python production/rebuild.py --name review all`。默认用 macOS 应用包里的 Blender，环境变量 `BLENDER` 可以指定程序路径。Cycles 以本机 Metal 设备优先，`DEVICE=CPU` 可切换主要渲染任务。分阶段运行会沿用同名目录内先前生成的输入。换方案用新名字，便于复查两版差异。

- 新结果写到 `.build/st12-review/deliverables`。源稿、静态使用说明、原画复制到本次工作目录，渲染缓存按版本留在其中。外层交付件保持不变。两张生成式海报采用已选定的 PNG 原稿，不随建模重新抽样。
- 前五步生成道具装配、几何图纸、台本数据、走位、遮挡与验模。图形程序需要无头 Blender 支持。体积较大的 PDF 需要在静帧步骤后完成。
- `sound` 合成七个演出区段的声场、音乐和分镜声效，`plates` 制作旧带、井壁和北闸纱幕。部分拟音和视频要共用同一时段的声场。跟场网页使用其中三段画面，变更场景、时钟或录像后，须重做受影响的镜头并执行 `walk.py` 和 `node production/scripts/walkmath.cjs`。
- `film` 逐帧输出 2736 张主场景、552 张片头片尾、1920 张压光画面和 624 张竖屏预告画面。1080p 生产耗时较长。中途停机且源文件、相机和采样都未变化时，可给 `rebuild.py` 加 `--continue-frames` 续渲。更改布景、灯光或表演后须重算受影响画面。
- `edit` 制作视频、比对黑位与章节。`release` 重建索引、检查播放时间、轨道、页数、相对链接、CAD 实体、Blender 数据块和封装，再写清单。数字合格不能代替放线、声光测试、演员带装彩排与设备专业审查。不同渲染设备可能产生细小像素差异，重新生成文件后音乐节拍和时码仍需对齐。
- 直接执行 `scripts` 下的生成程序会写入其所在版本的交付目录。日常修改建议从 [rebuild.py](rebuild.py) 入口运行。部分保留页数、动作总数与时间的断言针对这一版，改稿后要按新内容逐项复核。

## 浏览器与媒体验收

本地页面用 Node.js 24、Playwright 及 Chrome 测试。安装 Playwright 后运行 `python3 production/browsercheck.py`，也可以从 `--help` 选择单页。在 macOS 以外的环境，`CHROME` 指向已安装的浏览器程序。浏览器测试在离线环境中读取项目内的本地文件，截图和日志写入 `.build`。若安装的是模块全局副本，可通过 `NODE_PATH` 告知 Node 模块路径。

```sh
npm install --no-save --package-lock=false playwright
python3 production/browsercheck.py
.venv/bin/python production/scripts/check.py --decode
```

开发中视频还未全部回收时，浏览器测试与 `check.py` 各自支持 `--preview`。预检允许缺片，不写最终报告。完整的 `--decode --seal` 应在同一构建目录已执行原生回读、授权素材与声音都就绪后运行。要核对收到的文件，直接用页首的轻量校验命令即可。

另可用 `node production/scripts/performancecheck.cjs` 做原速连播测试。两个静音的本地浏览器同时走完整个 70 分钟，A 用全场联排，B 用并轨排练本的全场画面与 B 声场，开启 G6F 备选影像。测试采集网页时钟和浏览器解码时钟。输出在 `.build/st12-run-0-4200.json`。可在命令后追加起止秒数做短测。此项不涉及现场音响延迟和机械动作。通过整场测试会同时写出 `.build/原速连播.md`。[交付版实播记录](art/原速连播.md)给出 18 个跟排片段的实测差值及三份输入的校验码。换片或换电脑后请重测。

在 `check.py --decode` 中，六份井壁视频还会做中心纹理跟踪。每组检查主运动段的 161 对相邻帧，核对下井时窗外标记上移、回升时标记下移。八组预演会逐对比较 AAC 码流。核对画面以 [两版对照](../deliverables/08_预演/两版对照.html) 为准。

## 排演工作簿

成品自带可筛选、可计时的 Excel 文件，无需软件包即可在常规表格程序中使用。正式记录请先另存一份。六张表分别取自全轨表、分秒提示、分线听排、演出光表、设备点表与换装时间预算。全轨后两列的节拍与灯光展开到逐拍和试光两张表。

复建默认沿用本版工作簿。运行 `python3 production/scripts/bookcheck.py` 可独立核对其中 16,043 个来源字段、两线各自的时长、筛选范围与实测初值。发布检查还会自动执行一次。若更改了上述数据，需同步工作簿后再交付。有 `@oai/artifact-tool` 的构建环境可在根目录执行 `node production/stagebook.mjs` 重新制表，输出在 `.build/st12-book/outputs/st12`。加 `--readback` 可在内存中模拟实测输入。核对冻结、打印范围与分页，检查公式再替换文件。

## 本地打包

在仓库根目录执行 `python3 production/handoff.py`。打包前会核实交付目录的 SHA-256 清单，打包后再读取压缩包，逐个比对内容。脚本会更新根目录同名的两份本地归档，Git 忽略这两个文件。

两份归档和[合作放映包](partner/README.md)均在包内根目录保留 [WORK-ADOPTION.md](../WORK-ADOPTION.md) 和 [licenses/ai-context/](../licenses/ai-context/)。许可文件放在 `deliverables/` 外，不改变原交付清单。授权范围及生效状态请查看随包配置。

- `十二号站_完整交付.zip` 包含 README、创作准则、源稿与脚本、九组交付物、文件清单、离线总览、玩家视角剧情稿和合作放映文件。解压后打开 `十二号站/deliverables/index.html`。
- `十二号站_无剧透物料.zip` 除许可文件外，仅含两张主视觉、30 秒竖版预告与字幕。
