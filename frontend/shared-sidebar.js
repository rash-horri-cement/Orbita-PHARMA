/* ORBITA PHARMA — Persian-first shared navigation */
(()=> {
 const root=document.getElementById('orbita-sidebar');
 if(!root) return;
 const groups=[
  {title:'نمای کلی',items:[
   {label:'نمای کلی مدیریتی',icon:'▦',url:'index.html',key:'index.html'},
   {label:'پایش کارخانه',icon:'⌁',url:'areas/plant-monitor.html',key:'plant-monitor.html'}
  ]},
  {title:'تولید',items:[
   {label:'داروهای جامد',icon:'◈',url:'areas/solid-dose.html',key:'solid-dose.html'},
   {label:'داروهای مایع',icon:'◉',url:'areas/liquids.html',key:'liquids.html'},
   {label:'داروهای تزریقی استریل',icon:'◇',url:'areas/sterile-injectables.html',key:'sterile-injectables.html'}
  ]},
  {title:'عملیات و زنجیره تأمین',items:[
   {label:'تجهیزات و نگهداری',icon:'⚙',url:'areas/equipment-maintenance.html',key:'equipment-maintenance.html'},
   {label:'انبار و مواد اولیه',icon:'▤',url:'areas/warehouse-materials.html',key:'warehouse-materials.html'},
   {label:'کنترل کیفیت و آزمایشگاه',icon:'⌕',url:'areas/quality-lab.html',key:'quality-lab.html'},
   {label:'ارسال و توزیع',icon:'⇢',url:'areas/shipping-distribution.html',key:'shipping-distribution.html'},
   {label:'واحد فروش',icon:'◫',url:'areas/sales.html',key:'sales.html'}
  ]},
  {title:'زیرساخت و تأسیسات',items:[
   {label:'محیط و تهویه',icon:'⌂',url:'areas/environment-hvac.html',key:'environment-hvac.html'},
   {label:'تأسیسات و انرژی',icon:'ϟ',url:'areas/utilities-energy.html',key:'utilities-energy.html'}
  ]},
  {title:'مدیریت و تحلیل',items:[
   {label:'هشدارها و رویدادها',icon:'⚑',url:'areas/alerts-events.html',key:'alerts-events.html'},
   {label:'گزارش‌ها و تحلیل‌ها',icon:'▥',url:'areas/reports-analytics.html',key:'reports-analytics.html'}
  ]}
 ];
 const inAreas=/\/areas\//.test(location.pathname);
 const prefix=inAreas?'../':'';
 const current=location.pathname.split('/').pop()||'index.html';
 const nav=groups.map(group=>{
  const links=group.items.map(item=>{
   const active=current===item.key;
   return '<a href="'+prefix+item.url+'"'+(active?' class="active" aria-current="page"':'')+'><i aria-hidden="true">'+item.icon+'</i><span>'+item.label+'</span></a>';
  }).join('');
  return '<div class="nav-group"><div class="nav-group-title">'+group.title+'</div>'+links+'</div>';
 }).join('');
 root.innerHTML='<div class="brand"><img class="brand-logo" src="'+prefix+'orbita-logo.svg" alt="اوربیتا"><div class="brand-copy"><b>ORBITA</b><small>یک بستر، دیدی یکپارچه</small></div></div><nav class="nav" aria-label="منوی اصلی">'+nav+'</nav><div class="sidefoot">محیط آزمایشی<br><b>فقط داده‌های شبیه‌سازی‌شده</b><br>بدون اتصال به سامانه واقعی کارخانه</div>';
})();