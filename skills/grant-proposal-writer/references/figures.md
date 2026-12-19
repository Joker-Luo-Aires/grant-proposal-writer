# 可编辑 PowerPoint 配图与 Word 插图

## 按正文位置选图

从[章节目录](module-map.md)选择本节。按[图在正文中的作用](figure-roles.md)选择场景与原理、内容关系、总体方案、分项方法、前期成果与条件的版式。创新和进度图仅按需补充。按正文主次查[配图库](diagram-library.md)，不限图数。

工程类研究方案有明确计算或实验步骤时，按[分区技术路线图](engineering-route.md)组织。先画操作及依据，再排框和箭头。若只需总览，可选 02。

## 每次绘图都要做到

1. 对照本次正文确定每幅图的唯一目的、位置、编号、题注和可用素材。空白示例不作项目成果。无需用户填写脚本或 JSON。
2. 先制作本地原生可编辑 .pptx，一页一幅。文字在文本框或形状内部，边框、箭头、标注与图表可独立选择。复用样例时同时改关系、布局和文字。优先原生对象，需要时用原生表格、公式或带数据的 PowerPoint 图表。照片或原始实验记录可作独立、可替换的局部证据，注明来源。禁止直接用 AI 生成任何插图、图层或底图，禁止把成品图当背景叠加几个文本框，禁止另画一份独立 PNG。
3. 保存最新 PPT，重新打开该文件，用 PowerPoint 的 Slide.Export 导出每一页。PNG 默认宽 2400 像素。检查实际导出图，确保无乱码、裁切、越界、线压字、错误连接或公式丢失。遇到问题修改 PPT 后重导。
4. 将这批导出文件以嵌入方式放在 Word 副本的对应正文段落和图题之间。图片居中等比，图题与图同页，图前引出目的，图注解释符号和条件。保留已有题注域、文献与交叉引用，避免重复编号。图源、PNG、Word 作为一组交付。缺少原稿时给出带题注的 Word 配图稿。只写文字时无需制图。
5. 从 Word 包中取回每张图，核对与 PPT 导出的 PNG 字节相同。再用实际 Word 版面检查分页、图号、图注、位置、清晰度。手改 PPT 后从修改的源文件重新导出和插入，Word 内的 PNG 不会自行更新。

## 调用方法

将路径替换为实际位置。默认使用当前 Windows 本机 PowerPoint、PowerShell、Python 3.10+，依赖 python-pptx、python-docx、Pillow。脚本为 [grant_figure.py](../scripts/grant_figure.py)。PowerShell 优先使用 pwsh。只处理本地可信文件。不要修改系统执行策略。未装 PowerPoint 或脚本无法调用时，保留 PPT，在可用的桌面 PowerPoint 中逐页导出后用相同方式嵌入 Word。若依然不能完成，明确指出未完成环节，不得用 AI 生图或独立画图补位。

以下命令从 Skill 根目录运行，使用当前解释器及本次任务可写的绝对输出路径。所有输出用新前缀，现有文件受保护。

```powershell
python scripts/grant_figure.py --list
python scripts/grant_figure.py 摘要 --prompt 文字
python scripts/grant_figure.py 技术路线 --approach "从命题到反例"
python scripts/grant_figure.py 研究内容 --prompt 图文
python scripts/grant_figure.py "研究方案（技术路线）" --prompt 绘图
python scripts/grant_figure.py 技术路线 --figure 15-route --prompt 绘图
python scripts/grant_figure.py 技术路线 --figure 14-fusion --prompt 绘图
python scripts/grant_figure.py 创新点 --prompt 文字
python scripts/grant_figure.py 三类示例 D:/work/示范
python scripts/grant_figure.py D:/work/本项目.json D:/work/研究内容 --word D:/work/正文副本.docx --caption "图2　研究内容与目标" --mm 145
python scripts/grant_figure.py D:/work/修改后.pptx D:/work/第二版 --word D:/work/示范.docx --keep-captions
```

- 加 `--prompt` 只输出对应章节文字、绘图或图文提示词，输出图文时各条独立选用。加 `--template` 可查看该章可选写法与示例。指定 `--approach` 和写法名称，仅复制本章提示词与写作建议。省略查询选项并传入输出前缀时，有图样的章节默认按第一幅配图生成内置演示。用 --figure 可单选本节图样。三类示例专门演示研究内容、总体方案及可选的创新对照，不可将演示内容当成申请人材料。正式绘图用修改好的 JSON，或用代码创建项目专用的可编辑 PPTX 后直接传入路径。多页项目优先准备一份完整 PPT，按图序一次插入。使用已有 PPT 时源文件保持原位，交付时连同它一起提供。
- 在工作副本中按顺序放置独占一段的 `[[图1]]`、`[[图2]]` 等。数字为源 PPT 页序，正式图号由题注决定。保留原有题注时用 `--keep-captions`，否则用 `--caption` 逐页传入完整图号和题名。无现成标记时由助手对照正文在副本中准备，勿让用户自行插图。新建副本不得覆盖原件。脚本找不到唯一插图点时停止并报告，不能默默追加到文末。
- 保持页数、顺序与图意对应时，用已插图 Word 和改过的 PPT 重跑。按内置图对象名更新图片，保留段落、编号和题注。图序改变、增删页、表格内或多栏版面，先在副本中重新对齐插图位置，按实际栏宽指定尺寸或做定向插入。已有图题的改字需单独处理。脚本写出的同前缀 JSON 是核对清单，记录图页、原生对象数与文件哈希，不用于绘图。
- 简版技术路线可用 [分层样例](../assets/route.json)，进度图用 [时间条样例](../assets/engineering/09-schedule.json)，同样先保存 PPTX。分层的 rows 每行 1 至 3 项，link 为从上一行进入本行的 solid、dashed 或 none。多对多关系需自定义连线。进度图 periods 和 tasks 指明时段与任务，start 和 end 为从 1 开始含两端的序号。
