(function(){
  const q=document.getElementById('search'), state=document.getElementById('state-filter'), entity=document.getElementById('entity-filter');
  const reset=document.getElementById('reset-filters'), empty=document.getElementById('empty-filter');
  const cards=Array.from(document.querySelectorAll('[data-filter-card]'));
  const sectionEmpties=Array.from(document.querySelectorAll('[data-empty-section]'), message=>[message,Array.from(message.closest('section').querySelectorAll('[data-filter-card]'))]);
  const sectionFilters=['findings','candidates','outcomes','gaps'].map(id=>{
    const heading=document.getElementById(id).querySelector('.section-head');
    const clear=document.createElement('button');
    clear.className='quiet-button';
    clear.textContent='Clear filters';
    clear.onclick=()=>{
      setFilters();
      heading.scrollIntoView();
    };
    heading.append(clear);
    return clear;
  });
  const jump=document.createElement('button');
  jump.className='quiet-button';
  jump.textContent='Go to matches ↓';
  reset.before(jump);
  const attributes={audit:'auditStatus',analysis:'analysisStates',work:'workStates',kind:'kind',map:'freshness',gap:'gapStatus'};
  function matches(data,dimension,value){
    switch(dimension){
      case 'all': return true;
      case 'outstanding': return data.outstanding==='true';
      case 'delivery': return data.deliveryPending==='true';
      case 'inputs': return data.freshness==='changed'||data.outcomeFreshness==='changed'||
          (data.workStates||'').split('|').includes('verification changed');
      default: return (data[attributes[dimension]]||'').split('|').includes(value);
    }
  }
  function apply(){
    const needle=q.value.toLowerCase().trim(), [dimension,value]=state.value.split(':');
    const active=Boolean(needle||entity.value!=='all'||dimension!=='all');
    const visible=[];
    for(const card of cards){
      const data=card.dataset;
      const show=(!needle||(data.search||'').toLowerCase().includes(needle))&&
        (entity.value==='all'||data.entity===entity.value)&&matches(data,dimension,value);
      card.classList.toggle('hidden',!show);
      if(!show)continue;
      visible.push(card);
      if(active){
        for(let parent=card.parentElement;parent;parent=parent.parentElement){
          if(parent.tagName==='DETAILS')parent.open=true;
        }
      }
    }
    for(const group of document.querySelectorAll('[data-filter-group]')){
      group.classList.toggle('hidden',!group.querySelector('[data-filter-card]:not(.hidden)'));
    }
    reset.hidden=!active;
    empty.hidden=!active||visible.length>0;
    jump.hidden=!active||!visible.length;
    jump.onclick=()=>visible[0]?.scrollIntoView();
    sectionFilters.forEach(clear=>clear.hidden=!active);
    for(const [message,records] of sectionEmpties){
      message.hidden=!active||!records.length||records.some(el=>!el.classList.contains('hidden'));
    }
    const count=document.getElementById('filter-count');
    count.textContent=active?`${visible.length} of ${cards.length} records match`:`${cards.length} searchable records`;
  }
  function setFilters(kind='all',wanted='all'){
    q.value='';
    entity.value=kind;
    state.value=wanted;
    apply();
  }
  reset.addEventListener('click',()=>{setFilters();q.focus();});
  q.addEventListener('input',apply);
  state.addEventListener('change',apply);
  entity.addEventListener('change',apply);
  apply();
  const reveal=id=>{
    const target=document.getElementById(id);
    if(!target)return null;
    if(target.closest('[data-filter-card].hidden, [data-filter-group].hidden'))setFilters();
    let parent=target;
    while(parent){if(parent.tagName==='DETAILS')parent.open=true;parent=parent.parentElement;}
    return target;
  };
  const byId=id=>document.getElementById(id);
  const theme=byId('theme');
  const setTheme=dark=>{
    document.documentElement.dataset.theme=dark?'dark':'light';
    theme.setAttribute('aria-pressed',String(dark));
  };
  setTheme(matchMedia('(prefers-color-scheme: dark)').matches);
  theme.hidden=false;
  theme.onclick=()=>setTheme(document.documentElement.dataset.theme!=='dark');

  const nav=[...document.querySelectorAll('.sidebar>nav a')];
  const sections=nav.map(a=>byId(a.hash.slice(1)));
  let current;
  const trackSection=()=>{
    const top=Math.min(160,innerHeight/4);
    let index=sections.findLastIndex(section=>section.getBoundingClientRect().top<=top);
    if(innerHeight+scrollY>=document.documentElement.scrollHeight-2)index=sections.length-1;
    const next=nav[Math.max(0,index)];
    if(next!==current){
      current?.removeAttribute('aria-current');
      current=next;
      current.setAttribute('aria-current','location');
      toggle.textContent=current.querySelector('span').textContent;
    }
  };
  const toggle=byId('sections-toggle');
  toggle.hidden=false;
  const closeMenu=()=>toggle.setAttribute('aria-expanded','false');
  toggle.onclick=()=>toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded')!=='true'));
  document.addEventListener('click',e=>{if(!toggle.contains(e.target))closeMenu();});
  addEventListener('scroll',trackSection,{passive:true});
  new ResizeObserver(trackSection).observe(document.querySelector('main'));
  trackSection();

  const panel=byId('architecture'), viewport=panel.querySelector('.map-scroll'), graph=viewport.querySelector('svg');
  const picker=byId('map-select'), inspector=byId('connections'), expand=byId('expand-map');
  const nodes=new Map([...graph.querySelectorAll('[data-map-node]')].map(node=>[node.dataset.mapNode,node]));
  const edges=[...graph.querySelectorAll('[data-from]')];
  expand.hidden=panel.querySelector('.map-tools').hidden=panel.querySelector('.map-actions').hidden=false;
  const {width,height}=graph.viewBox.baseVal;
  const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n));
  let scale=1, automatic=true;
  const fit=()=>Math.min(viewport.clientWidth/width,viewport.clientHeight/height);
  const zoom=(factor,auto=false)=>{
    automatic=auto;
    const x=Math.min(width/2,viewport.clientWidth/(2*scale))+viewport.scrollLeft/scale;
    const y=Math.min(height/2,viewport.clientHeight/(2*scale))+viewport.scrollTop/scale;
    scale=clamp(factor,Math.min(fit(),0.5),2.5);
    graph.style.width=width*scale+'px';
    graph.style.height=height*scale+'px';
    viewport.scrollLeft=x*scale-viewport.clientWidth/2;
    viewport.scrollTop=y*scale-viewport.clientHeight/2;
    byId('zoom-reset').textContent=Math.max(1,Math.round(scale*100))+'%';
    byId('zoom-in').disabled=scale>=2.5;
    byId('zoom-out').disabled=scale<=Math.min(fit(),0.5);
  };
  const center=node=>{
    const tile=node.getBoundingClientRect(), frame=viewport.getBoundingClientRect();
    viewport.scrollLeft+=tile.x+tile.width/2-frame.x-frame.width/2;
    viewport.scrollTop+=tile.y+tile.height/2-frame.y-frame.height/2;
  };
  function resize(){
    if(automatic)zoom(clamp(fit(),0.88,1.14),true);
    if(picker.value)center(nodes.get(picker.value));
  }
  new ResizeObserver(resize).observe(viewport);
  resize();
  // On tall graphs the first layer can start well below the upper edge.
  const first=nodes.values().next().value;
  if(first&&first.getBoundingClientRect().top>=viewport.getBoundingClientRect().bottom)center(first);
  byId('zoom-in').onclick=()=>zoom(scale*1.25);
  byId('zoom-out').onclick=()=>zoom(scale/1.25);
  byId('zoom-reset').onclick=()=>zoom(1);
  byId('map-fit').onclick=()=>zoom(Math.min(1.5,fit()));
  function maximize(active){
    panel.classList.toggle('maximized',active);
    document.body.classList.toggle('map-expanded',active);
    expand.setAttribute('aria-pressed',String(active));
    expand.setAttribute('aria-label',expand.title=active?'Restore map':'Expand map');
    for(const other of document.querySelectorAll('.sidebar,main>*'))if(other!==panel)other.inert=active;
    automatic=true;
    expand.focus({preventScroll:true});
  }
  expand.onclick=()=>maximize(!panel.classList.contains('maximized'));

  // Only pan on background drags. Node links and native touch scrolling stay independent.
  let drag;
  viewport.addEventListener('pointerdown',e=>{
    if(e.pointerType!=='mouse'||e.button!==0||e.target.closest('a')||e.target===viewport)return;
    drag={x:e.clientX+viewport.scrollLeft,y:e.clientY+viewport.scrollTop};
    viewport.setPointerCapture(e.pointerId);
    viewport.classList.add('dragging');
  });
  viewport.addEventListener('pointermove',e=>{
    if(drag){viewport.scrollLeft=drag.x-e.clientX;viewport.scrollTop=drag.y-e.clientY;}
  });
  viewport.addEventListener('lostpointercapture',()=>{drag=null;viewport.classList.remove('dragging');});

  function highlight(id){
    const adjacent=new Set([id]);
    for(const edge of edges){
      const {from,to}=edge.dataset;
      const direction=from===id?'to':to===id?'from':'';
      if(direction){adjacent.add(from);adjacent.add(to);}
      edge.classList.toggle('is-dim',Boolean(id&&!direction));
      edge.dataset.direction=direction;
      edge.setAttribute('marker-end','url(#'+(direction?direction+'-':'')+'arrow)');
    }
    for(const [sid,node] of nodes){
      node.classList.toggle('is-dim',Boolean(id&&!adjacent.has(sid)));
      node.classList.toggle('is-active',sid===id);
    }
  }
  const nameOf=id=>byId('subsystem-'+id).querySelector('h3').textContent;
  function neighbors(container,id,side){
    container.replaceChildren();
    for(const {dataset} of edges){
      if(dataset[side]!==id)continue;
      const other=side==='to'?dataset.from:dataset.to;
      const button=document.createElement('button');
      button.textContent=nameOf(other);
      button.title=dataset.from+' → '+dataset.to;
      button.onclick=()=>{select(other);picker.focus({preventScroll:true});};
      container.append(button);
    }
    if(!container.childElementCount)container.textContent='None recorded';
  }
  function select(id,scroll=true){
    picker.value=id;
    highlight(id);
    inspector.hidden=!id;
    if(!id)return;
    const link=byId('map-open');
    link.href='#subsystem-'+id;
    link.textContent='Inspect '+nameOf(id)+' →';
    neighbors(byId('map-in'),id,'to');
    neighbors(byId('map-out'),id,'from');
    if(scale<0.8)zoom(1);
    center(nodes.get(id));
    if(scroll&&!panel.classList.contains('maximized'))inspector.scrollIntoView({block:'nearest'});
  }
  picker.onchange=()=>select(picker.value);
  byId('clear-map').onclick=()=>{select('');picker.focus({preventScroll:true});};
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape')return;
    if(toggle.getAttribute('aria-expanded')==='true'){closeMenu();toggle.focus();return;}
    if(panel.classList.contains('maximized'))maximize(false);
    else if(picker.value&&panel.contains(document.activeElement))byId('clear-map').click();
  });
  for(const [id,node] of nodes){
    node.addEventListener('mouseenter',()=>{if(!picker.value)highlight(id);});
    node.addEventListener('mouseleave',()=>highlight(picker.value));
    node.addEventListener('focus',()=>{if(!picker.value)highlight(id);});
    node.addEventListener('blur',()=>highlight(picker.value));
    node.addEventListener('click',e=>{
      if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
      e.preventDefault();
      select(id);
    });
  }
  for(const text of graph.querySelectorAll('text')){
    if(text.getComputedTextLength()>202){
      text.setAttribute('textLength','202');
      text.setAttribute('lengthAdjust','spacingAndGlyphs');
    }
  }
  // Keep native anchors and history, even when a destination is filtered or collapsed.
  document.querySelectorAll('a[href^="#"],#map-open').forEach(link=>link.addEventListener('click',e=>{
    if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    if(panel.classList.contains('maximized'))maximize(false);
    if(link.dataset.locate)select(link.dataset.locate,false);
    if(nav.includes(link)&&['subsystems','findings','candidates','outcomes','gaps'].includes(link.hash.slice(1)))setFilters();
    if(link.dataset.showEntity)setFilters(link.dataset.showEntity,link.dataset.showState);
    reveal(link.getAttribute('href').slice(1));
  }));
  const revealHash=()=>{
    if(panel.classList.contains('maximized'))maximize(false);
    const target=reveal(window.location.hash.slice(1));
    if(target)target.scrollIntoView();
  };
  window.addEventListener('hashchange',revealHash);
  if(window.location.hash)requestAnimationFrame(revealHash);
  document.documentElement.classList.add('interactive');
  document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',async()=>{
    const value=button.dataset.copy;
    try{
      if(navigator.clipboard?.writeText)await navigator.clipboard.writeText(value);
      else{
        const area=document.createElement('textarea');
        area.value=value;
        area.style.position='fixed';
        area.style.opacity='0';
        document.body.appendChild(area);
        area.select();
        try{
          if(!document.execCommand('copy'))throw new Error('Clipboard unavailable');
        }finally{area.remove();}
      }
      const old=button.textContent;
      if(old!=='Copied'){
        button.textContent='Copied';
        setTimeout(()=>button.textContent=old,1200);
      }
    }catch(_){window.prompt('Copy this command',value);}
  }));
  let saved;
  document.querySelectorAll('[data-history-index]').forEach(detail=>detail.addEventListener('toggle',()=>{
    if(!detail.open||detail.dataset.loaded)return;
    if(!saved){const wire=JSON.parse(document.getElementById('audit-codebase-state').textContent);
      const expand=x=>Array.isArray(x)?x.map(expand):x&&typeof x==='object'?(Object.hasOwn(x,'$atlas_ref')?wire.objects[x.$atlas_ref]:Object.fromEntries(Object.entries(x).map(([k,v])=>[k,expand(v)]))):x;
      saved=expand(wire.state);}
    detail.querySelector('pre').textContent=JSON.stringify(saved.history[Number(detail.dataset.historyIndex)],null,2);
    detail.dataset.loaded='true';
  }));
})();
