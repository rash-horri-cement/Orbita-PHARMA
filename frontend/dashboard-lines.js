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
  const render=()=>{
   const filter=$('filter')?.value||'all';
   const shown=lines.filter(x=>filter==='all'||x.area===filter);
   if(!shown.length){
    host.innerHTML='<div style="padding:18px;text-align:center;color:#718397;font-size:11px">برای این بخش هنوز خطی تعریف نشده است.</div>';
   }else{
    host.innerHTML=shown.map(x=>{
     const st=statuses[x.status]||statuses.warning;
     const p=Math.max(0,Math.min(100,Number(x.performance)||0));
     return '<div class="line" data-line-id="'+escapeHtml(x.id)+'"><div class="linename"><b>'+escapeHtml(x.name)+'</b><small>'+escapeHtml(x.area)+' · '+escapeHtml(x.id)+'</small><div class="line-actions"><button type="button" data-edit="'+escapeHtml(x.id)+'">ویرایش</button><button type="button" data-delete="'+escapeHtml(x.id)+'">حذف</button></div></div><div class="state"><span class="dot '+st.dot+'"></span>'+st.label+'</div><div class="bar" role="progressbar" aria-valuenow="'+p+'" aria-valuemin="0" aria-valuemax="100" aria-label="درصد عملکرد"><span style="width:'+p+'%"></span></div><div class="pct">'+p+'٪</div></div>';
    }).join('');
   }
   const countBy=(area)=>lines.filter(x=>x.area===area).length;
   [['solid-count','داروهای جامد'],['liquid-count','داروهای مایع'],['sterile-count','داروهای تزریقی استریل']].forEach(([id,area])=>{
    const el=$(id);if(el)el.textContent=countBy(area)+' خط تولید';
   });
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
