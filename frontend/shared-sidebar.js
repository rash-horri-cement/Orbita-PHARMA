/* One source of truth for every ORBITA PHARMA page */
(()=> {
 const root=document.getElementById('orbita-sidebar');
 if(!root) return;
 const items=[
  {label:'نمای کلی مدیریتی',icon:'▦',url:'index.html',key:'index.html'},
  {label:'پایش کارخانه',icon:'⌁',url:'areas/plant-monitor.html',key:'plant-monitor.html'},
  {label:'داروهای جامد',icon:'◈',url:'areas/solid-dose.html',key:'solid-dose.html'},
  {label:'داروهای مایع',icon:'◉',url:'areas/liquids.html',key:'liquids.html'},
  {label:'داروهای تزریقی استریل',icon:'◇',url:'areas/sterile-injectables.html',key:'sterile-injectables.html'},
  {label:'محیط و تهویه',icon:'⌂',url:'areas/environment-hvac.html',key:'environment-hvac.html'},
  {label:'تأسیسات و انرژی',icon:'ϟ',url:'areas/utilities-energy.html',key:'utilities-energy.html'},
  {label:'گزارش‌ها و تحلیل‌ها',icon:'▤',url:'areas/reports-analytics.html',key:'reports-analytics.html'}
 ];
 const inAreas=/\/areas\//.test(location.pathname);
 const prefix=inAreas?'../':'';
 const current=location.pathname.split('/').pop()||'index.html';
 const links=items.map(item=>{
  const active=current===item.key;
  return '<a href="'+prefix+item.url+'"'+(active?' class="active" aria-current="page"':'')+'><i aria-hidden="true">'+item.icon+'</i><span>'+item.label+'</span></a>';
 }).join('');
 root.innerHTML='<div class="brand"><img class="brand-logo" src="'+prefix+'orbita-logo.svg" alt="ORBITA"><div class="brand-copy"><b>ORBITA</b><small>One Platform. Total Visibility.</small></div></div><div class="menu-caption">منوی اصلی</div><nav class="nav" aria-label="منوی اصلی">'+links+'</nav><div class="sidefoot">محیط آزمایشی<br><b>فقط داده‌های شبیه‌سازی‌شده</b><br>به سامانه‌های کارخانه متصل نیست.</div>';
})();