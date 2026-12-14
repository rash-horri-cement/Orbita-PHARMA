/* ORBITA PHARMA — management overview production-line cards */
(()=> {
 const init=()=>{
  const host=document.getElementById('production-lines');
  if(!host) return;
  const $=id=>document.getElementById(id);
  const key='orbita-pharma-production-lines-v1';
  const defaults=[
   {id:'SOL-01',name:'خط تولید قرص ۱',area:'داروهای جامد',status:'running',performance:91},
   {id:'SOL-02',name:'خط تولید کپسول',area:'داروهای جامد',status:'running',performance:86},
   {id:'SOL-03',name:'خط پرس و بسته‌بندی',area:'داروهای جامد',status:'warning',performance:68},
   {id:'LIQ-01',name:'خط شربت ۱',area:'داروهای مایع',status:'running',performance:88},
   {id:'LIQ-02',name:'خط محلول خوراکی',area:'داروهای مایع',status:'standby',performance:0},
   {id:'STR-01',name:'خط پرکنی ویال',area:'داروهای تزریقی استریل',status:'running',performance:94},
   {id:'STR-02',name:'خط آمپول',area:'داروهای تزریقی استریل',status:'stopped',performance:0}
  ];
  let lines=defaults.map(x=>({...x})),editingId=null;
  try{
   const saved=JSON.parse(localStorage.getItem(key)||'null');
   if(Array.isArray(saved)&&saved.every(x=>x&&x.id&&x.name&&x.area&&x.status)) lines=saved;
  }catch(e){}
  const statuses={
   running:{label:'در حال تولید',dot:'',pill:'ok'},
   stopped:{label:'متوقف',dot:'warn',pill:'bad'},
   warning:{label:'نیازمند بررسی',dot:'warn',pill:'warn'},
   standby:{label:'آماده‌به‌کار',dot:'',pill:'info'}
  };
  const escapeHtml=value=>String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const persist=()=>{try{localStorage.setItem(key,JSON.stringify(lines));}catch(e){}};
  const stagesFor=area=>area==='داروهای مایع'?['آماده‌سازی مواد','مخزن ساخت','همگن‌سازی','فیلتراسیون','پرکنی','بسته‌بندی']:area==='داروهای تزریقی استریل'?['آماده‌سازی اجزا','شست‌وشو','استریلیزاسیون','ناحیه استریل','پرکنی','بازرسی و بسته‌بندی']:['توزین مواد','الک و آماده‌سازی','گرانول‌سازی','خشک‌کن','پرس قرص','روکش و بسته‌بندی'];
  const statusLabel={running:'در حال تولید',stopped:'متوقف',warning:'نیازمند بررسی',standby:'آماده‌به‌کار'};
  const render=()=>{
   const filter=$('filter')?.value||'all';
   const shown=lines.filter(x=>filter==='all'||x.area===filter);
   host.innerHTML=shown.length?shown.map(x=>{
    const stages=stagesFor(x.area),problem=x.status==='stopped'||x.status==='warning';
    const focus=Math.max(0,Math.min(stages.length-1,Number(x.focusStage??(x.status==='stopped'?4:x.status==='warning'?3:1))));
    const nodes=stages.map((name,i)=>{
     const state=problem&&i===focus?x.status:(x.status==='standby'?'standby':'running');
     return '<button type="button" class="process-node '+state+'" data-node-line="'+escapeHtml(x.id)+'" data-node-stage="'+i+'" aria-pressed="false"><span class="node-symbol">'+(i===focus&&problem?'⚠':'▣')+'</span><b>'+escapeHtml(name)+'</b><small>ایستگاه '+String(i+1).padStart(2,'0')+'</small><span class="node-state">'+(state==='running'?'فعال':statusLabel[state])+'</span></button>';
    }).join('');
    return '<div class="schematic-lane" data-lane="'+escapeHtml(x.id)+'"><div class="lane-head"><div><div class="lane-name">'+escapeHtml(x.name)+'</div><div class="lane-meta">'+escapeHtml(x.area)+' · '+escapeHtml(x.id)+'</div></div><span class="lane-status '+x.status+'">'+statusLabel[x.status]+'</span></div><div class="process-track" aria-label="شماتیک '+escapeHtml(x.name)+'">'+nodes+'</div></div>';
   }).join(''):'<div class="issue-empty">برای این فیلتر خطی تعریف نشده است.</div>';
   const issues=lines.filter(x=>x.status==='stopped'||x.status==='warning');
   const issueHost=$('line-issues');
   if(issueHost)issueHost.innerHTML=issues.length?issues.map(x=>'<div class="issue-item" data-issue-line="'+escapeHtml(x.id)+'"><span class="issue-bar '+(x.status==='warning'?'warning':'')+'"></span><div><b>'+escapeHtml(x.name)+' · '+statusLabel[x.status]+'</b><small>'+(x.status==='stopped'?'توقف ثبت‌شده در داده نمایشی؛ علت و مدت باید از منبع معتبر دریافت شود.':'وضعیت نیازمند بررسی؛ جزئیات در ایستگاه مشخص شود.')+'</small></div></div>').join(''):'<div class="issue-empty">در داده نمایشی فعلی توقف یا هشدار ثبت نشده است.</div>';
   if($('issue-count'))$('issue-count').textContent=issues.length+' مورد';
   [['solid-count','داروهای جامد'],['liquid-count','داروهای مایع'],['sterile-count','داروهای تزریقی استریل']].forEach(([id,area])=>{const el=$(id);if(el)el.textContent=lines.filter(x=>x.area===area).length+' خط تولید';});
  };
  const manager=$('line-manager'),form=$('line-form'),message=$('form-message');
  const reset=()=>{
   editingId=null;form?.reset();
   if($('line-performance'))$('line-performance').value=85;
   if(message)message.textContent='';
   const submit=form?.querySelector('[type="submit"]');if(submit)submit.textContent='ذخیره خط';
  };
  const openManager=()=>{if(manager)manager.hidden=false;};
  $('manage-lines')?.addEventListener('click',openManager);
  $('close-manager')?.addEventListener('click',()=>{if(manager)manager.hidden=true;reset();});
  $('cancel-edit')?.addEventListener('click',reset);
  $('filter')?.addEventListener('change',render);
  host.addEventListener('click',event=>{
   const node=event.target.closest('[data-node-line]');
   if(node){
    const item=lines.find(x=>x.id===node.dataset.nodeLine);if(!item)return;
    const stage=stagesFor(item.area)[Number(node.dataset.nodeStage)];
    host.querySelectorAll('.process-node').forEach(n=>n.setAttribute('aria-pressed',n===node?'true':'false'));
    const detail=$('selected-equipment');if(detail)detail.innerHTML='<b>'+escapeHtml(item.name)+' · '+escapeHtml(stage)+'</b><p>شناسه خط: '+escapeHtml(item.id)+' · وضعیت خط: '+statusLabel[item.status]+' · عملکرد ثبت‌شده نمایشی: '+Number(item.performance||0)+'٪</p>';
    return;
   }
   const issue=event.target.closest('[data-issue-line]');
   if(issue){const lane=host.querySelector('[data-lane="'+CSS.escape(issue.dataset.issueLine)+'"]');lane?.scrollIntoView({behavior:'smooth',block:'center'});return;}
   const edit=event.target.closest('[data-edit]');
   const del=event.target.closest('[data-delete]');
   if(edit){
    const item=lines.find(x=>x.id===edit.dataset.edit);if(!item)return;
    openManager();editingId=item.id;
    $('line-name').value=item.name;$('line-area').value=item.area;
    $('line-status').value=item.status;$('line-performance').value=item.performance;
    const submit=form?.querySelector('[type="submit"]');if(submit)submit.textContent='ثبت ویرایش';
    if(message)message.textContent='در حال ویرایش: '+item.name;
    manager.scrollIntoView({behavior:'smooth',block:'nearest'});
   }
   if(del){
    const item=lines.find(x=>x.id===del.dataset.delete);if(!item)return;
    if(!confirm('خط «'+item.name+'» از فهرست نمایشی حذف شود؟'))return;
    lines=lines.filter(x=>x.id!==item.id);persist();render();reset();
   }
  });
  form?.addEventListener('submit',event=>{
   event.preventDefault();
   const name=$('line-name').value.trim(),area=$('line-area').value;
   const status=$('line-status').value,performance=Number($('line-performance').value);
   if(!name){if(message)message.textContent='نام خط را وارد کنید.';return;}
   if(!Number.isFinite(performance)||performance<0||performance>100){if(message)message.textContent='درصد عملکرد باید بین صفر تا صد باشد.';return;}
   if(editingId){
    lines=lines.map(x=>x.id===editingId?{...x,name,area,status,performance}:x);
   }else{
    lines.push({id:'USR-'+Date.now().toString(36).toUpperCase(),name,area,status,performance});
   }
   persist();render();reset();
   if(message)message.textContent='تغییرات ذخیره شد.';
  });
  render();
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
