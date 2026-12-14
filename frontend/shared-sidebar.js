/* ORBITA PHARMA — Persian-first shared navigation and interface localization */
(()=> {
 const root=document.getElementById('orbita-sidebar');
 if(root){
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
  const inAreas=/\/areas\//.test(location.pathname),prefix=inAreas?'../':'';
  const current=location.pathname.split('/').pop()||'index.html';
  const nav=groups.map(group=>{
   const links=group.items.map(item=>{
    const active=current===item.key;
    return '<a href="'+prefix+item.url+'"'+(active?' class="active" aria-current="page"':'')+'><i aria-hidden="true">'+item.icon+'</i><span>'+item.label+'</span></a>';
   }).join('');
   return '<div class="nav-group"><div class="nav-group-title">'+group.title+'</div>'+links+'</div>';
  }).join('');
  root.innerHTML='<div class="brand"><img class="brand-logo" src="'+prefix+'orbita-logo.svg" alt="اوربیتا"><div class="brand-copy"><b>ORBITA</b><small>یک بستر، دیدی یکپارچه</small></div></div><nav class="nav" aria-label="منوی اصلی">'+nav+'</nav><div class="sidefoot">محیط آزمایشی<br><b>فقط داده‌های شبیه‌سازی‌شده</b><br>بدون اتصال به سامانه واقعی کارخانه</div>';
 }
 const phrases=[
 ['One Platform. Total Visibility.','یک بستر، دیدی یکپارچه'],['Orbita Pharma','اوربیتا دارو'],['pharmaceutical manufacturing domains','حوزه‌های تولید دارویی'],['A consolidated equipment and process overview across three pharmaceutical manufacturing domains.','نمای یکپارچه تجهیزات و فرایندهای سه حوزه تولید دارویی'],['Across 3 manufacturing domains','در سه حوزه تولید'],['Simulated current state','وضعیت شبیه‌سازی‌شده فعلی'],['Operational review flags','موارد نیازمند بررسی عملیاتی'],['Demo event only','صرفاً رویداد نمایشی'],['Illustrative asset list and state','فهرست نمونه تجهیزات و وضعیت آن‌ها'],['Demo events, not validated process alarms','رویدادهای نمایشی، نه هشدارهای معتبر فرایندی'],['This panel demonstrates the future equipment detail view.','این پنل، نمای آتی جزئیات تجهیزات را نمایش می‌دهد.'],['Live telemetry, approved alarm limits, engineering units, historian timestamps, maintenance references and operator actions will only appear after the site\'s OT/Automation and کیفیت teams approve the integration and intended use.','داده‌های برخط، حدود هشدار تأییدشده، واحدهای مهندسی، زمان‌مهر تاریخچه‌نگار، سوابق نگهداری و اقدامات اپراتور فقط پس از تأیید یکپارچه‌سازی و کاربرد موردنظر توسط تیم‌های اتوماسیون و کیفیت سایت نمایش داده می‌شوند.'],['Illustrative production, availability and downtime indicators for a management review.','شاخص‌های نمونه تولید، دسترس‌پذیری و توقف برای بررسی مدیریتی.'],['These values are fabricated solely to demonstrate the report layout.','این مقادیر صرفاً برای نمایش چیدمان گزارش ساخته شده‌اند.'],['Actual production performance must be calculated from approved source data and agreed business definitions.','عملکرد واقعی تولید باید بر پایه داده‌های منبع تأییدشده و تعاریف مورد توافق محاسبه شود.'],['Downtime categories and reason codes must be agreed with Production and Engineering before deployment.','دسته‌بندی توقف‌ها و کدهای علت باید پیش از بهره‌برداری با واحدهای تولید و مهندسی نهایی شوند.'],['Demonstration follow-up list; not a controlled CAPA system.','فهرست نمونه پیگیری؛ این بخش سامانه رسمی اقدامات اصلاحی و پیشگیرانه نیست.'],['All values below are synthetic.','تمام مقادیر زیر ساختگی هستند.'],['This demonstrator does not issue control commands or certify utility quality.','این نمونه هیچ فرمان کنترلی صادر نمی‌کند و کیفیت تأسیسات را تأیید نمی‌کند.'],['Room classes, alarm limits, sampling plans and response rules must be configured and approved by the site\'s کیفیت and Engineering teams.','طبقه‌بندی اتاق‌ها، حدود هشدار، برنامه نمونه‌برداری و قواعد واکنش باید توسط تیم‌های کیفیت و مهندسی سایت تنظیم و تأیید شوند.'],['This page is not a validated environmental monitoring system.','این صفحه سامانه معتبرسازی‌شده پایش محیطی نیست.'],['Trend visualization only. No approved operating range is implied.','صرفاً نمایش روند؛ هیچ محدوده عملیاتی تأییدشده‌ای از این نمودار برداشت نمی‌شود.'],['Only approved source systems should be connected.','فقط سامانه‌های منبع تأییدشده باید متصل شوند.'],['Integrated overview of tablet and capsule manufacturing lines.','نمای یکپارچه خطوط تولید قرص و کپسول.'],['High-level monitored production stages','مراحل اصلی تولید تحت پایش'],['Illustrative temperature trend · last 12 hours','روند نمونه دما · ۱۲ ساعت گذشته'],['Asset condition and communication','وضعیت تجهیز و ارتباط داده'],['Telemetry availability and data quality','دسترس‌پذیری داده‌های پایش و کیفیت داده'],['Illustrative electricity demand by time block','الگوی نمونه تقاضای برق در بازه‌های زمانی'],['Illustrative asset and measurement hierarchy','ساختار نمونه تجهیزات و اندازه‌گیری'],['Sample event distribution by domain','توزیع نمونه رویدادها بر اساس حوزه'],['Demo line distribution by domain','توزیع نمونه خطوط بر اساس حوزه'],['High-level status · synthetic demo values','وضعیت کلی · مقادیر شبیه‌سازی‌شده'],['Percent of synthetic demonstration plan','درصد تحقق برنامه نمایشی'],['Performance & Continuous Improvement','عملکرد و بهبود مستمر'],['Solid Dose · Production Monitoring','پایش تولید داروهای جامد'],['Liquid Manufacturing · Production Monitoring','پایش تولید داروهای مایع'],['Sterile Manufacturing · Production Monitoring','پایش تولید داروهای تزریقی استریل'],['Plant monitoring center','مرکز پایش کارخانه'],['Manufacturing area — Current demo state','حوزه تولید — وضعیت نمایشی فعلی'],['Illustrative tag key','شناسه نمونه داده پایش'],['Source data not connected','منبع داده متصل نیست'],['Demo indicator','شاخص نمایشی'],['Against demo plan','در مقایسه با برنامه نمایشی'],['Requires operational review','نیازمند بررسی عملیاتی'],['Simulated status only','صرفاً وضعیت شبیه‌سازی‌شده'],['High-level monitored production stages','مراحل اصلی تولید تحت پایش'],['Illustrative hourly buckets','بازه‌های ساعتی نمونه'],['Non-GxP demo notifications','اعلان‌های نمایشی و غیرمعتبر برای GxP'],['Synthetic event','رویداد شبیه‌سازی‌شده'],['Illustrative campus','مجموعه نمونه'],['Illustrative telemetry freshness indicator','شاخص نمونه تازگی داده‌های پایش'],['Room classes','طبقه‌بندی اتاق‌ها'],['Environmental overview','نمای کلی شرایط محیطی'],['Aseptic area','ناحیه آسپتیک'],['Change room','اتاق تعویض لباس'],['Warehouse','انبار'],['Main incomer','ورودی اصلی برق'],['Purified water','آب تصفیه‌شده'],['Clean steam','بخار تمیز'],['Compressed air','هوای فشرده'],['Chilled water','آب سرد'],['Electricity meters','کنتورهای برق'],['Cost center / area','مرکز هزینه / ناحیه'],['Missing / drift / stale','داده مفقود / انحراف / قدیمی'],['Open events','رویدادهای باز'],['Quality reference','ارجاع کیفیت'],['Engineering','مهندسی'],['Production','تولید'],['Sterile suite','ناحیه استریل'],['Environmental signal flagged','انحراف پارامتر محیطی ثبت شد'],['output trend below demo target','روند خروجی پایین‌تر از هدف نمایشی'],['Scheduled inspection reminder','یادآوری بازرسی برنامه‌ریزی‌شده'],['status requires review','وضعیت نیازمند بررسی است'],['waiting state','وضعیت انتظار'],['maintenance due','موعد نگهداری فرا رسیده'],['Utility trend review','بررسی روند تأسیسات'],['equipment availability','دسترس‌پذیری تجهیزات'],['Line performance','عملکرد خط'],['Pack line status','وضعیت خط بسته‌بندی'],['Cycle status reference','ارجاع وضعیت چرخه'],['Material handling','انتقال و جابه‌جایی مواد'],['Fluid-bed dryer','خشک‌کن بستر سیال'],['Blender','مخلوط‌کن'],['Tablet press','پرس قرص'],['Coating unit','دستگاه روکش‌زنی'],['Blister packer','دستگاه بسته‌بندی بلیستر'],['Liquid filling line','خط پرکنی مایعات'],['Liquid filler','دستگاه پرکن مایعات'],['Capper','دستگاه درب‌بند'],['Labeler','دستگاه برچسب‌زن'],['Component washer','دستگاه شست‌وشوی قطعات'],['Sterilization unit','واحد استریلیزاسیون'],['Aseptic filling line','خط پرکنی آسپتیک'],['Stoppering unit','دستگاه درپوش‌گذاری'],['Sealing equipment','تجهیزات درزبندی'],['Inspection station','ایستگاه بازرسی'],['Material handling status','وضعیت انتقال مواد'],['Equipment status','وضعیت تجهیزات'],['Inspection line status','وضعیت خط بازرسی'],['Environmental monitoring points','نقاط پایش محیطی'],['Operational events','رویدادهای عملیاتی'],['Manufacturing area','حوزه تولید'],['Current state','وضعیت فعلی'],['Data freshness','تازگی داده'],['Data quality','کیفیت داده'],['Data source','منبع داده'],['Asset ID','شناسه تجهیز'],['Asset','تجهیز'],['Priority','اولویت'],['Status','وضعیت'],['State','وضعیت'],['Normal','عادی'],['Running','در حال کار'],['Attention','نیازمند بررسی'],['Review','بررسی'],['Critical','بحرانی'],['Warning','هشدار'],['Information','اطلاع‌رسانی'],['OPEN','باز'],['ASSETS','تجهیزات'],['STAGE','مرحله'],['lines','خط تولید'],['events','رویداد'],['assets','تجهیزات'],['Across','در'],['Demo','نمایشی'],['Synthetic','شبیه‌سازی‌شده'],['Illustrative','نمونه نمایشی'],['Trend','روند'],['Shift','شیفت'],['Today','امروز'],['Yesterday','دیروز'],['Area','ناحیه'],['Zone','ناحیه'],['Source','منبع'],['Quality','کیفیت'],['Review required','نیازمند بررسی'],['Available','در دسترس'],['Stale','قدیمی'],['Reporting','در حال گزارش‌دهی'],['Healthy','سالم'],['Current','فعلی'],['Last','گذشته'],['hourly buckets','بازه‌های ساعتی'],['ALL VALUES SYNTHETIC','تمام مقادیر ساختگی هستند'],['NOT CONNECTED TO PLC / SCADA','بدون اتصال به PLC / SCADA'],['NOT FOR GMP OR PRODUCT-RELEASE DECISIONS','غیرقابل استفاده برای تصمیم‌گیری GMP یا آزادسازی محصول'],['NOT FOR GMP DECISION-MAKING','غیرقابل استفاده برای تصمیم‌گیری GMP'],['CONCEPT PROTOTYPE','نمونه مفهومی'],['CONCEPT DEMONSTRATOR','نمونه مفهومی'],['CONCEPT REPORT','گزارش نمونه مفهومی'],['NOT CONNECTED TO PLC/SCADA','بدون اتصال به PLC/SCADA'],['NO PLC/SCADA CONNECTION','بدون اتصال به PLC/SCADA'],['NOT A VALIDATED GMP RECORD','سند معتبرسازی‌شده GMP نیست'],['not connected','متصل نیست'],['Demo Campus','مجموعه آزمایشی'],['Sterile','استریل'],['Solid dose','داروهای جامد'],['Liquids','داروهای مایع'],['LIVE','نمایشی'],['VIEW','نمای'],['Plant','کارخانه'],['RUNNING','در حال کار'],['NORMAL','عادی'],['REVIEW','نیازمند بررسی'],['STAGE','مرحله'],['QUALITY','کیفیت'],['Engineering','مهندسی'],['PRODUCTION','تولید'],['DEMO','نمایشی'],['OPEN','باز'],['CLOSED','بسته']
 ];
 const wordPairs=phrases.slice().sort((a,b)=>b[0].length-a[0].length);
 const translateValue=value=>{
  let out=value;
  for(const [en,fa] of wordPairs){
   const pattern=new RegExp(en.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi');
   out=out.replace(pattern,fa);
  }
  return out;
 };
 const translateNode=node=>{if(node.nodeType===3&&node.nodeValue.trim())node.nodeValue=translateValue(node.nodeValue);};
 const translateTree=target=>{
  if(!target)return;
  const walker=document.createTreeWalker(target,NodeFilter.SHOW_TEXT);
  let node;while((node=walker.nextNode()))translateNode(node);
  if(target.querySelectorAll)target.querySelectorAll('[title],[aria-label],[placeholder]').forEach(el=>{
   ['title','aria-label','placeholder'].forEach(attr=>{const val=el.getAttribute(attr);if(val)el.setAttribute(attr,translateValue(val));});
  });
 };
 translateTree(document.body);
 const observer=new MutationObserver(records=>records.forEach(record=>{
  record.addedNodes.forEach(n=>{if(n.nodeType===3)translateNode(n);else if(n.nodeType===1)translateTree(n);});
 }));
 if(document.body)observer.observe(document.body,{childList:true,subtree:true});
})();