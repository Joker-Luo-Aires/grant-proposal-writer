# Grant Proposal Writer · 基金本子撰写与绘图

**[打开在线模板库](https://joker-luo-aires.github.io/grant-proposal-writer/)**　·　[下载 Skill 压缩包](https://joker-luo-aires.github.io/grant-proposal-writer/downloads/grant-proposal-writer.zip)　·　[在 GitHub 直接阅读](LIBRARY.md)

按申请书目录选择章节。点击章节名称可查看对应的写作提示词、参考材料、可选写法和配图。需要直接使用时，点击目录行右侧的复制图标即可。实际标题、编号、顺序与篇幅遵循当次申报提纲。仅做科研项目申请书的撰写、改写和配图，不提供专家评审或打分。

[![Grant Proposal Writer 的申请书章节目录](site/preview.jpg)](https://joker-luo-aires.github.io/grant-proposal-writer/)

## 申请书目录

| 分组 | 选用章节 |
| --- | --- |
| 项目概况 | [项目名称](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/title) · [摘要与关键词](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/abstract) |
| 立项依据 | [立项依据](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/background) · [研究背景与意义](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/significance) · [国内外研究现状](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/review) · [科学假说与研究思路](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/hypothesis) · [参考文献](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/references) |
| 研究内容与方案 | [关键科学问题](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/questions) · [研究目标](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/goals) · [研究内容](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/content) · [研究方案（技术路线）](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/plan) · [特色与创新点](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/innovation) · [年度研究计划](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/schedule) · [预期成果](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/outcomes) |
| 研究基础与条件 | [研究基础](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/basis) · [可行性分析与风险应对](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/feasibility) · [工作条件](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/conditions) · [在研与结题项目](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/projects) |
| 补充说明 | [经费预算说明](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/budget) · [其他需要说明的情况](https://joker-luo-aires.github.io/grant-proposal-writer/#chapter/notes) |

[20 个章节入口](skills/grant-proposal-writer/SKILL.md)共含 20 条写作提示词、45 种可选写法和 19 条绘图提示词。新增[工程分区技术路线](skills/grant-proposal-writer/references/engineering-route.md)和[单页可编辑模板](skills/grant-proposal-writer/assets/engineering/15-route.pptx)。另有 [12 页可编辑 PPT 图集](downloads/proposal-figures.pptx)、[2 张按需补充图](https://joker-luo-aires.github.io/grant-proposal-writer/#figs/optional)、[各页预览](https://joker-luo-aires.github.io/grant-proposal-writer/#figs/all) 和 [跨章节通用提示词](https://joker-luo-aires.github.io/grant-proposal-writer/#guide/5)。按 `/` 可搜索章节和常用名称。搜索与复制在浏览器内完成，无需上传材料。

撰写研究内容、研究方案和综述前先[广泛检索经典与新近论文](skills/grant-proposal-writer/references/literature.md)。根据证据和篇幅[选择段落顺序与层次](skills/grant-proposal-writer/references/composition.md)。章节页可复制默认提示词，也可附加所选写法的建议。示范正文不会混入提示词。按[五种配图用途](skills/grant-proposal-writer/references/figure-roles.md)选择版式，原创示例使用虚构课题，结果及设备照片图位需换成真实证据。

合并栏目可组合使用对应章节。例如，“研究基础与可行性分析”先选研究基础整理前期证据，再用可行性分析与风险应对说明关键步骤和备选方案，沿用原表单标题。

## 在 Codex 中使用

1. 下载上方的 Skill 压缩包。解压后将整个 `grant-proposal-writer` 文件夹放进 `~/.codex/skills/`，确认 `~/.codex/skills/grant-proposal-writer/SKILL.md` 存在。若通过 Git 克隆，只需安装 [skills/grant-proposal-writer](skills/grant-proposal-writer) 子目录。
2. 在新会话中提供申请书提纲和研究材料，指定要写的章节。可参考下面两条指令。

```text
用 $grant-proposal-writer 只修改研究内容，保留其余章节原文。先广泛检索相关经典和最新论文，辨清已有结论与待验证问题。根据各项关系和篇幅组织段落，保留原有标题。
```

```text
用 $grant-proposal-writer 为研究方案绘制技术路线图。先做可编辑 PPT 初稿，按模块检索并嵌入许可明确、与本项目匹配的真实科研插图，附来源清单，导出 PNG 后插入 Word 副本，沿用已有图号与题注。
```

[图文示范](https://joker-luo-aires.github.io/grant-proposal-writer/#examples/1) 使用虚构课题。使用时请替换研究对象、证据和已确认的条件，核对当次申报要求。不要将示例当作已有成果。

## 按章节查提示词

在仓库根目录运行以下命令。只查模板使用 Python 标准库，不会启动 PowerPoint 或生成文件。

```shell
python skills/grant-proposal-writer/scripts/grant_figure.py --list
python skills/grant-proposal-writer/scripts/grant_figure.py 摘要 --prompt 文字
python skills/grant-proposal-writer/scripts/grant_figure.py 技术路线 --prompt 图文
python skills/grant-proposal-writer/scripts/grant_figure.py 技术路线 --figure 14-fusion --prompt 绘图
python skills/grant-proposal-writer/scripts/grant_figure.py 创新点 --template
python skills/grant-proposal-writer/scripts/grant_figure.py 研究内容 --approach "一个问题压成一段"
```

## 本地绘图

技术路线图先[从研究问题拆分模块与依赖](skills/grant-proposal-writer/references/engineering-route.md)，确定重点和构图。需要科研插图时，即使方案已定，也按模块[检索论文图、筛选候选和记录许可](skills/grant-proposal-writer/references/illustration-sourcing.md)。同一案例先保存[原生初稿 15](skills/grant-proposal-writer/assets/engineering/15-route.pptx)，再把核验过的真实插图放到对应模块，见[文献配图版 16](skills/grant-proposal-writer/assets/engineering/16-literature.pptx) 和[实际导出预览](skills/grant-proposal-writer/assets/engineering/16-literature.png)。新项目按自身材料重新选图。

图样 16 含 [Yuan 等，Sensors 2025, 25, 4984](https://doi.org/10.3390/s25164984) 的图 1、图 3(a)、图 3(d) 及图 4 的参考场子图。© 2025 原作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 复用。等比嵌入，图外加中文说明。四幅图仅作原文参照，距离加权和布置调整为虚构案例。

所有项目插图先制作为原生可编辑 PPTX，由 PowerPoint 逐页导出高清 PNG，再将同一批 PNG 嵌入 Word 副本。[成图复查](skills/grant-proposal-writer/references/figure-review.md)覆盖缩略、灰度、实际栏宽及来源一致性。禁止直接用 AI 生成插图。这里只做图文撰写辅助。绘图脚本依赖 Windows 桌面版 PowerPoint、PowerShell 和 Python 3.10 以上版本。仅浏览模板库不需要这些软件。

```powershell
python -m pip install python-pptx python-docx Pillow
python skills/grant-proposal-writer/scripts/grant_figure.py 年度研究计划 local/schedule
python skills/grant-proposal-writer/scripts/grant_figure.py 技术路线 --figure 16-literature local/draft --draft-only
python skills/grant-proposal-writer/scripts/grant_figure.py 技术路线 --figure 16-literature local/route --proofs local/proofs
python skills/grant-proposal-writer/scripts/figure_audit.py local/route.json
python skills/grant-proposal-writer/scripts/grant_figure.py 三类示例 local/demo
```

图样 16 随包提供逐图来源。自定义外部图片可用 `--sources` 按页码和图片对象名提供来源。文件校验通过后仍需查看实际导出与 Word 页面。编辑后重新导出、替换原稿中的图片及保留题注的方法见 [绘图与插图流程](skills/grant-proposal-writer/references/figures.md)。移动图形时请复核各段连线的端点。

## 维护网页

下载完整仓库后可直接打开 `index.html`。网页无需服务器或外部字体。[Skill 入口表](skills/grant-proposal-writer/SKILL.md)决定分组和显示顺序，章节内容维护在 [references/chapters](skills/grant-proposal-writer/references/chapters)，每节的绘图提示词直接指向 [配图文件](skills/grant-proposal-writer/assets/engineering)。命令行和网站共用同一份章节内容。在仓库根目录执行以下命令更新网页索引、GitHub 阅读版和安装包。

```shell
python -m pip install -r tools/requirements.txt
python tools/build.py --offline offline.html
python tools/verify.py
# 已安装上面的绘图依赖时，还可运行离线回归测试
python tools/test_figures.py
```

可选的 `offline.html` 内嵌样图与下载文件，适合单文件离线使用。保留章节文件名中的英文标识，确保已分享的链接继续有效。GitHub Pages 从 `main` 分支根目录提供网页。提交前核对模板内容、文件元数据和压缩包，勿加入真实申请材料或私人资料。

## 来源说明

方法参考 researchwrite、[Zenine / nsfc-writing](https://github.com/Zenine/nsfc-writing)（原作 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，改写了科学问题与章节组织方法）、[ChineseResearchLaTeX](https://github.com/huangwb8/ChineseResearchLaTeX/blob/main/skills/README.md) 的分节协作、[nsfc-write](https://github.com/njzjz/nsfc-agent-skills/blob/master/nsfc-write/SKILL.md) 的提纲组织及 [nsfc-figure](https://github.com/njzjz/nsfc-agent-skills)。界面图标使用 [Lucide](https://lucide.dev/)，许可见 [lucide-LICENSE.txt](site/lucide-LICENSE.txt)。
