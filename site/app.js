'use strict';
(() => {
  const $ = (q, root=document) => root.querySelector(q);
  const $$ = (q, root=document) => [...root.querySelectorAll(q)];
  const esc = t => String(t).replace(/[&<>"']/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[c]));
  const icon = (name,s=18) => '<svg class="ic" width="'+s+'" height="'+s+'" viewBox="0 0 24 24" stroke-width="1.8" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" fill="none" aria-hidden="true">'+window.ICONS[name]+'</svg>';
  const siteName = document.querySelector('meta[name="application-name"]').content;
  const {chapters, common, figs, examples, style, how} = window.LIBRARY;

  const zip = 'downloads/grant-proposal-writer.zip';
  const asset = key => window.OFFLINE?.[key] || key+'?writing';
  const source = (fig,ext) => 'skills/grant-proposal-writer/assets/engineering/'+fig.id+'.'+ext;
  const pages = {figs:'配图总览', examples:'图文示范', style:'风格指南', guide:'使用说明'};
  const main = $('#main'), preview = $('#preview'), search=$('#search'), q=$('#q');
  const numberFor = d => figs.findIndex(f => f.id === d.fig)+1;
  const figTitles = figs.map(f=>f.title);
  const sampleFigs = [3,1,2,4,5,8,6];
  const byId = new Map(chapters.map(c=>[c.id,c]));
  const sections = [...new Set(chapters.map(c=>c.group))].map((title,i)=>({
    title, icon:['FileText','BookOpen','Workflow','Layers','ClipboardList'][i],
    chapters:chapters.filter(c=>c.group===title)
  }));
  const chapterUrl = c => 'chapter/'+c.id;
  const brief = c => c.id==='background'?'立项依据（整章）':c.title;
  const chaptersForFig = n => chapters.filter(c=>c.drawings.some(d=>numberFor(d)===n));
  const forms = [
    {title:'安装与调用',html:'<p>下载 Skill 压缩包，解压后把整个 <code>grant-proposal-writer</code> 目录放入 <code>~/.codex/skills/</code>。确认路径为 <code>~/.codex/skills/grant-proposal-writer/SKILL.md</code>，再打开新的 Codex 会话。</p><p>在对话中附上自己的材料和申报提纲。从章节目录复制所需提示词，或参考下列指令。页面本身只提供查阅与下载，不会收集申请材料。</p><p>目录分组只用于选取模板。具体章节、顺序和篇幅以当次申报提纲为准。国自然项目请核对当年有关本人撰写、信息核实与 AI 辅助使用的要求，参见<a href="https://www.nsfc.gov.cn/p1/2961/2962/3642/sqs.html">基金委申请书说明</a>。</p>'},
    {title:'绘图与 Word 插图',html:how[0].html},
    {title:'脚本调用与更新',html:how[1].html},
    {title:'项目与参考来源',html:'<p>Grant Proposal Writer 用于中文科研申请书撰写与配图。网页与安装包读取同一套提示词和模板。图中数据关系与段落均为写法示范，未附申请书原件。具体要求以目标年度的申请指南和表单为准。</p><p>部分科学问题和章节组织方法改写自 <a href="https://github.com/Zenine/nsfc-writing">Zenine / nsfc-writing</a>，原作遵循 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。本目录借鉴 <a href="https://github.com/huangwb8/ChineseResearchLaTeX/blob/main/skills/README.md">ChineseResearchLaTeX</a> 的章节分工和 <a href="https://github.com/njzjz/nsfc-agent-skills/blob/master/nsfc-write/SKILL.md">nsfc-write</a> 的提纲组织。材料取用和配图还参考了 researchwrite 和 <a href="https://github.com/njzjz/nsfc-agent-skills">nsfc-figure</a>。图标来自 <a href="https://lucide.dev/">Lucide</a>。</p>'},
  ];
  forms.push({title:'跨章节通用提示词', html:'<p>章节目录中的写作和绘图提示词可以独立使用。需要统一多个章节的表达，或处理目录外的栏目时，可使用下列提示词。</p>',raw:common.map(p=>p.raw).join(' ')});
  const groups = {examples,style,guide:forms};
  const usage = [
    '用 $grant-proposal-writer 根据附件撰写研究内容。先广泛检索经典和最新论文，明确哪些问题还需验证，再根据任务间的联系和篇幅选择写法。',
    '用 $grant-proposal-writer 为这段研究方案绘制技术路线图。先完成原生可编辑 PPT 初稿，再按模块检索论文并实际嵌入匹配且有权复用的科研插图，重开后用 PowerPoint 导出高清 PNG，插入 Word 副本，沿用原题注并核对图片来源。'
  ];
  const pad = n => String(n).padStart(2,'0');
  const styleLink = title => 'style/'+(style.findIndex(s=>s.title===title)+1);
  const evidence = styleLink('哪些任务要先查论文');
  const structure = styleLink('同一组材料怎样换一种写法');
  const roles = styleLink('先看图前一句要解释什么');
  const reading = (s,t) => '<div class="reading '+s+'">'+t+'</div>';
  const tag = (ic,shade='') => '<span class="tile '+shade+'">'+icon(ic,19)+'</span>';
  const sideLink = (href,title,act,n='') => '<a '+(act?'class="active" aria-current="page"':'')+' href="#'+href+'"><span>'+esc(title)+'</span>'+(n?'<small>'+n+'</small>':'')+'</a>';
  const download = (n,ext,label,cl='') => {
    const fig=figs[n-1];
    return '<a class="btn '+cl+'" download="'+pad(n)+'-'+figTitles[n-1]+'.'+ext+'" data-file="'+source(fig,ext)+'">'+icon('Download',16)+label+'</a>';
  };
  const navLink = (url,title,ic='BookOpen') => '<a class="textlink" href="#'+url+'">'+icon(ic,16)+title+'</a>';
  const copyBtn = (text,title='复制提示词') => {
    const no=copies.push(text)-1;
    return '<button class="btn copy" data-copy="'+no+'">'+icon('Copy',15)+'<span>'+title+'</span></button>';
  };
  let copies = [];
  const assignFiles = root => {
    $$('[data-file]',root).forEach(a=>a.href=asset(a.dataset.file));
    $$('[data-img]',root).forEach(img=>img.src=asset(img.dataset.img));
  };
  function thumb(n,cls=''){
    return '<button class="thumb '+cls+'" data-view="'+n+'" aria-label="放大查看'+figTitles[n-1]+'"><img loading="lazy" data-img="'+source(figs[n-1],'png')+'" alt="'+figTitles[n-1]+'"><span>'+icon('Maximize2',16)+'</span></button>';
  }
  // The overview and chapter view copy the same standalone prompt.
  function directoryItem(c){
    const title=brief(c), d=c.drawings.length, no=copies.push(c.writing)-1;
    const label='复制「'+c.title+'」写作提示词';
    return '<div class="entry"><a href="#'+chapterUrl(c)+'"><span>'+esc(title)+'</span>'+
      (d?'<span class="has-fig" title="含可编辑 PPT 配图" aria-label="含配图">'+icon('Presentation',15)+'</span>':'')+
      icon('ChevronRight',15)+'</a><button class="quick-copy" data-copy="'+no+'" aria-label="'+esc(label)+'" title="'+esc(label)+'">'+icon('Copy',16)+'</button></div>';
  }
  function overview(){
    const cards=sections.map((s,i)=>'<section id="group-'+i+'" class="paper toc-group group-'+i+'">'+
      '<h2>'+tag(s.icon)+esc(s.title)+'</h2><div class="entries">'+s.chapters.map(directoryItem).join('')+'</div></section>');
    const nav=sections.map((s,i)=>'<a href="#chapters/group-'+i+'">'+esc(s.title)+'</a>').join('');
    main.innerHTML='<nav class="jump-groups" aria-label="跳到目录分组">'+nav+'</nav>'+
      '<div class="toc"><div>'+cards[0]+cards[1]+'</div><div>'+cards[2]+'</div><div>'+cards[3]+cards[4]+'</div></div>'+
      '<div class="toc-notes"><span>按当次提纲合并或拆分各节。</span>'+navLink(evidence,'动笔前查文献')+navLink(structure,'同题改写')+navLink('guide/5','跨章节通用提示词','MessageSquareText')+'</div>';
    return '';
  }
  function chapterMenu(chapter){
    const menu=sections.map(s=>'<h3>'+esc(s.title)+'</h3>'+s.chapters.map(c=>sideLink(chapterUrl(c),brief(c),c===chapter)).join('')).join('');
    return '<aside class="paper index outline"><h2><a href="#chapters">'+icon('List',18)+'章节目录</a></h2><nav aria-label="按章节浏览">'+menu+'</nav></aside>';
  }
  function sectionHeading(heading,after='') {
    return '<div class="section-header"><h2>'+esc(heading)+'</h2>'+after+'</div>';
  }
  function promptCard(title,text,id,graph=false,extra=''){
    return '<section class="paper prompt" id="'+id+'"><div class="paper-title"><h3>'+
      tag(graph?'Network':'PenLine',graph?'orange':'')+esc(title)+'</h3>'+copyBtn(text)+'</div>'+reading('',esc(text))+extra+'</section>';
  }
  function drawingCard(d){
    const n=numberFor(d);
    return '<section class="paper drawing" id="fig-'+n+'"><div class="paper-title"><h3>'+tag('Network','orange')+
      esc(d.title)+'</h3>'+copyBtn(d.text,'复制绘图提示词')+'</div>'+
      '<div class="figure-body">'+thumb(n)+reading('',esc(d.text))+'</div>'+
      '<div class="filebtns">'+download(n,'pptx','下载可编辑 PPT','tint')+download(n,'png','PNG')+download(n,'json','JSON')+'</div>'+
      (d.fig==='16-literature'?'<p class="hint">布局 JSON 需与安装包中同目录的 yuan-2025 素材一同使用。PPT 已内嵌四幅论文子图。</p>'+
      navLink(styleLink('实例：热源位置、温度分布和测点布置'),'查看论文出处、图号和许可'):'')+'</section>';
  }
  function exampleHTML(n){
    const body=examples[n-1].html.replace(/<!--FIG:(\d)-->/g,(_,id)=>thumb(sampleFigs[+id-1],'inline-fig'));
    return body+(n===10?'<p><strong>图7　前期工作与验证依据的图位示例</strong></p>':'');
  }
  function exampleBlock(c){
    if(!c.sample&&!c.examples.length)return '';
    const examplesHTML=c.examples.map(n=>{
      const a=examples[n-1];
      return '<details><summary>'+esc(a.title)+'</summary>'+reading('body-text',exampleHTML(n))+
        '<div class="links">'+copyBtn(a.raw,'复制示例')+navLink('examples/'+n,'单独阅读','BookOpen')+'</div></details>';
    }).join('');
    return '<section class="paper example-block" id="examples"><h3>同题示范</h3>'+
      '<p class="hint">以换热器出口温度预测为例，仅示范写法。课题为虚构设计。</p>'+
      (c.sample?reading('body-text',esc(c.sample)):'')+examplesHTML+'</section>';
  }
  function chapterView(c){
    const idx=chapters.indexOf(c), prev=chapters[idx-1], next=chapters[idx+1];
    const jump=(id,label,ic)=>navLink(chapterUrl(c)+'/'+id,label,ic);
    const shortcuts=[jump('writing','写作提示词','PenLine')];
    shortcuts.push(jump('templates','可选写法','FileText'));
    if(c.drawings.length)shortcuts.push(jump('drawings','绘图与 PPT','Presentation'));
    if(c.writing.includes('广泛检索'))shortcuts.push(navLink(evidence,'文献检索要求','Search'));
    if(c.examples.length||c.sample)shortcuts.push(jump('examples','同题示范','BookOpen'));
    const head='<header class="chapter-head"><h1>'+esc(brief(c))+'</h1><p>'+esc(c.purpose)+'</p>'+
      '<nav aria-label="本节内容" class="shortcuts">'+shortcuts.join('')+'</nav></header>';
    const writing=promptCard('写作提示词',c.writing,'writing',false,
      '<div class="materials"><strong>参考材料</strong><span>'+esc(c.inputs)+'</span></div>');
    const templates='<section class="paper templates" id="templates"><h3>可选写法</h3>'+
      '<p class="hint">默认根据材料决定顺序和详略。选择下方写法时，会一起复制本节提示词和写法建议。示例仅供阅读。</p>'+
      c.templates.map((a,k)=>'<div class="template" id="template-'+(k+1)+'"><div class="paper-title"><h4>'+esc(a.title)+'</h4>'+
        copyBtn(c.writing+'\n\n本次写法建议　'+a.direction,'复制此写法的提示词')+'</div>'+reading('body-text',a.html)+'</div>').join('')+
      '<div class="links">'+navLink(structure,'对照同一组材料的不同写法')+'</div></section>';
    const figures=c.drawings.length?'<div id="drawings">'+sectionHeading('绘图提示词与 PPT 模板',navLink('guide/2','插图流程','BookOpen'))+
      c.drawings.map(drawingCard).join('')+'</div>':'';
    const pager='<nav class="pager" aria-label="相邻章节">'+(prev?navLink(chapterUrl(prev),brief(prev),'ArrowLeft'):'<span></span>')+
      (next?'<a href="#'+chapterUrl(next)+'">'+esc(brief(next))+icon('ArrowRight',16)+'</a>':navLink('chapters','返回目录','List'))+'</nav>';
    main.innerHTML='<div class="layout wide chapter">'+chapterMenu(c)+'<div class="content">'+
      head+writing+templates+figures+exampleBlock(c)+pager+'</div></div>';
    return c.title;
  }
  function figureCard(n) {
    const f=figs[n-1], related=chaptersForFig(n);
    return '<section class="paper figure-card">'+thumb(n)+'<div class="fig-category">'+esc(f.category)+(f.page?' · 图集第 '+f.page+' 页':'')+'</div><div class="caption"><h3>'+esc(figTitles[n-1])+'</h3></div>'+
      '<p>'+esc(f.note)+'</p><div class="figure-links">'+related.map(c=>navLink(chapterUrl(c)+'/fig-'+n,brief(c),'PenLine')).join('')+
      '</div><div class="filebtns">'+download(n,'pptx','下载 PPT','tint')+download(n,'png','PNG')+'</div></section>';
  }
  function gallery(part){
    const categories={context:'问题与原理',content:'研究内容',overall:'总体方案',methods:'分项方法',evidence:'前期成果与条件',optional:'按需补充'};
    const selected=byId.get(part);
    const tab=(id,label,active)=>'<a href="#figs/'+id+'" '+(active?'aria-current="page"':'')+'>'+esc(label)+'</a>';
    const chosen=Object.hasOwn(categories,part)?part:null;
    const filter=tab('all','常用配图',!chosen&&!selected)+Object.entries(categories).map(([id,label])=>tab(id,label,chosen===id)).join('');
    const ids=chosen ? figs.map((f,k)=>f.category===categories[chosen]?k+1:0).filter(Boolean) :
      selected?.drawings.length ? selected.drawings.map(numberFor) : [16,15,14,4,12,2,1,10,3,11,5,7,6,13];
    const blurb=part==='optional'?'创新对照和进度图仅在需要时选用。若正文或已有图已说明关系，可以省去。':
      '先确定这幅图要解释的问题。点击预览可放大细看，章节链接可查看绘图提示词。';
    main.innerHTML='<section class="gallery-intro"><div><h1>'+(chosen?categories[chosen]:selected?esc(selected.title):'申请书配图')+'</h1><p>'+blurb+'</p>'+
      navLink(roles,'如何选图')+' · '+navLink(styleLink('落笔前先还原研究关系'),'技术路线构图')+' · '+navLink(styleLink('按模块检索图，而非只查项目题名'),'科研插图检索')+'</div><a class="btn solid" id="deck" data-file="downloads/proposal-figures.pptx" download="申请书配图模板.pptx">'+
      icon('Download',17)+'下载常用图集 · 12 页 PPT</a></section>'+
      '<div class="gallery-top"><nav class="filters" aria-label="按用途筛选配图">'+filter+'</nav></div>'+
      '<div class="gallery">'+ids.map(figureCard).join('')+'</div>';
    return '配图总览';
  }
  function article(page,part) {
    const articles=groups[page], i=articles[+part-1]?+part:1, entry=articles[i-1];
    let nav='<aside class="paper index"><h2>'+icon('List',18)+'目录</h2><nav aria-label="目录">';
    articles.forEach((a,k)=>{
      if(page==='style'&&(k===7||['先辨清段落承担的任务','哪些任务要先查论文','先看图前一句要解释什么','落笔前先还原研究关系','按模块检索图，而非只查项目题名','按证据检查，再看实际导出效果'].includes(a.title)))nav+='<div class="divider"></div>';
      nav+=sideLink(page+'/'+(k+1),a.title,i===k+1);
    });
    let html=entry.html, start='', end='';
    if(page==='examples'){
      start='<p class="hint">示范课题为变流量工况下的出口温度预测偏差辨识。以下为虚构研究设计，未提供实测结果。</p>';
      html=exampleHTML(i);
      const matching=chapters.filter(c=>c.examples.includes(i));
      end='<div class="links">'+matching.map(c=>navLink(chapterUrl(c),brief(c),'PenLine')).join('')+'</div>';
    }
    if(page==='guide'&&i===5){
      end=common.map((a,k)=>promptCard(a.title,a.raw,'general-'+(k+1),k===1)).join('');
    }
    if(page==='guide'&&i===1){
      end='<div class="calls">'+usage.map((u,k)=>'<div><h3>'+(k?'绘制技术路线':'撰写研究内容')+copyBtn(u,'复制指令')+'</h3><p>'+u+'</p></div>').join('')+'</div>'+
        '<p>脚本自动导出需要 Windows 桌面版 PowerPoint、PowerShell 和 Python 3.10 以上版本。浏览网页、复制提示词或下载模板无需安装这些工具。</p>'+
        '<div class="links">'+navLink('guide/3','查看调用命令')+'</div>';
    }
    let next='<div class="pager">'+(i>1?'<a href="#'+page+'/'+(i-1)+'">'+icon('BookOpen',16)+'上一节</a>':'<span></span>')+
        (i<articles.length?'<a href="#'+page+'/'+(i+1)+'">下一节 · '+esc(articles[i].title)+icon('BookOpen',16)+'</a>':'')+'</div>';
    main.innerHTML='<div class="layout wide article">'+nav+'</nav></aside><div class="content"><article class="paper">'+sectionHeading(entry.title,page==='examples'?copyBtn(entry.raw,'复制文字'):'')+start+reading(page==='examples'?'body-text':'',html)+end+next+'</article></div></div>';
    return entry.title;
  }
  // Redirect old resource links to the matching subsection, including split chapters.
  function legacy(page,part,anchor){
    if(page==='prompts'){
      const aliases={methods:'plan'};
      const p=Number(anchor?.match(/^p-(\d+)$/)?.[1]);
      if(part==='general')return 'guide/5/'+(p===8?'general-2':'general-1');
      const f={2:1,4:2,6:8,14:3,15:4,16:5,17:6}[p];
      return 'chapter/'+(aliases[part]||part||'content')+(f?'/fig-'+f:part==='methods'?'/fig-4':'');
    }
    if(page==='texts'){
      const t=Number(anchor?.match(/^t-(\d+)$/)?.[1]);
      const mapped=['','title','abstract','significance','significance','review','questions','questions',
        'goals','content','content','content','plan','plan','plan','innovation','basis','schedule'][t];
      const sub={4:2,7:2,10:2,11:3,13:2,14:3}[t];
      return 'chapter/'+(mapped||part||'content')+'/'+(sub?'template-'+sub:'templates');
    }
    return '';
  }
  function route(first=false){
    let [page,part,anchor]=location.hash.slice(1).split('/');
    const old=legacy(page,part,anchor);
    if(old){
      history.replaceState(null,'','#'+old);
      [page,part,anchor]=old.split('/');
    }
    const current=page==='chapter'&&byId.get(part);
    if(!current&&page!=='figs'&&!Object.hasOwn(groups,page))page='chapters';
    const home=page==='chapters';
    $('.hero').hidden=!home;
    const nav=current||home?'library':page;
    $$('[data-nav]').forEach(a=>{
      if(a.dataset.nav===nav)a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    });
    copies=[];
    const title=home?overview():current?chapterView(current):page==='figs'?gallery(part):article(page,part);
    const header=(ic,name)=>'<div class="heading">'+icon(ic,20)+esc(name)+'</div>';
    $('#tabs').innerHTML=home?header('BookOpenText','申请书目录')+
        '<small>'+chapters.length+' 节</small><div class="legend">'+icon('Copy',15)+'复制写作提示词'+icon('Presentation',15)+'含配图</div>':
      current?'<div class="crumb">'+navLink('chapters','全部章节','List')+icon('ChevronRight',16)+esc(current.group)+'</div>':
      header(({examples:'BookOpen',style:'Compass',guide:'BookOpenText',figs:'Presentation'})[page],pages[page]);
    assignFiles(main);
    document.title = title ? siteName+' · '+title : siteName;
    const sel=$('aside nav [aria-current]',main);
    if(sel && sel.parentElement.scrollWidth>sel.parentElement.clientWidth)sel.parentElement.scrollLeft=sel.offsetLeft-20;
    if(sel && sel.parentElement.scrollHeight>sel.parentElement.clientHeight)sel.parentElement.scrollTop=Math.max(0,sel.offsetTop-150);
    const targetId=home?part:anchor, dest=targetId&&document.getElementById(targetId);
    if(dest&&main.contains(dest)){
      dest.classList.add('jump');
      dest.scrollIntoView({block:'start'});
    } else if(!first)scrollTo(0,0);
  }
  const index=[];
  for(const c of chapters){
    const path=chapterUrl(c), alias=[...c.aliases,c.group].join(' ');
    index.push(['章节',brief(c),c.purpose,path,alias]);
    index.push(['提示词',c.title+' · 写作',c.writing,path+'/writing',alias]);
    c.templates.forEach((a,k)=>index.push(['写法',a.title,a.raw,path+'/template-'+(k+1),c.title+' '+alias]));
    for(const d of c.drawings)index.push(['绘图提示词',c.title+' · '+d.title,d.text,path+'/fig-'+numberFor(d),alias+' 配图']);
    if(c.sample)index.push(['示范',c.title,c.sample,path+'/examples',alias]);
  }
  figs.forEach((f,i)=>index.push(['PPT 配图',figTitles[i],f.usage+f.note,i+1,'PPTX 绘图模板 '+chaptersForFig(i+1).map(c=>c.title).join(' ')]));
  for(const [p,items] of Object.entries(groups)){
    items.forEach((a,k)=>index.push([pages[p],a.title,a.raw||a.html.replace(/<[^>]*>/g,''),p+'/'+(k+1),'']));
  }
  function runSearch(){
    const terms=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const rank=row=>terms.reduce((score,t)=>score+(row[1].toLowerCase()===t?8:row[1].toLowerCase().includes(t)?4:row[4].includes(t)?2:0),row[0]==='章节'?4:0);
    const results=index.filter(row=>terms.every(t=>[row[0],row[1],row[2],row[4]].join(' ').toLowerCase().includes(t)))
      .sort((a,b)=>rank(b)-rank(a));
    $('#summary').textContent=terms.length?'找到 '+results.length+' 项':'搜索全部提示词、可选写法、配图与指南';
    $('#found').innerHTML=results.map(([type,title,body,url])=>{
      const i=terms.length?Math.max(0,body.toLowerCase().indexOf(terms[0])-18):0;
      return '<button class="hit" data-open="'+url+'"><b>'+type+'</b><span><strong>'+esc(title)+'</strong><small>'+(i?'…':'')+esc(body.slice(i,i+78))+'</small></span>'+icon('ChevronRight',16)+'</button>';
    }).join('')||'<p class="empty">没有找到匹配的内容。试试“摘要”“技术路线”或“创新点”。</p>';
    $('#found').scrollTop=0;
  }
  function find(){
    if(preview.open||search.open)return;
    q.value='';runSearch();search.showModal();q.focus();
  }
  let zoom=1;
  const image=$('.viewport img');
  function resize(step){
    const view=image.parentElement;
    const x=(view.scrollLeft+view.clientWidth/2)/view.scrollWidth;
    const y=(view.scrollTop+view.clientHeight/2)/view.scrollHeight;
    zoom=step?Math.min(4,Math.max(1,zoom+step*.5)):1;
    $('#fit').textContent=zoom===1?'适应':Math.round(zoom*100)+'%';
    $$('[data-step]',preview).forEach(b=>b.disabled=Number(b.dataset.step)>0?zoom===4:zoom===1);
    const ratio=image.naturalWidth/image.naturalHeight||1;
    image.style.width=Math.min(view.clientWidth-32,(view.clientHeight-32)*ratio)*zoom+'px';
    image.style.cursor=zoom===1?'zoom-in':'zoom-out';
    view.scrollLeft=view.scrollWidth*x-view.clientWidth/2;
    view.scrollTop=view.scrollHeight*y-view.clientHeight/2;
  }
  function view(n){
    const fig=figs[n-1];
    $('#previewTitle').textContent=figTitles[n-1];
    $('.viewer-foot').innerHTML='<span>'+esc(fig.usage)+'</span><div class="filebtns">'+download(n,'json','JSON')+download(n,'png','高清 PNG')+download(n,'pptx','下载 PPT','solid')+'</div>';
    assignFiles($('.viewer-foot'));
    image.alt=figTitles[n-1];
    image.onload=()=>resize(0);
    image.src=asset(source(fig,'png'));
    preview.showModal();resize(0);
  }
  let timeout;
  function toast(txt){
    const el=$('#notice');
    el.textContent=txt;el.classList.add('up');
    clearTimeout(timeout);timeout=setTimeout(()=>el.classList.remove('up'),1900);
  }
  async function copy(btn) {
    const text=copies[+btn.dataset.copy];
    if(btn.classList.contains('done')) return;
    try{
      await navigator.clipboard.writeText(text);
    }catch(_){
      const ta=document.createElement('textarea');
      ta.value=text;ta.className='fallback';document.body.append(ta);ta.select();
      let ok=false;
      try {ok=document.execCommand('copy')}catch(_){}
      ta.remove();btn.focus({preventScroll:true});
      if(!ok){window.prompt('请复制下方内容',text);return;}
    }
    const previous=btn.innerHTML;
    btn.innerHTML=icon('Check',15)+(btn.classList.contains('quick-copy')?'':'已复制');btn.classList.add('done');
    toast('已复制到剪贴板');
    setTimeout(()=>{btn.innerHTML=previous;btn.classList.remove('done')},1750);
  }
  $$('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon));
  $('#pack').href=asset(zip);
  $('#searchOpen').onclick=find;
  $('#exitSearch').onclick=()=>search.close();
  $('#quit').onclick=()=>preview.close();
  q.oninput=runSearch;
  search.onkeydown=e=>{
    const hits=$$('.hit',search),i=hits.indexOf(document.activeElement);
    if(e.key==='Enter'&&document.activeElement===q){hits[0]?.click();e.preventDefault();}
    if(['ArrowDown','ArrowUp'].includes(e.key)){
      e.preventDefault();
      (e.key==='ArrowDown'?hits[i+1]||q:hits[i-1]||q).focus();
    }
  };
  $('#fit').onclick=()=>resize(0);
  image.onclick=()=>resize(zoom===1?2:0);
  window.addEventListener('resize',()=>{if(preview.open)resize(0);});
  document.addEventListener('keydown',e=>{
    if (search.open||preview.open)return;
    if(e.key==='/'||((e.ctrlKey||e.metaKey)&&e.key==='k')){e.preventDefault();find();}
  });
  document.addEventListener('click',e=>{
    const target=e.target;
    if(target===search||target===preview) {
      const r=target.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)target.close();
    }
    const link=target.closest('a[href^="#"]');
    if(link?.hash==='#main'){
      e.preventDefault();main.focus();main.scrollIntoView();return;
    }
    if(link?.hash===location.hash){e.preventDefault();route();return;}
    const btn=target.closest('button');
    if(!btn)return;
    if(btn.hasAttribute('data-copy'))copy(btn);
    if(btn.dataset.view)view(+btn.dataset.view);
    if(btn.dataset.open){
      search.close();
      const url=btn.dataset.open;
      if(/^\d+$/.test(url))view(+url);
      else if(location.hash==='#'+url)route();
      else location.hash=url;
    }
    if(btn.dataset.step)resize(+btn.dataset.step);
  });
  window.addEventListener('hashchange',()=>route());
  route(true);
})();
