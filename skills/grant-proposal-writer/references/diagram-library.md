# 可编辑配图模板与生成方式

先判断这一幅图要让读者看清哪一种关系。下列插图使用虚构课题示范不同的图形结构。每张图都有可调布局，模板编号与申请书图号互相独立。与文字对应的虚构课题见 [同题示范](paired-example.md)。新的本子中，按出现顺序重新编号。

按[申请书目录](module-map.md)选择章节内的绘图提示词。所有 PNG 均由对应 PPT 导出。操作见 [PPT 配图与插入 Word](figures.md)。

## 如何选图

| 代号与可查看的小样 | 适用位置 | 主要图形语法 | 可填写文件 |
|---|---|---|---|
| [01 研究内容逻辑图](../assets/engineering/01-logic.png) | 研究内容总述 | 窄列写目标，宽列分主项。交接物写在箭头旁。验证单列在底部。 | [01-logic](../assets/engineering/01-logic.json) |
| [02 总体技术路线图](../assets/engineering/02-plan.png) | 研究方案总述 | 两条来源在上部独立构造，带名称的量流入共同计算，最下方列检验。 | [02-plan](../assets/engineering/02-plan.json) |
| [03 研究路径对照图](../assets/engineering/03-compare.png) | 立项依据与方法对照 | 左侧同一输入，上下相同位置是相同环节，右端同一评价对象。环节内部画出差别。 | [03-compare](../assets/engineering/03-compare.json) |
| [04 机理与测量原理图](../assets/engineering/04-principle.png) | 分项方法与变量定义 | 上层示意物理对象和采集位置，中层解释对应关系，下层写定义、变换和独立校验。 | [04-principle](../assets/engineering/04-principle.json) |
| [05 交叉对照与验证图](../assets/engineering/05-contrast.png) | 对照设计与独立验证 | 设计矩阵、计算关系、带条件的复测分支。格子的组合要有明确含义。 | [05-contrast](../assets/engineering/05-contrast.json) |
| [06 前期成果与条件图](../assets/engineering/06-evidence.png) | 研究基础与条件 | 样机、采集、样本与结果四个可替换图位，各有短题。按现有真实材料调整数量。 | [06-evidence](../assets/engineering/06-evidence.json) |
| [07 知识检索与反馈图](../assets/engineering/07-knowledge.png) | 分项方法中的知识检索与反馈 | 上区组织异构知识，中区做条件判别和证据回补，下区记录验证结果与适用范围。 | [07-knowledge](../assets/engineering/07-knowledge.json) |
| [08 创新点对比图](../assets/engineering/08-innovation.png) | 创新点 | 上方对比校时依据，下方给出新增判断与检验设计。 | [08-innovation](../assets/engineering/08-innovation.json) |
| [09 年度研究进度图](../assets/engineering/09-schedule.png) | 年度研究计划 | 行对应研究任务，列对应阶段，时间条表示任务起止与交叉安排。 | [09-schedule](../assets/engineering/09-schedule.json) |

## 统一绘图风格

**两张总图分工。** 内容图用研究标题和依赖关系，读者能从目标定位到内容。方案图换成输入、操作、模型、传递量和独立验证，不能给同一张图换标题。总图有三个分题时，正文分项题名、总图短名和局部图指向同一个对象。两个方向互相独立时不要强行串联。课题结构不适合三项加验证时，直接重排格子。

**分图要有学科内容。** 题名是操作，图内应至少能看出一种关键信息的形状。例如变量组合用矩阵，传感对象用测点和坐标，物理过程用边界与方向，数据关联用节点和关系，推理证据用来源与判据。装置、网格、云图、试验记录和软件界面优先取用户真实素材。没有资料时画原理、留待填图位或改用文字，不能伪造观测曲线。为其它学科重绘原理图时必须一并替换几何、公式和图例。

**配色与线条。** 白底，以黑字和细实线承载信息，用灰色短虚线围出同一运算域。总图采用接近原稿的浅蓝 #EAF4FD、浅紫 #F4EFF8、浅粉 #FFEBEB、浅蓝紫 #E8ECFB 做小面积题带。分图用蓝 #447898、橙 #DF8743、绿 #638A43、紫 #9271A9 区分边界，深色 #151C24 书写。普通处理用黑箭头，跨区传递可加粗并标识传递物，回传旁写清触发条件、返回位置和停止条件。颜色不独自表示正误、强弱或因果。

**排版。** 图内中文用黑体类无衬线，分区题名加粗，图内题名与图下题注分开。先按单栏实际宽度排，再决定内容密度。总图可占近整栏，窄图放不下先合并同义标签或拆分子图。边界无裁切，线不压字，标签不与箭头争位置。大段文字移回正文。公式中的上下标、物理量和单位沿用正文。导图时按实际内容控制 PPT 留白。


## 可编辑 PowerPoint 模板

[01-logic](../assets/engineering/01-logic.pptx)　[02-plan](../assets/engineering/02-plan.pptx)　[03-compare](../assets/engineering/03-compare.pptx)　[04-principle](../assets/engineering/04-principle.pptx)　[05-contrast](../assets/engineering/05-contrast.pptx)　[06-evidence](../assets/engineering/06-evidence.pptx)　[07-knowledge](../assets/engineering/07-knowledge.pptx)　[08-innovation](../assets/engineering/08-innovation.pptx)　[09-schedule](../assets/engineering/09-schedule.pptx)

## 修改布局

1. 仅打开相关小样，核对布局能否表达当前对象。复制相应 JSON 到工作目录，保持原件不变。09 进度图使用 periods 与 tasks，按[进度图说明](figures.md)修改。其余文件分为画布 `size`、文字 `text`、图片 `images` 和几何 `layout` 四部分。
2. 修改 `text` 的值，保留键名。标题、交接量、图例、分支、验证对象及公式都要换成用户当前材料。可以用 JSON 中的 `\n` 指定换行。点名某张图仅修改文字时，保留已确认的框架和真实内容。不要要求用户手填 JSON。
3. 只在需要时修改 `layout`。坐标从左上角起，右和下为正方向，单位为画布单位。框和文字依次为 `[类型, 键, [左,上,宽,高], 填色, 线色, 线宽, 字号, 加粗, 字色, 虚线]`。形状类型可用 `box`、`round`、`text`、`diamond`、`circle`。`line` 行依次为类型、键、折点坐标数组、颜色、宽度、末端箭头开关、虚线开关、箭头长度。开关用 1 或 0。修改几何时同步调整折点，箭头采用独立坐标，不会随框自动吸附。图形按数组顺序叠放。移动或删减一个区块时一并调整相关图形、文字和路径。
4. 06 的 `images` 中将 `panel1` 等设成本机 PNG 或 JPEG 的路径，优先相对于工作 JSON 的路径。未指定时显示图位提示。实际落图时应同步改子题，删除没有依据的图位。原图等比完整置入，不要剪掉标尺、图例或单位。任意模板可用 `["image","图位键",[左,上,宽,高]]` 加入图片，并在 `text` 中给同名占位提示，`images` 中给同名路径。请确保嵌入的图像适宜随源图交付。

5. 用配图入口保存 PPTX 并完成插图。多段箭头可逐段编辑，移动形状后检查箭头端点。需要刷新时直接读取编辑后的 PPTX。
