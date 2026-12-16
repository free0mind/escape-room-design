# 《十二号站》合作伙伴介绍片制作记录

这支影片是对原交付包的独立演示。成片位于仓库根目录的 `合作演示`。原来的 `deliverables` 及其校验清单保持不变。片头使用项目指定的名称 `astra6.3`，用剧中 26:20 百叶展开展示从台本、空间校对到玩家预演的流程。

## 时间与声音

| 片中时间 | 画面 | 声音 |
| --- | --- | --- |
| 00:00–00:24 | 新拍的模型工作台、制作流程、交付素材墙 | 新编主题动机与机械拟音 |
| 00:24–03:24 | 原三分钟影片全部 4,320 帧直接拼接 | 原片连续 180 秒声轨，整片统一编码 |
| 03:24–03:51 | 联排导入、首页、海报、原速和 60 倍速通排 | 伴奏、操作反馈，快进不播放加速的剧内声 |
| 03:51–04:05 | 联排上区 4 秒、时间轴 5 秒、A1 眼位 5 秒 | A 路第 191–205 秒连续播放，对应剧中 26:11–26:25。仅有电平和边缘渐变处理 |
| 04:05–05:09.5 | 拖动、会合段三份资料、路线、场景、总装、俯视走位和两套机关 | 伴奏与动作提示 |
| 05:09.5–05:20 | 从总览试听 M03 和 M06 | 分别从原曲 7.50 秒和 22.50 秒进入，各 5.25 秒 |
| 05:20–05:55 | 导演及各工种的五份样张、总览原目录和全部 397 个文件名 | 主题变奏 |
| 05:55–06:00 | 工作台反向镜头，试排与工程复核 | 妹妹敲盆的节奏收束 |

`reelplan.py` 统一维护 24 fps 时间点、19 章入口、说明文字与字幕。浏览器以 1440 × 732 的 CSS 视口、4/3 像素比逐帧绘制 1920 × 976 图像。原页面只在投影视口调整边距、滚动位置、可见区域和演示时钟。下方独立保留 104 像素显示说明，点击光圈和鼠标后期合成。操作段不插入章节转场。分本与导演手册选自实际 PDF，图表根据原 CSV 高亮和重排。目录按文件夹归类排成四列，保留完整文件名和扩展名。

## 重新生成

已在 macOS、Blender 5.2.3、FFmpeg 9.0.2、Python 3.13、Node 24、Playwright 1.62.1 和本机 Chrome 验证。需要 `production/requirements.txt` 所列依赖、可由 Node 解析的 Playwright、`pdftoppm`、`ffmpeg`、`ffprobe` 和系统黑体、Menlo、Helvetica Neue。Chrome 可通过 `CHROME` 指定路径。保持原交付包相对位置，以下命令在项目根目录执行。

```sh
.venv/bin/python production/verify.py --strict
.venv/bin/python production/partner/pages.py
node production/partner/record.cjs desk eye fine script slices
node production/partner/site.cjs
node production/partner/orbit.cjs
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup deliverables/04_Blender/ST12.blend -t 4 --python-exit-code 1 -P production/partner/deskfilm.py -- master
.venv/bin/python production/partner/mix.py
.venv/bin/python production/partner/finish.py
.venv/bin/python production/partner/share.py
.venv/bin/python production/partner/screen.py
.venv/bin/python production/partner/audit.py manifest master send
node production/partner/playcheck.cjs
.venv/bin/python production/partner/package.py
```

工作台渲染在单独的 Blender 后台进程中进行，只读取总装。脚本复用 `.build/partner/shoot` 内已完成的图像。若修改灯光、相机或模型，请先将这一缓存移到其他目录再运行。跨设备重渲染可能产生细微的采样和字体差别。

`finish.py` 生成本地高码率母版，`share.py` 生成保留原分辨率、章节和声轨的双遍编码分享版。仓库收录可直接播放的分享版。放映页、封面及分享版放在同一目录即可离线使用。播放器支持的内嵌章节各有差异，放映页提供同一组入口。画面已有中文说明，SRT 另供剪辑或检索使用。最后一条命令将分享版、放映页、封面、索引、字幕以及[作品采用配置](../../WORK-ADOPTION.md)和[同版协议](../../licenses/ai-context/)打包成离线放映包，校验压缩包内每个文件的摘要。

校验包括母版逐帧摘要比对、各段音源相关性、联排与声画时钟、目录条目及曝光时长、字幕时间、章节入口和浏览器跨接点播放。中间帧和检查日志存入 `.build/partner`。
