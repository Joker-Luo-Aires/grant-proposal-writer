# Grant Proposal Writer · 基金本子撰写与绘图

**[打开在线模板库](https://joker-luo-aires.github.io/grant-proposal-writer/)**　·　[下载 Skill 压缩包](https://joker-luo-aires.github.io/grant-proposal-writer/downloads/grant-proposal-writer.zip)　·　[在 GitHub 直接阅读](LIBRARY.md)

用于撰写中文科研项目申请书。围绕同一课题，把研究内容、研究方案和创新点分别写清楚，并配套制作可编辑的 PowerPoint 插图。适配用户提供的申报提纲，不包含专家评审和评分。

[![网页中的章节、提示词与配套 PowerPoint 预览](site/preview.jpg)](https://joker-luo-aires.github.io/grant-proposal-writer/)

## 从哪一节开始

| 章节 | 文字写什么 | 配套示例 |
| --- | --- | --- |
| [研究内容](https://joker-luo-aires.github.io/grant-proposal-writer/#prompts/content) | 拆分研究问题，说明各项之间的联系与产出 | [研究内容逻辑图](skills/grant-proposal-writer/assets/engineering/01-logic.pptx) |
| [研究方案（技术路线）](https://joker-luo-aires.github.io/grant-proposal-writer/#prompts/plan) | 展开输入、处理、对照与检验依据 | [总体技术路线图](skills/grant-proposal-writer/assets/engineering/02-plan.pptx) |
| [创新点](https://joker-luo-aires.github.io/grant-proposal-writer/#prompts/innovation) | 比较已有局限与关键改变，给出新增判断及证据 | [创新点对比图](skills/grant-proposal-writer/assets/engineering/08-innovation.pptx) |

模板库含 [17 条提示词](skills/grant-proposal-writer/references/prompts.md)、[17 组分节写法](skills/grant-proposal-writer/references/sections.md) 和 [8 套可编辑配图](https://joker-luo-aires.github.io/grant-proposal-writer/#figs/all)。按 `/` 搜索，点击图可放大、下载 PPTX、PNG 或布局 JSON。网页在浏览器中完成查询和复制，不收集申请书材料。

## 在 Codex 中使用

1. 下载上方的 Skill 压缩包。解压后将整个 `grant-proposal-writer` 文件夹放进 `~/.codex/skills/`，确认 `~/.codex/skills/grant-proposal-writer/SKILL.md` 存在。若通过 Git 克隆，只需安装 [skills/grant-proposal-writer](skills/grant-proposal-writer) 子目录。
2. 在新会话中提供申请书提纲和研究材料，指定要写的章节。可参考下面两条指令。

```text
用 $grant-proposal-writer 撰写研究内容。先总述各项联系，再按题目分别写出待研究关系、阶段结果和后续用途。
```

```text
用 $grant-proposal-writer 为研究方案绘制技术路线图。保留可编辑 PPT，导出 PNG 后插入 Word 副本，沿用已有图号与题注。
```

[图文示范](https://joker-luo-aires.github.io/grant-proposal-writer/#examples/1) 使用虚构课题。使用时请替换研究对象、证据和已确认的条件，核对当次申报要求。不要将示例当作已有成果。

## 本地绘图

所有项目插图先制作为原生可编辑 PPTX，由 PowerPoint 逐页导出高清 PNG，再将同一批 PNG 嵌入 Word。禁止直接用 AI 生成插图。这里只做图文撰写辅助。绘图脚本依赖 Windows 桌面版 PowerPoint、PowerShell 和 Python 3.10 以上版本。仅浏览模板库不需要这些软件。

```powershell
python -m pip install python-pptx python-docx Pillow
python skills/grant-proposal-writer/scripts/grant_figure.py 创新点 --prompt 图文
python skills/grant-proposal-writer/scripts/grant_figure.py 三类示例 local/demo
```

编辑后重新导出、替换原稿中的图片及保留题注的方法见 [绘图与插图流程](skills/grant-proposal-writer/references/figures.md)。移动图形时请复核各段连线的端点。

## 维护网页

下载完整仓库后可直接打开 `index.html`。网页无需服务器或外部字体。模板正文维护在 `skills/grant-proposal-writer/references/`，配图源文件位于 `assets/engineering/`。在仓库根目录执行以下命令更新网页索引、GitHub 阅读版和安装包。

```shell
python -m pip install -r tools/requirements.txt
python tools/build.py --offline offline.html
python tools/verify.py
```

可选的 `offline.html` 内嵌样图与下载文件，适合单文件离线使用。修改条目数量或顺序时需同步调整 `site/app.js` 的章节映射。GitHub Pages 从 `main` 分支根目录提供网页。提交前核对模板内容、文件元数据和压缩包，勿加入真实申请材料或私人资料。

## 来源说明

方法参考 researchwrite、[Zenine / nsfc-writing](https://github.com/Zenine/nsfc-writing)（原作 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，改写了科学问题与章节组织方法）、[ChineseResearchLaTeX](https://github.com/huangwb8/ChineseResearchLaTeX) 及 [nsfc-figure](https://github.com/njzjz/nsfc-agent-skills)。界面图标使用 [Lucide](https://lucide.dev/)，许可见 [lucide-LICENSE.txt](site/lucide-LICENSE.txt)。
