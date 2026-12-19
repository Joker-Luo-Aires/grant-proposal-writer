# 可编辑配图模板与生成方式

先判断这一幅图要让读者看清哪一种关系。下列插图使用虚构课题示范不同的图形结构。每张图都有可调布局，模板编号与申请书图号互相独立。与文字对应的虚构课题见 [同题示范](paired-example.md)。新的本子中，按出现顺序重新编号。

按[申请书目录](module-map.md)选择章节内的绘图提示词。所有 PNG 均由对应 PPT 导出。操作见 [PPT 配图与插入 Word](figures.md)。

## 如何选图

| 代号与可查看的小样 | 适用位置 | 主要图形语法 | 布局源文件 |
|---|---|---|---|
| [01 研究内容逻辑图](../assets/engineering/01-logic.png) | 研究内容总述 | 窄列写目标，宽列分主项。交接物写在箭头旁。验证单列在底部。 | [01-logic](../assets/engineering/01-logic.json) |
| [02 总体技术路线图](../assets/engineering/02-plan.png) | 研究方案总述 | 两条来源在上部独立构造，带名称的量流入共同计算，最下方列检验。 | [02-plan](../assets/engineering/02-plan.json) |
| [03 研究路径对照图](../assets/engineering/03-compare.png) | 立项依据与综述 | 同一批记录在两条路径中如何组织、如何评价，分别能回答什么问题。 | [03-compare](../assets/engineering/03-compare.json) |
| [04 机理与测量原理图](../assets/engineering/04-principle.png) | 分项方法与变量定义 | 上层示意物理对象和采集位置，中层解释对应关系，下层写定义、变换和独立校验。 | [04-principle](../assets/engineering/04-principle.json) |
| [05 交叉对照与验证图](../assets/engineering/05-contrast.png) | 对照设计与独立验证 | 设计矩阵、计算关系、带条件的复测分支。格子的组合要有明确含义。 | [05-contrast](../assets/engineering/05-contrast.json) |
| [06 前期工作与结果证据图](../assets/engineering/06-evidence.png) | 研究基础 | 上部解释已有方法，下面两处图位用真实对照与分组统计支撑具体判断。 | [06-evidence](../assets/engineering/06-evidence.json) |
| [07 知识检索与反馈图](../assets/engineering/07-knowledge.png) | 分项方法中的知识检索与反馈 | 上区组织异构知识，中区做条件判别和证据回补，下区记录验证结果与适用范围。 | [07-knowledge](../assets/engineering/07-knowledge.json) |
| [08 创新点对比图](../assets/engineering/08-innovation.png) | 按需补充 | 上方对比校时依据，下方给出新增判断与检验设计。 | [08-innovation](../assets/engineering/08-innovation.json) |
| [09 年度研究进度图](../assets/engineering/09-schedule.png) | 按需补充 | 行对应研究任务，列对应阶段，时间条表示任务起止与交叉安排。 | [09-schedule](../assets/engineering/09-schedule.json) |
| [10 场景与科学问题图](../assets/engineering/10-phenomenon.png) | 立项依据与研究意义 | 从换热器接口定位观测量，放大信号相对时序，区分物理滞后和通道时差。 | [10-phenomenon](../assets/engineering/10-phenomenon.json) |
| [11 已有模型原理图](../assets/engineering/11-model.png) | 国内外研究现状 | 展开历史窗口、特征矩阵和序列编码网络，标出输出及方法迁移的必要前提。 | [11-model](../assets/engineering/11-model.json) |
| [12 事件窗口与样本构造图](../assets/engineering/12-window.png) | 分项方案与分组设计 | 放大一次切换事件，对应到工况分层矩阵，检查训练与测试批次是否隔离。 | [12-window](../assets/engineering/12-window.json) |
| [13 平台、通道与条件图](../assets/engineering/13-platform.png) | 工作条件 | 左侧留给实景和记录，右侧说明同步采集原理、量程、使用范围与落实情况。 | [13-platform](../assets/engineering/13-platform.json) |
| [14 机理与数据双支路建模图](../assets/engineering/14-fusion.png) | 分项方案与模型设计 | 由控制体热平衡和时序特征回归分别得到基准与残差，在预留事件上检验残差项的贡献。 | [14-fusion](../assets/engineering/14-fusion.json) |
| [15 工程分区技术路线图](../assets/engineering/15-route.png) | 工程研究方案与分项技术路线 | 用对象示意、计算和判据表现各区内的操作，跨区标明交接量，反馈指回可调整的步骤。 | [15-route](../assets/engineering/15-route.json) |
| [16 技术路线与文献插图](../assets/engineering/16-literature.png) | 研究方案与科研插图 | 首个对象模块即嵌入真实热源与参考场，另用两幅论文图说明布点方式。箭头注明关系，来源另存。 | [16-literature](../assets/engineering/16-literature.json) |

技术路线按[构图、颜色和箭头](engineering-route.md)重新规划。旧样图示范研究关系，底色、字体和连线不作为新路线图的默认样式。

## 统一绘图风格

**两张总图分工。** 内容图用研究标题和依赖关系，读者能从目标定位到内容。方案图换成输入、操作、模型、传递量和独立验证，不能给同一张图换标题。总图有三个分题时，正文分项题名、总图短名和局部图指向同一个对象。两个方向互相独立时不要强行串联。课题结构不适合三项加验证时，直接重排格子。

**分图要有学科内容。** 题名是操作，图内应至少能看出一种关键信息的形状。例如变量组合用矩阵，传感对象用测点和坐标，物理过程用边界与方向，数据关联用节点和关系，推理证据用来源与判据。装置、网格、云图、试验记录和软件界面优先取用户真实素材。仅初稿可留图位。定稿若找不到合适素材，画有依据的原理或改用文字，在清单说明缺口，不伪造观测曲线。为其它学科重绘原理图时必须一并替换几何、公式和图例。

**配色与线条。** 技术路线图默认白底、黑色宋体总题、蓝色分区题和细虚线框、深灰细模块框、浅蓝标签。按实际贡献局部用浅杏色突出核心方法。青色粗箭头推进，深蓝小箭头表变换、深蓝折线表普通传递、红色折线表关键反馈、灰色虚线表辅助输入。用户已有参考图时提取可迁移规则。

**排版。** 中文标题优先宋体，分区题名加粗，图内题名与图下题注分开。先按单栏实际宽度排，再决定内容密度。总图可占近整栏，窄图放不下先合并同义标签或拆分子图。边界无裁切，线不压字，标签不与箭头争位置。大段文字移回正文。研究方案的插图内可使用公式，注意上下标并就近说明符号，物理量和单位与正文一致。导图时按实际内容控制 PPT 留白。


## 可编辑 PowerPoint 模板

按用途列出，15、16 是分开提供的初稿与文献配图版。PowerPoint 中展开“选择窗格”查找同名分组，选中组后再次点击可编辑内部文字、路径或箭头。示例使用虚构的研究设计。证据版式应换入本项目真实素材。

- 问题与原理　[10-phenomenon](../assets/engineering/10-phenomenon.pptx)　[03-compare](../assets/engineering/03-compare.pptx)　[11-model](../assets/engineering/11-model.pptx)
- 研究内容　[01-logic](../assets/engineering/01-logic.pptx)
- 总体方案　[16-literature](../assets/engineering/16-literature.pptx) · [文献来源与使用边界](illustration-sourcing.md) · [15-route](../assets/engineering/15-route.pptx)　[02-plan](../assets/engineering/02-plan.pptx)
- 分项方法　[04-principle](../assets/engineering/04-principle.pptx)　[12-window](../assets/engineering/12-window.pptx)　[14-fusion](../assets/engineering/14-fusion.pptx)　[05-contrast](../assets/engineering/05-contrast.pptx)　[07-knowledge](../assets/engineering/07-knowledge.pptx)
- 前期成果与条件　[06-evidence](../assets/engineering/06-evidence.pptx)　[13-platform](../assets/engineering/13-platform.pptx)
- 按需补充　[08-innovation](../assets/engineering/08-innovation.pptx)　[09-schedule](../assets/engineering/09-schedule.pptx)

## 修改布局

1. 仅打开相关小样，核对布局能否表达当前对象。复制相应 JSON 到工作目录，保持原件不变。09 进度图使用 periods 与 tasks，按[进度图说明](figures.md)修改。其余文件分为画布 `size`、文字 `text`、图片 `images` 和几何 `layout` 四部分。
2. 修改 `text` 的值，保留键名。标题、交接量、图例、分支、验证对象及公式都要换成用户当前材料。可以用 JSON 中的 `\n` 指定换行。点名某张图仅修改文字时，保留已确认的框架和真实内容。不要要求用户手填 JSON。
3. 只在需要时修改 `layout`。坐标从左上角起，右和下为正方向，单位为画布单位。框和文字依次为 `[类型, 键, [左,上,宽,高], 填色, 线色, 线宽, 字号, 加粗, 字色, 虚线]`。形状类型可用 `box`、`round`、`text`、`diamond`、`circle`。`line` 行依次为类型、键、折点坐标数组、颜色、宽度、末端箭头开关、虚线开关、箭头长度。开关用 1 或 0。修改几何时同步调整折点，粗实线直箭头用原生形状，默认留 60% 箭身与 40% 箭头，线宽参数至少 10 时生效。JSON 可用 `names` 将对象键映射为选择窗格中的名称，`font` 指定正文字体文件名，`latin` 设英文字体名。`stages` 可将阶段名映射到所属模块组名数组，用于二级分组。箭头采用独立坐标，不会随框自动吸附。图形按数组顺序叠放。模块间连线用独立文字标注关系，按[连线与图位核验](figures.md#连线与图位核验)把箭头键和文字键配对。group 行由类型、组名、空坐标组成，后续对象直至下一组为同组。path 行依次为类型、键、点数组、填色、线色、宽度、闭合开关，适用于可编辑的设备轮廓、波形与模型层。移动或删减一个区块时一并调整相关图形、文字和路径。
4. 在 `images` 中将 06 的 timeseries、errors 或 13 的 rig、detail设成本机 PNG 或 JPEG 的路径，优先相对于工作 JSON 的路径。未指定时显示图位提示。实际落图时应同步改子题，删除没有依据的图位。原图等比完整置入，不要剪掉标尺、图例或单位。任意模板可用 `["image","图位键",[左,上,宽,高]]` 加入图片，并在 `text` 中给同名占位提示，`images` 中给同名路径。随源图交付的每张图片应有相应授权，按[取材与来源](illustration-sourcing.md)记录。
5. 用配图入口保存 PPTX 并完成插图。多段箭头可逐段编辑，移动形状后检查箭头端点。需要刷新时直接读取编辑后的 PPTX。
