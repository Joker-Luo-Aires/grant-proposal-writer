# 可编辑 PowerPoint 配图与 Word 插图

## 按正文位置选图

从[章节目录](module-map.md)选择本节。按[图在正文中的作用](figure-roles.md)选择场景与原理、内容关系、总体方案、分项方法、前期成果与条件的版式。创新和进度图仅按需补充。按正文主次查[配图库](diagram-library.md)，不限图数。

技术路线先按[分析与构图](engineering-route.md)判断科学问题、研究任务与模块的关系。其他图按本图目的选择适用的步骤。需要科研插图时，方案已定也要做[模块级论文查图与授权核实](illustration-sourcing.md)。

## 每次绘图都要做到

1. 从实际材料提取目的、位置、编号、题注与证据。分析用户参考图，按 Word 纸张、所在节页边距、分栏和可用高度算图面宽高，先安排内容和传递关系，再设 PPT 画布比例，不固定 16∶9。保持几何与图像比例。图样仅说明组织关系，不额外要求用户填写 JSON。
2. 建立原生可编辑 PPTX，每页一幅。按阶段与模块分组并用有含义的对象名。标题、文字、框线、带关系说明的箭头、公式和逻辑关系用原生对象，必要时使用原生表格或带数据的图表。真实实验照片、CAD、云图、论文图及复杂科学图形作为独立可替换的局部图片。禁止 AI 生图、整幅位图叠字或另画 PNG 充当交付图。先完成原生初稿并预留图位，再按模块查论文、核对许可，将选中的真实科研插图实际嵌入对应模块并调整布局。无需等待用户确认初稿。
3. 定稿保存后用 PowerPoint 重开此文件，逐页 Slide.Export，默认宽 2400 像素。打开导出原图，逐页确认无乱码、裁切、越界、线压字、错误连接或公式丢失。先改源图再重导。
4. 将同一批 PNG 居中等比嵌入 Word 副本的相应正文与题注之间，保留题注域和交叉引用，图与题同页，避免重复编号。无原稿则建立带题注的 Word 配图稿。用普通空格或段落格式排题注。只写文字时无需制图。
5. 按[成图复查](figure-review.md)对照实际 PPT、高清 PNG、缩略图、灰度、低饱和与 Word 页面。查内容与素材、视觉重点、布局和每条箭头。发现问题主动修正、重新导出并更新副本，直至通过或如实报告剩余问题。逐页核对 PPTX、PNG、Word 嵌入字节和图片来源清单并一起交付。

## 技术路线图的公式录入

技术路线图的整个可见画布不出现文献引用标号，包括图内标签、角标、箭头、图例和图底。图源与许可放到随附清单或 PPT 备注。图中所有公式和数学符号均用 PowerPoint 公式编辑器生成可编辑的 Office Math（OMML）对象，包括行内单个变量、希腊字母、坐标及上下标。禁止用普通文本、字体样式、手调基线或公式截图代替。 重新打开后按[成图复查](figure-review.md#技术路线图的引用与公式)逐一确认。只修改插图时保留用户正文原有的公式和编号。

布局 JSON 的 text 提供排版原文。在同级 equations 中按文字键填写一个或多个片段，match 必须在对应对象的同一行唯一匹配。每个片段会替换为原生公式。示例见 [15-route](../assets/engineering/15-route.json)。以下为一段完整的字段示例。

```json
{"text":{"label":"距离 d","law":"速率 v = s/t"},"equations":{"label":[{"match":"d","math":"d"}],"law":[{"match":"v = s/t","math":["v","=",{"frac":["s","t"]}]}]}}
```

math 的字符串表示数学字符，数组依次拼接。plain 表示正体。sub、sup、subsup 分别接受底数与下标、底数与上标、底数与下标及上标。frac 取分子、分母，under 取算子、下方条件，norm 取一个操作数。支持嵌套。可用 scale 微调公式相对字号。改写文字须同时更新匹配项，勿用普通文本填补匹配失败的公式。超出脚本能力时改用桌面 PowerPoint 的“插入公式”功能，保留可编辑结构后再导出。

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
python scripts/grant_figure.py 技术路线 --figure 16-literature D:/work/图位初稿 --draft-only
python scripts/grant_figure.py 技术路线 --figure 16-literature D:/work/文献配图版 --proofs D:/work/校样
python scripts/grant_figure.py 技术路线 --figure 14-fusion --prompt 绘图
python scripts/grant_figure.py 创新点 --prompt 文字
python scripts/grant_figure.py 三类示例 D:/work/示范
python scripts/grant_figure.py D:/work/本项目.json D:/work/研究内容 --word D:/work/正文副本.docx --caption "图2 研究内容与目标" --mm 145
python scripts/grant_figure.py D:/work/修改后.pptx D:/work/第二版 --word D:/work/示范.docx --keep-captions --sources D:/work/来源.json --proofs D:/work/校样2
python scripts/figure_audit.py D:/work/第二版.json --pptx D:/work/修改后.pptx
```

- 加 `--prompt` 只输出对应章节文字、绘图或图文提示词，输出图文时各条独立选用。加 `--template` 可查看该章可选写法与示例。指定 `--approach` 和写法名称，仅复制本章提示词与写作建议。省略查询选项并传入输出前缀时，有图样的章节默认按第一幅配图生成内置演示。用 --figure 可单选本节图样。三类示例专门演示研究内容、总体方案及可选的创新对照，不可将演示内容当成申请人材料。正式绘图用修改好的 JSON，或用代码创建项目专用的可编辑 PPTX 后直接传入路径。多页项目优先准备一份完整 PPT，按图序一次插入。使用已有 PPT 时源文件保持原位，交付时连同它一起提供。
- 在工作副本中按顺序放置独占一段的 `[[图1]]`、`[[图2]]` 等。数字为源 PPT 页序，正式图号由题注决定。保留原有题注时用 `--keep-captions`，否则用 `--caption` 逐页传入完整图号和题名。无现成标记时由助手对照正文在副本中准备，勿让用户自行插图。新建副本不得覆盖原件。脚本找不到唯一插图点时停止并报告，不能默默追加到文末。
- 保持页数、顺序与图意对应时，用已插图 Word 和改过的 PPT 重跑。按内置图对象名更新图片，保留段落、编号和题注。图序改变、增删页、表格内或多栏版面，先在副本中重新对齐插图位置，按实际栏宽指定尺寸或做定向插入。已有图题的改字需单独处理。脚本按所在节和最窄栏限制图宽，非等宽栏或表格内单独核对可用宽度。用 --mm 设置上限。脚本写出的同前缀 JSON 是核对与来源清单，不能作为绘图布局。
- 简版技术路线可用 [分层样例](../assets/route.json)，进度图用 [时间条样例](../assets/engineering/09-schedule.json)，同样先保存 PPTX。分层的 rows 每行 1 至 3 项，link 为从上一行进入本行的 solid、dashed 或 none。多对多关系需自定义连线。进度图 periods 和 tasks 指明时段与任务，start 和 end 为从 1 开始含两端的序号。

**两轮制作。** `--draft-only` 只生成 PPTX，布局中的图片位置保留为原生图位。先看初稿，再检索并配置项目 JSON 的 images 与 credits，去掉该选项，用新前缀从修订布局生成含图版。也可在初稿副本中替换图位，再把保存好的 PPTX 传给脚本。图样 16 内含获许可的示例图和逐图记录，演示可直接运行。复制布局时保留同目录下的 yuan-2025 子目录。新课题不得原样套用。

**来源文件与复核。** 有图片且未在布局中记录时用 `--sources` 传入 UTF-8 JSON 数组，一张图片一条。由助手按实际资料编制。页码从 1 起，object 必须是 PPT 选择窗格里该页唯一的图片名。以下仅示范格式，勿将样例权属带入实际项目。

```json
[
  {"slide": 1, "module": "实验布置", "object": "装置正视图", "origin": "申请人提供的装置照片 02，显示测点位置", "rights": "申请人已确认允许用于本申请并随源图交付", "edits": "等比缩放，未改数据"}
]
```

单页布局内的 credits 是同格式数组，省略 slide，按实际页序自动编号。也可用 --sources 传入上一版的核对清单，图片有变动必须更新相应记录和摘要。论文图在 origin 写作者、题名、DOI 或链接、图号、子图与适用条件，在 rights 写实际许可及署名要求。可用 `@native` 作 object 按模块补充原生重绘的依据和用途。纯原生图默认记录输入文件名，正式交付前补齐必要的原文位置或参考出处。图片缺项、重名、多余条目或与提供的 sha256 不一致时先核对，保留 PPTX，不编造来源。清单按页记录图片摘要、原生对象、分组、常用直箭头尺寸和提醒。重复素材须核实，不自动判错。

## 连线与图位核验

- 完整布局中用 `relations` 将每条模块间箭头的键指向一处独立的关系文字键，例如 `{"主线":"输入说明","回路":"更新说明"}`。两个文字对象分别用 `text` 行定位并在 `text` 字典写入“输入温度记录”“反馈新坐标”。同一条折线只需一处标注。参照图样 15、16 给文字留出足够间距。
- 简版分层布局在有连线的行上用 `relation` 给出短语，分支不同可按从左至右的箭头顺序给出字符串数组。详见 `assets/route.json`。旧数据可继续使用，未标关系的连线须人工复查。
- 实体、构型和案例用 `image` 行保留位置，定稿在 `images` 和 `credits` 中逐项补齐。图底不放书目信息。脚本将可用来源写入图片说明，完整信息另随清单提供。原稿自带的署名要求要逐项核实。
- 生成器检查已声明的箭头与文字配对。审计脚本复查导出前的 PPT 对象，提示可疑的图内引用、图位及失效标签。没有声明的自绘箭头、没有预留的构型图位、真实关联与标签距离仍须对照初稿和渲染图人工检查。

用 [figure_audit.py](../scripts/figure_audit.py) 复验文件与嵌图，同目录且文件名不变时可省略 `--pptx`。两条命令都可用 `--proofs` 指定新的校样目录，生成缩略、灰度、低饱和和按 Word 嵌图宽估算的 96 dpi 预览，禁止拿校样替代原图。程序不判定学术正确性、授权有效性、复杂路径遮挡和渲染质量，需实际读图与查验 Word 页面。
