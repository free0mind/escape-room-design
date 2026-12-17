# 十二号站第二版　制作源码

成片和工程都已经随项目保存。只看作品、转模型、替换音轨、模拟联排，请先看 [第二版导引](../README.md)。下面是继续改本、改模型和复查时用的制作记录。

## 开始前

- 命令都从含 `V2` 的项目根目录运行。`plan.py` 按自身路径定位 `V2/deliverables` 的九个子目录。中间文件写入根目录下的 `.build/v2`。许多导出命令会直接更新交付文件。另开一份工作副本，保留最初下载的校验文件用于对照。
- 普通脚本所用环境为 Python 3.13.13，见 [requirements.txt](requirements.txt)。另用 FFmpeg / ffprobe 9.0.2、Zstandard 命令行、Poppler 和 C++17 编译器。读写 PDF、标题、剪辑字卡和纹理使用制作机上的中文、拉丁与西里尔字库，参见 `paper.py` 等文件中的字体路径。换平台需指定当地可用且有权使用的字体并重查排版。
- `bpy`、`mathutils`、`bmesh` 等由 Blender 5.2.3 LTS 自带，含这些库的脚本交给 Blender 自己运行。制作机为 macOS，渲染用 Cycles，部分镜头支持 Metal。体感详模与全景在 CPU 上渲染。程序物料与运动数据可重新计算，图像生成的原片、压缩编码、字体和不同渲染设备的结果不保证逐字节一样。
- 浏览器检查用 Node 24.16、Playwright 1.62.1 和本地 Chrome。入口是 `proofsites.cjs`，测试用独立、离线的浏览器上下文。GLB 复查用 `gltf-validator` 与 Three.js 0.180。`ledger.mjs` 使用 `@oai/artifact-tool`，需要有相应环境才能重做工作簿。浏览成品不依赖上述制作工具。没有把第三方运行环境、逐帧渲染缓存或聊天会话打入作品。
- 第一版仍在原目录。只使用本版的 [创作准则](../.agents/skills/live-escape-direction/SKILL.md) 与 [修订记录](../notes/修订依据.md)。两版的房间、台词、演员、道具和时码不能混用。

## 最短复查

核对下载的文件时运行以下检查，不带 `write`。`preflight.py` 会复核离线链接、CSV 列数、PDF 页与正文、SVG/XML、工作簿、图片、素材目录和两套 SHA-256 清单。未附本地高清母版的仓库仍有完整的六分钟分享版。单独打开播放器时浏览器会尝试下一个可用片源。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r V2/src/requirements.txt
.venv/bin/python V2/src/preflight.py docs catalog strict digest
```

只想核对交付文件，可在 `V2/deliverables` 下执行 `shasum -a 256 -c SHA256SUMS.txt`。在 `V2/合作演示` 下同样适用。校验值按文件字节计算，不能先批量转换换行符、文件名或文本编码。

## 各部分从哪里改

### 01　剧情、走位、分本与联排

1. 玩家阅读稿在 [output](../output/十二号站_玩家视角完整剧情.md)，保留 A、B 两路和合流后的单一叙述。`folios.story()` 排 PDF，`fiction.py` 生成单文件阅读器。表演用的从 `act1.py`、`act2.py`、`act3.py` 改起。`cues.py` 负责时间记法，`book.py` 展开场次、事件、台词、触点和观众在场状态。`show.json` 按场内秒数排，不把 A、B 接成两段。
2. `plan.py` 存轴线、墙、门、窗和空间编号。`stage.py`、`troupe.py`、`blocking.py`、`eyeline.py` 处理学生和演员经过的路径、落脚、朝向、落座和灯下焦点。`runcheck.py` 核对主版。`shortway.py`、`inside.py` 与 `branches.py` 处理两套替代路线。`handling.py`、`roles.py` 处理交接、取件、换件与岗位表。`spectators.py` 含边座复排记录。改变路径或时间要把三本各走一遍。
3. `paper.py` 是共用纸面排版。`folios.shared(走法)` 与 `folios.actors(走法)` 分别出全程本、演员分本，走法用字符串 `贯通`、`北侧` 或 `内循环`。`callbooks.py`、`director.py`、`floorforms.py` 生成岗位补充、导演与记录用纸。`rail.py` 绘制总谱和流程图，`railcheck.cjs` 查视口和文字。`ledger.mjs` 生成七张表，回读后试改一项并撤回核对公式。导出在 `.build/v2/xlsx/outputs` 的单独目录，查验后才替换工作簿。
4. `devices.py`、`logic.py`、`mechanical.py`、`electrics.py` 负责位置、动作时窗、状态推演、设备及电气图。`architecture.py`、`elevation.py`、`draft.py` 和 `cad3.py` 生成二维套图、剖立面、模型空间和原生三维 DXF。`silhouette.cpp` 从三角面计算制图轮廓。图册用毫米，场景数据用米。`A31` 为详细总图，`AX3` 为三维交换。

### 02　场景、角色与随身件

- 造景从 `atelier.py`、`surfaces.py`、`structure.py`、`rooms.py` 开始。设备、柜子和陈设分在 `machines.py`、`cabinets.py`、`furniture.py` 等文件。`people.py`、`rigging.py`、`fingers.py` 管五个角色的结构与动作。`cinema.py`、`motionlab.py` 管八处表演与机位。`measure.py`、`clearances.py` 读取物件实际包络。
- `publish.py`、`native.py`、`portable.py` 和 `install_objects.py` 负责独立场景、两套总装、路径整理与回读。`handkit.py` 和 `emitkit.py` 处理 28 组手持与替件。`negative.py`、`negrun.py` 处理旧卷片场及 24 组片场道具。`artfloor.py` 对照四组资产生成点件册与逐件摘要。改贴图必须重查单体目录与相对层级。`finishcards.py` 把六件纸面更新到单体、缩略图及网页资产。先按脚本开头准备临时文件，核对六张图后再发布，随后重做点件册和空场灯光数据。
- `tailoring.py` 在建模时修整裤料与外套的内外关系，调整领口上沿、前襟和莉达布条的刚性分区。已随 `people.cast` 执行。`refit.py` 是制作中批量修订早期工程的记录，需要当轮制作缓存。收到的工程已经调整完。改骨骼后，需要从 Blender 重取网格与姿态，再烘焙接触光，更新 GLB、独立看景页、图鉴和需要重拍的摄影。
- `unitwork.py` 的 `T1`、`T2` 各有运动机构。`bench.py`、`motionverify.py` 检查代表帧、运动段与分解组件。`blockfilm.py` 处理三套 70 分钟全程走位，`stitch.py` 为 34:36–34:42 单独保存手指与灰巾。`tour.py`、`travelling.py`、`gate.py` 分别保存展示、空场、先导机位。`complete.py` 汇合 11 个场景和所用图像。六秒动作和先导机位另交独立工程。
- `extract.py`、`gait.py`、`bindpose.py`、`webdata.py` 将原生模型取出为浏览器的索引网格、骨骼、步态和材质。`contactlight.cpp` 计算接触阴影。`exchange.py` 另出 GLB，`checkexchange.py`、`checkglb.cjs`、`readmodel.cjs` 对照结构、姿态和载入。成品网页直接读 `04_Blender/交互` 内的文件。改网页界面无需重新烘焙模型。

### 空场实时看景

[空场踏勘](../deliverables/04_Blender/空场踏勘.html) 共用网页网格。改了不可穿过的陈设、遮挡关系、开口、材质或灯具时，用更新后的 `geometry.js` 运行 `scout.py`。它从交付网格重算空场遮挡和可行走区域，调用 `lamps.cpp` 为 18 个灯位计算六面深度图，重建 `04_Blender/交互/踏勘.js`。不依赖旧渲染缓存。完成后运行 `portal.py quick` 发布页面，`node V2/src/proofscout.cjs all export` 重走 72 条路线并保存检查表。更改后复核表内步进数和网页中的引用，再更新一次目录。此页的 `scoutlight.js` 单独启用置景光和手电。六处印件跟随图鉴的通用材质库。它的寻路与演出调度没有数据回写。

### 03　声音与场内影像

- `press.py` 编排实物单据，可结合 [图像记录](../art/图像提示词.md) 和交付目录中的照片、贴图、海报继续制作。`score.py` 合成分曲并导出音符，`noises.py` 生成拟音变化，`mix.py` 按两线做声像、时长和落点，`soundrack.py` 整理声库、演员录音位置及回填。`proofrestore.py` 可用临时测试音验证两路回填，测试音不会写进作品。
- `filmindex.py`、`reels.py` 连接旧卷摄影与场内 16 个文件。`printreels.py` 按 12 fps 做剪接、停格、双画面、转印纹理及字幕。`sleeves.py` 另出海报帧，`optics.py` 处理网页内 14 路可投到三维表面的文件。Q4a 双窗直接使用正片，Q5e 是独立遮黑测试。`inspection.py read` 和 `inspection.py book` 从编码完成的文件解码，复查帧数与时间，交给 `contactbook.py` 做放映册。
- 网站里的话是台本或字幕。排练用音频未伪造演员声音。要用本店录音时见 [素材说明](../deliverables/06_素材/使用说明.md)。`takepack.js` 在浏览器本地打包录音，`proofsound.cjs` 检查读取和导出。

### 04　续拍与重新剪辑

小改时直接复制一份相应的独立 `.blend`，从已打包的场景、骨骼与镜头继续。要从头造景才需要 `surfaces.py` 和 `motionlab.py`。后者在写下草模后还要渲染试片，因此 `prep` 后也要给样片参数。以下使用普通的 POSIX shell，`BLENDER` 应指向实际的后台程序。只运行相关步骤。原材料已经提供时可以跳到相应的出片环节。

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
P=V2/deliverables/04_Blender
V=.venv/bin/python
mkdir -p .build/v2/check .build/v2/render
station12_blender() {
  "$BLENDER" -b --factory-startup -t 6 --python-exit-code 1 "$@"
}

# 仅在需要从源造景时重做草模与检查片
"$V" V2/src/surfaces.py
station12_blender -P V2/src/motionlab.py -- prep B 1 0 768

station12_blender .build/v2/draft.blend -P V2/src/survey_renders.py -- rooms roof

# 正式玩家镜头。每条单独读取交付工程，保留造型和局部追光。两版共 3840 帧。
for n in 1 2 3 4 5 6 7 8
do
  station12_blender "$P/十二号站_02_总装.blend" -P V2/src/plates.py -- B "$n" 1920 12 0 239 render native
  case "$n" in
    2|6) samples=13 ;;
    *) samples=12 ;;
  esac
  station12_blender "$P/十二号站_02_压光预演.blend" -P V2/src/plates.py -- D "$n" 1920 "$samples" 0 239 render native
done
"$V" V2/src/screening.py B12345678 D12345678 audit

# 也可以跳过重建，直接从交付的检视版、压光版分场工程渲染。
# 末尾的 native 保留文件里的灯光，避免重复挂灯。以关闸镜头为例，另存到 .build/v2/review。
station12_blender "$P/十二号站_02_总装.blend" -P V2/src/plates.py -- B 8 1920 12 0 239 review native
station12_blender "$P/十二号站_02_压光预演.blend" -P V2/src/plates.py -- D 8 1920 12 0 239 review native
# 同一文件夹中已经写完的帧会跳过。满意后再将新帧放入 render/B8、render/D8，并重新编码、核对。

# 整站、旧卷、空场、全景、两套机电和先导摄影，分别读独立工程
station12_blender "$P/展示摄影_02.blend" -P V2/src/tour.py -- render
"$V" V2/src/screening.py G
station12_blender "$P/旧卷摄影_02.blend" -P V2/src/negrun.py -- render
station12_blender "$P/空场摄影_02.blend" -P V2/src/travelling.py -- render 1 5 7 11 2 3 4 6 8 9 10 12
station12_blender -P V2/src/sphere.py -- 4096 36 BD 73182465
station12_blender -P V2/src/rackplates.py -- T1 T2
station12_blender -P V2/src/vertical.py -- run
"$V" V2/src/proofvertical.py export
"$V" V2/src/gaze.py
"$V" V2/src/proovesphere.py final
"$V" V2/src/inserts.py T1 T2 walk
station12_blender -P V2/src/portfolio_sets.py -- print A02 C03 E02 V N L M U Y01 Y02 Y03 Y04 Y05 Y07 Y14 Y18 Y19 Y20 Y21 Y22 Y23 Y25 Y28
"$V" V2/src/modelfolio.py
"$V" V2/src/featurette.py film short
```

- 工作光 B、体验光 D 的场次从 1 起算。每个镜头的帧文件从 0 到 239，对应原生工程第 `(场次 − 1) × 240 + 1` 到 `场次 × 240` 帧。第七、八段的手指有单独一组追光曲线。全景取样点见 [全景相机表](../deliverables/04_Blender/全景相机.csv)。不要把压光镜头做自动提亮。
- [全景同帧复核](../deliverables/04_Blender/全景同帧复核.csv) 还会检查局部材质的明暗差。例如井舱画面中教授的头发只占一小块，整幅相关系数仍高时，这块也可能发黑。遇到局部异常，先看 `.build/v2/check/sph-场次.jpg` 的左右对照，再单独从该场交付工程另起一次渲染。上面的 D 路参数传入后，`plates.py` 自动扣 2，故压光第 2、6 段实际各 11 采样，其他压光段各 10 采样。
- 上面是分工序的调用示例。模型有改动时，先同步依赖它的原生工程、网页模型、影像、图册与清单。许多渲染器会跳过所指定路径下已有的完整帧。同一版本中断可续算。换版本先隔离旧缓存，避免一段里混入两个版本。传入相同的帧目录时只能有一个写入者。
- `moviola.py` 汇合带原尺寸的镜头、图形和 48 kHz 声轨。`inserts.py` 取运动数据做读数。`featurette.py` 分别剪三分钟横片与三十秒竖片。三分钟片连同 `.build/v2/edit` 中的无损混音要一直保留到合作片合成完毕。
- `vertical.py` 逐段加载 [先导摄影工程](../deliverables/04_Blender/先导摄影_02.blend)。竖屏相机和相机标记均保存在对应场景里。需改构图时，连同 `FRAMING`、`gate.py` 出的摄影工程和摄影表一起调整。只临时切换当前相机，在正式渲染时可能被时间轴的镜头标记覆盖。用 `proofvertical.py` 比较竖屏原片与同一帧横屏原片的共视区域。先导片素材齐全后加 `export` 导出逐帧表。

### 05　总览与合作影片

`portal.py` 以剧本和模型资料构造网页记录，复制页面、样式与脚本，最后写 `界面/目录.js`。只改界面可以传 `quick` 跳过记录重建。目录包含各文件大小，交付目录最后一次改动后必须重建。目录不收自身与外层校验文件。

1. 页面检查用本机安装的 Playwright。`proofsites.cjs 1440 390` 查首页，`proofdesk.cjs 1440 390` 查联排。`proofroutes.cjs`、`proofduet.cjs`、`proofprojection.cjs`、`proofgaze.cjs`、`proofatlas.cjs`、`proofbench.cjs`、`proofsound.cjs`、`proofpair.cjs final` 分查走位、双目对照、投影、全景、单件、机电、音轨与影片。它们核验的是数字文件与浏览器表现，现场仍要做满场试排。
2. `acquire.cjs` 和 `samplehouse.cjs` 在实际离线页按固定时钟取帧。`partnerlayout.cjs` 记录画面区和鼠标操作。工作区显式指定 Playwright 的模块路径时可在以下命令前设置 `NODE_PATH`。使用同一套浏览器、字库和显示比例，避免跨片段时控件移位。
3. `partner.py` 拼开篇、插入原三分钟片、切入操作录像与文件展示。片尾目录依赖最终总览。`check` 复核章节、帧数、母版中间段对应的视频包、A 路声轨和目录显示时间。更改首页、时间轴、文件名或文件大小后重新采集受影响的片段并合成。

```sh
# 更新了单体、带贴图工程或影片时，先重做对应检查
station12_blender -P V2/src/nativeproof.py -- export
.venv/bin/python V2/src/verify_delivery.py export
.venv/bin/python V2/src/jobmeta.py apply
.venv/bin/python V2/src/portal.py
node V2/src/proofsites.cjs 1440 390
node V2/src/acquire.cjs desk rail eye log overwrite
node V2/src/samplehouse.cjs open story rooms orbit cast machine library tree overwrite
.venv/bin/python V2/src/partner.py mix lead tail join share check
# 网格、图鉴和灯位已通过检查，导出可单独传阅的三维页面
.venv/bin/python V2/src/fieldkit.py prepare
.venv/bin/python V2/src/fieldkit.py publish
node V2/src/proofkit.cjs final
.venv/bin/python V2/src/kinema.py
node V2/src/proofwatch.cjs
```

[随身看景](../合作演示/十二号站_随身看景.html) 把空场及图鉴的几何、骨架、材质图、可走范围和深度图放到单一 HTML。只改界面时可复用缓存跳过 `prepare`。正式核查在独立目录改名后断网打开，解码后比对顶点缓冲区摘要，并逐一绘制 232 件模型。桌面与窄屏测试用浏览器模拟，实际机型的帧率请另测。该文件有剧透，请勿混入无剧透物料。

### 06　交付复查

[原生工程回读](../deliverables/04_Blender/原生工程回读.csv) 记录全部 247 个文件的字节、摘要、起止帧及场景对象。一个骨架数据块可供多个对象使用，跨场景的网格累计包含复用。点件数以独立编号为准。改了单体要先重新出单体总索引。`verify_delivery.py` 从交付文件重新检查三种版本的时长与台词、空场路线、CAD 和交换文件、信号表、音频与影片。加 `decode` 可做整片解码。加 `export` 时要求所有影片齐全，并在交付区写入校验结果。默认结果存入中间工作区。更新结果后再发布总览与拍摄合作影片。

`jobmeta.py` 处理摄影样张中的渲染作业注释，核对像素或压缩图流。`preflight.py` 的 `write` 只在有意重建档案时用。若执行 `private`，可在环境变量 `ST12_EXCLUDE` 临时列出需要排查的特定标识，逗号分隔。检查结果在本地工作区。交付前还应人工查阅主视觉、演员各场动作、后排观察位与三部成片。

```sh
.venv/bin/python V2/src/preflight.py private docs catalog strict write digest
.venv/bin/python V2/src/release.py
```

打包需要根目录的两份配置记录及 `licenses/ai-context`，见 [本版配置](../../WORK-ADOPTION.md)。`release.py` 在 `V2` 下分别写入完整交付、合作放映、无剧透物料，包内再做逐文件校验。该脚本不推送、不修改授权记录。版本变动时应由维护人核对相应作品快照、目录对象与校验值。

放映页有三种复查场合。运行 `node V2/src/proofwatch.cjs` 检查本机内容，有高清版就用高清版，只有仓库内的分享版时自动检查回退。若要单独检查离线放映包，将解压后的放映目录放到 `.build/v2/check/合作放映_第二版`，确保其下直接有 `index.html`，再运行 `node V2/src/proofwatch.cjs archive`。此时还会检查跳到正片和各演示章节、循环播放及完整档案入口的隐藏状态。浏览器测试在独立的无头浏览器里运行，播放时钟不使用本机音频输出设备。A 路声音、画面时间戳与高清版中段的 4,320 帧由 `partner.py check` 直接解码核对。
