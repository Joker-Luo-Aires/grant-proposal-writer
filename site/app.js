'use strict';
(() => {
  const $ = (q, root=document) => root.querySelector(q);
  const $$ = (q, root=document) => [...root.querySelectorAll(q)];
  const esc = t => String(t).replace(/[&<>"']/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[c]));
  const icon = (name,s=18) => '<svg class="ic" width="'+s+'" height="'+s+'" viewBox="0 0 24 24" stroke-width="1.8" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" fill="none" aria-hidden="true">'+window.ICONS[name]+'</svg>';
  const siteName = document.querySelector('meta[name="application-name"]').content;
  const {prompts, texts, figs, examples, style, how} = window.LIBRARY;

  const zip = 'downloads/grant-proposal-writer.zip';
  const asset = key => window.OFFLINE?.[key] || key;
  const source = (fig,ext) => 'skills/grant-proposal-writer/assets/engineering/'+fig.id+'.'+ext;
  const pages = {prompts:'提示词', texts:'写作模板', figs:'绘图模板', examples:'图文示范', style:'风格指南', guide:'使用说明'};
  const main = $('#main'), preview = $('#preview'), search=$('#search'), q=$('#q');
  const figTitles = ['研究内容逻辑图','总体技术路线图','研究路径对照图','机理与测量原理图','交叉对照与验证图','前期成果与条件图','知识检索与反馈图','创新点对比图'];
  const sampleFigs = [3,1,2,4,5,8,6];
  const chapters = [
    // link, heading, prompts, writing templates, diagrams, paired example
    ['content','研究内容',[1,2],[9,10,11],[1],4],
    ['plan','研究方案（技术路线）',[3,4],[12,13,14],[2,4,5,7],7],
    ['innovation','创新点',[5,6],[15],[8],9],
    ['general','通用提示词',[7,8],[],[],1],
    ['abstract','题名与摘要',[9],[1,2],[],1],
    ['background','立项依据与研究现状',[10,14],[3,4,5],[3],2],
    ['questions','科学问题与研究目标',[11],[6,7,8],[],3],
    ['basis','研究基础与可行性',[12,17],[16],[6],10],
    ['schedule','进度与预期成果',[13],[17],[],0],
    ['methods','分项原理与验证',[15,16],[],[4,5,7],8],
  ].map(([id,title,p,t,f,e])=>({id,title,prompts:p,texts:t,figs:f,example:e}));
  const forms = [
    {title:'安装与调用',html:'<p>下载 Skill 压缩包，解压后把整个 <code>grant-proposal-writer</code> 目录放入 <code>~/.codex/skills/</code>。确认路径为 <code>~/.codex/skills/grant-proposal-writer/SKILL.md</code>，再打开新的 Codex 会话。</p><p>在对话中附上自己的材料和申报提纲，然后复制下列指令。页面本身只提供查阅与下载，不会收集申请材料。</p>'},
    {title:'绘图与 Word 插图',html:how[0].html},
    {title:'脚本调用与更新',html:how[1].html},
    {title:'项目与参考来源',html:'<p>Grant Proposal Writer 用于中文科研申请书撰写与配图。网页与安装包读取同一套提示词和模板。图中数据关系与段落均为写法示范，未附申请书原件。具体要求以目标年度的申请指南和表单为准。</p><p>部分科学问题和章节组织方法改写自 <a href="https://github.com/Zenine/nsfc-writing">Zenine / nsfc-writing</a>，原作遵循 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。其他参考包括 researchwrite、<a href="https://github.com/huangwb8/ChineseResearchLaTeX">ChineseResearchLaTeX</a> 和 <a href="https://github.com/njzjz/nsfc-agent-skills">nsfc-figure</a>。图标来自 <a href="https://lucide.dev/">Lucide</a>。</p>'},
  ];
  const groups = {examples,style,guide:forms};
  const usage = [
    '用 $grant-proposal-writer 根据附件撰写研究内容。先写总述，再分项写明待研究的关系、阶段产出及各项之间的联系。',
    '用 $grant-proposal-writer 为这段研究方案绘制技术路线图。先制作可编辑的 PPT，用 PowerPoint 导出高清 PNG，再插入 Word 副本，沿用原题注。'
  ];
  const pad = n => String(n).padStart(2,'0');
  const markup = t => t.replace(/〔[^〕\n<>]+〕/g, a=>'<mark>'+a+'</mark>');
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
  function figureCard(n,compact=false) {
    const f=figs[n-1];
    return '<section class="paper figure-card'+(compact?' related':'')+'">'+
      (compact?'<h3>'+icon('Presentation',18)+'配套绘图模板</h3>':'')+
      thumb(n)+'<div class="caption">'+'<h3>'+figTitles[n-1]+'</h3></div>'+
      (compact?'':'<p>'+esc(f.note)+'</p>')+'<div class="filebtns">'+download(n,'pptx','下载 PPT','tint')+download(n,'png','PNG')+'</div></section>';
  }
  function promptCard(n,chapter){
    const p=prompts[n-1], graph=p.title.startsWith('绘图');
    const title=p.title.includes('总')&&n<=8?p.title:(graph?'绘图提示词':'文字提示词');
    const sub=p.title.split(' · ')[1];
    let related='';
    if(graph&&chapter.figs.length) related=navLink('figs/'+(chapter.id==='methods'?'plan':chapter.id),'查看绘图模板');
    if(!graph&&chapter.texts.length) related=navLink('texts/'+chapter.id,'查看写作模板');
    const showSub=(chapter.id==='methods'||(graph&&!['content','plan','innovation','general'].includes(chapter.id)));
    return '<section class="paper prompt" id="p-'+n+'"><div class="paper-title"><h3>'+tag(graph?'Network':'PenLine',graph?'orange':'')+title+'</h3>'+copyBtn(p.raw)+'</div>'+
        (showSub?'<h4>'+esc(sub)+'</h4>':'')+reading('',p.html)+
        (related?'<div class="links">'+related+'</div>':'')+'</section>';
  }
  function textCard(n){
    let a=texts[n-1];
    return '<section class="paper prose" id="t-'+n+'"><div class="paper-title"><h3><small>'+pad(n)+'</small>'+esc(a.title)+'</h3>'+copyBtn(a.raw,'复制模板')+'</div>'+reading('body-text',markup(a.html))+'</section>';
  }
  function chapterMenu(page,chapter) {
    let h='<aside class="paper index"><h2>'+icon('List',18)+'章节目录</h2><nav aria-label="按章节浏览">';
    for(const c of chapters){
      if(!c[page].length)continue;
      if(c.id===(page==='prompts'?'general':'abstract'))h+='<div class="divider"></div>';
      h+=sideLink(page+'/'+c.id,c.title,c===chapter,c[page].length);
    }
    return h+'</nav></aside>';
  }
  function sectionHeading(heading,after='') {
    return '<div class="section-header"><h2>'+esc(heading)+'</h2>'+after+'</div>';
  }
  function library(page,part){
    let chapter=chapters.find(c=>c.id===part&&c[page].length)||chapters[0];
    const active=page==='prompts', section=chapter.title;
    let center=sectionHeading(section,chapter.example?navLink('examples/'+chapter.example,'图文示范','BookOpenText'):'');
    if(!active)center+='<div class="hint">将 <mark>〔 〕</mark> 中的内容替换为本项目材料。请以当次申报提纲为准。</div>';
    center+=chapter[page].map(n=>active?promptCard(n,chapter):textCard(n)).join('');
    let right='';
    if(chapter.figs.length) {
      right=figureCard(chapter.figs[0],true);
      if(chapter.figs.length>1) {
        right+='<div class="paper extras"><h3>更多配图</h3>'+chapter.figs.slice(1).map(n=>'<button data-view="'+n+'">'+figTitles[n-1]+icon('Maximize2',15)+'</button>').join('')+'</div>';
      }
    }
    main.innerHTML='<div class="layout '+(right?'':'wide')+'">'+chapterMenu(page,chapter)+'<div class="content">'+center+'</div>'+(right?'<div class="rail">'+right+'</div>':'')+'</div>';
    return section;
  }
  function gallery(part) {
    const entries={all:['全部',[1,2,8,3,4,5,6,7]],content:['研究内容',[1]],plan:['研究方案（技术路线）',[2,4,5,7]],innovation:['创新点',[8]],background:['立项依据',[3]],basis:['研究基础',[6]]};
    if(!Object.hasOwn(entries,part))part='all';
    const filter=Object.entries(entries).map(([id,[label]])=>'<a href="#figs/'+id+'" '+(id===part?'aria-current="page"':'')+'>'+label+'</a>').join('');
    main.innerHTML='<div class="gallery-top"><nav class="filters" aria-label="筛选绘图模板">'+filter+'</nav>'+navLink('guide/2','PPT 插图流程')+'</div>'+
        '<div class="gallery">'+entries[part][1].map(n=>figureCard(n)).join('')+'</div>';
    return '绘图模板';
  }
  function article(page,part) {
    const articles=groups[page], i=articles[+part-1]?+part:1, entry=articles[i-1];
    let nav='<aside class="paper index"><h2>'+icon('List',18)+'目录</h2><nav aria-label="目录">';
    articles.forEach((a,k)=>{
      if(page==='style'&&k===7)nav+='<div class="divider"></div>';
      nav+=sideLink(page+'/'+(k+1),a.title,i===k+1);
    });
    let html=entry.html, start='', end='';
    if(page==='examples'){
      start='<p class="hint">示范课题为变流量工况下的出口温度预测偏差辨识。以下为虚构研究设计，未提供实测结果。</p>';
      html=html.replace(/<!--FIG:(\d)-->/g,(_,id)=>thumb(sampleFigs[Number(id)-1],'inline-fig'));
      if(i===10) html+='<p><strong>图7　前期研究条件与数据的图位示例</strong></p>';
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
  const tabs=[['prompts','MessageSquareText',prompts.length],['texts','FileText',texts.length],['figs','Presentation',figs.length]];
  function route(first=false){
    let [page,part,anchor]=location.hash.slice(1).split('/');
    if(!Object.hasOwn(pages,page)) page='prompts';
    const lib=!Object.hasOwn(groups,page);
    $('#tabs').innerHTML=lib?tabs.map(([id,ic,n])=>{
      const same=chapters.find(c=>c.id===part&&c[id]?.length);
      let dest=id==='figs'?'all':(same?.id||'content');
      return '<a href="#'+id+'/'+dest+'" '+(id===page?'aria-current="page"':'')+'>'+icon(ic,19)+pages[id]+'<small>'+n+'</small></a>';
    }).join(''):'<div class="heading">'+icon(({examples:'BookOpen',style:'Compass',guide:'BookOpenText'})[page],21)+pages[page]+'</div>';
    $$('[data-nav]').forEach(a=>{
      if (a.dataset.nav===(lib?'library':page))a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    });
    copies=[];
    let title=page==='figs'?gallery(part):lib?library(page,part):article(page,part);
    assignFiles(main);
    const isHome = page==='prompts' && (!part || part==='content') && !anchor;
    document.title = isHome ? siteName : siteName+' · '+title;
    const sel=$('aside nav [aria-current]',main);
    if(sel&&sel.parentElement.scrollWidth>sel.parentElement.clientWidth) sel.parentElement.scrollLeft=sel.offsetLeft-20;
    if(sel&&sel.parentElement.scrollHeight>sel.parentElement.clientHeight)sel.parentElement.scrollTop=Math.max(0,sel.offsetTop-150);
    const dest=anchor&&document.getElementById(anchor);
    if(dest&&main.contains(dest)) {
      dest.classList.add('jump');
      dest.scrollIntoView({block:'center'});
    } else if(!first){
      let bar=$('#toolbar');
      if(scrollY>bar.offsetTop||innerWidth<760||page==='figs')bar.scrollIntoView({block:'start'});
      else scrollTo(0,0);
    }
  }
  const index=[];
  for (const c of chapters) {
    for (const id of c.prompts)index.push(['提示词',prompts[id-1].title,prompts[id-1].raw,'prompts/'+c.id+'/p-'+id,c.title]);
    for (const id of c.texts)index.push(['写作模板',texts[id-1].title,texts[id-1].raw,'texts/'+c.id+'/t-'+id,c.title]);
  }
  figs.forEach((f,i)=>index.push(['绘图模板',figTitles[i],f.usage+f.note,i+1,'PPT PPTX 配图 '+(i===1?'研究方案 技术路线':'')]));
  for(const [p,items] of Object.entries(groups)){
    items.forEach((a,k)=>index.push([pages[p],a.title,a.raw||a.html.replace(/<[^>]*>/g,''),p+'/'+(k+1),'']));
  }
  function runSearch(){
    const terms=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const results=index.filter(row=>terms.every(t=>[row[0],row[1],row[2],row[4]].join(' ').toLowerCase().includes(t)))
      .sort((a,b)=>terms.filter(t=>b[1].includes(t)).length-terms.filter(t=>a[1].includes(t)).length);
    $('#summary').textContent=terms.length?'找到 '+results.length+' 项':'搜索全部提示词、写作模板、配图与指南';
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
    btn.innerHTML=icon('Check',15)+'已复制';btn.classList.add('done');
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
