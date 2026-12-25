(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicQuickStart=api;})(typeof globalThis==='object'?globalThis:this,function(){
  'use strict';
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // The texts of a table {en, es} in the language of the page, which can be another one of i18n.js.
  const own=(table,lang)=>globalThis.SeismicI18n?.words?.(table,lang)??(table[lang]||table.en),labelled=(label,value)=>globalThis.SeismicI18n?.labelled?.(label,value)??label+': '+value;
  const countries={MEX:{en:'Mexico',es:'México'},CAN:{en:'Canada',es:'Canadá'},USA:{en:'United States',es:'Estados Unidos'}};
  const words={en:{
    originCoverage:'Recorded origin times UTC',inclusive:'inclusive',exclusive:'exclusive',ssnPartial:'The year 2026 is partial in this SSN snapshot (through 6 November 2026); it is not a full-year count.',
    eyebrow:'A SHORTER WAY TO YOUR ANSWER',title:'Choose what you want to do',intro:'Three direct paths through the same verified data. Start with a place, then explore the result.',
    full:'Open the complete workspace',map:'Explore the historical map',mapText:'Choose a catalogue and place. See its recorded epicentres.',statistics:'Read the descriptive statistics',statisticsText:'See counts, reported magnitudes and documented depths.',report:'Prepare a personal report',reportText:'Take your selected records, statistics and evidence with you.',
    place:'Choose your place and period',source:'Data catalogue',region:'Region',all:'Complete catalogue area · includes offshore',state:'State / province',allStates:'All subdivisions',from:'From year · UTC',to:'To year · UTC',minimum:'Minimum reported M',type:'Reported magnitude type',allTypes:'All types · summaries stay separate',unknown:'Unknown type',extra:'Adjust the period and magnitude',format:'Report format',csv:'CSV · selected records',json:'JSON · query and evidence',zip:'ZIP · records, statistics and evidence',reportFormat:'HTML report · preview and print',html:'HTML · downloadable report',
    runMap:'Show my map',runStatistics:'Show my statistics',runReport:'Prepare my report',back:'Change my task',loading:'Loading and verifying this catalogue…',working:'Applying your selection…',done:'Your selection is ready',error:'The selection could not be prepared. Check your criteria and try again.',retry:'Try again',coverage:'Available coverage',footprint:'The country is the land under the epicentre, with approximate borders. Earthquakes at sea have no country: choose “Outside land” or the complete area.',counted:'The number beside each option counts its records in the whole catalogue.',none:'No source records match these criteria. Choose another place or period.',rows:'selected source records',group:'Catalogue / exact reported type',mean:'Mean reported M',median:'Median reported M',range:'Observed M range',sd:'Sample SD',depth:'Mean documented depth',known:'documented km values',sample:'valid magnitudes',year:'UTC year',annual:'Annual selected records',annualNote:'A zero is zero selected source rows, not proof of no earthquakes. These counts are not rates.',limits:'These are archived source records, not a forecast or a complete history. Different catalogue and magnitude types are not pooled into one magnitude summary.',output:'Your report is ready to open or download',export:'Download my file',zipShort:'ZIP · statistics and evidence, without the records, which are more than {n}',magType:'Magnitude type',openReport:'Open report preview',exportHelp:'The HTML report can be printed or saved as PDF using the browser print dialog. CSV, JSON and ZIP retain the selected data and evidence.',fullNote:'The complete workspace uses the same applied selection and adds the full set of controls.',typeNote:'Magnitude values retain their reported type. Unknown types form a separate numerical group.',applied:'Applied selection',editNote:'Changes above apply when you press the action button again.',
    older:'The four of North America',large:'Large catalogues · downloaded when you choose them',outside:'Outside land · at sea or without a country',border:'On a border between countries',notReported:'Not reported',noTypes:'This catalogue does not give it',records:'records',everyMagnitude:'all magnitudes',
    hidden:'{n} records of other types, such as quarry blasts, are hidden and left out of these counts. Explore can show them.',without:'{n} records have no magnitude and stay out with this minimum. To include them, write {min}.',moreTypes:'Another {n} magnitude types, with {records} records',distribution:'Distribution of the reported magnitudes',
    download:'Download of the catalogue',downloading:'Downloading {label}…',bytes:'{loaded} of {total} MB',cancel:'Cancel',cancelled:'Download cancelled. You are still with {label}.',failed:'{label} could not be loaded: {reason}',
    badYears:'Write years between {from} and {to}, the first not after the last.',badMagnitude:'Write a minimum magnitude between {min} and 10.',exporting:'Preparing your file…',saved:'File downloaded.',
    magnitudesEyebrow:'REPORTED MAGNITUDES',magnitudesTitle:'What does this selection contain?',activityEyebrow:'RECORDED ACTIVITY'
  },es:{
    originCoverage:'Horas de origen registradas UTC',inclusive:'incluido',exclusive:'excluido',ssnPartial:'El año 2026 es parcial en esta instantánea del SSN (hasta el 6 de noviembre de 2026); no es un conteo de año completo.',
    eyebrow:'UN CAMINO MÁS CORTO A TU CONSULTA',title:'Elige qué quieres hacer',intro:'Tres accesos directos a los mismos datos verificados. Empieza por un lugar y explora el resultado.',
    full:'Abrir el espacio de trabajo completo',map:'Explorar el mapa histórico',mapText:'Elige catálogo y lugar. Consulta sus epicentros registrados.',statistics:'Leer estadísticos descriptivos',statisticsText:'Consulta conteos, magnitudes reportadas y profundidades documentadas.',report:'Preparar un reporte personalizado',reportText:'Llévate tus registros seleccionados, estadísticos y evidencia.',
    place:'Elige el lugar y el periodo',source:'Catálogo de datos',region:'Región',all:'Área completa del catálogo · incluye mar',state:'Estado / provincia',allStates:'Todas las subdivisiones',from:'Desde el año · UTC',to:'Hasta el año · UTC',minimum:'Mínima M reportada',type:'Tipo de magnitud reportado',allTypes:'Todos los tipos · resúmenes separados',unknown:'Tipo desconocido',extra:'Ajustar periodo y magnitud',format:'Formato del reporte',csv:'CSV · registros seleccionados',json:'JSON · consulta y evidencia',zip:'ZIP · registros, estadísticos y evidencia',reportFormat:'Informe HTML · vista previa e impresión',html:'HTML · informe descargable',
    runMap:'Mostrar mi mapa',runStatistics:'Mostrar mis estadísticos',runReport:'Preparar mi reporte',back:'Cambiar de tarea',loading:'Cargando y verificando este catálogo…',working:'Aplicando tu selección…',done:'Tu selección está lista',error:'No se pudo preparar la selección. Revisa los criterios e inténtalo de nuevo.',retry:'Reintentar',coverage:'Cobertura disponible',footprint:'El país es el terreno bajo el epicentro, con límites aproximados. Los sismos en el mar no tienen país: elige «Fuera de tierra» o el área completa.',counted:'El número junto a cada opción cuenta sus registros en todo el catálogo.',none:'Ningún registro coincide con estos criterios. Elige otro lugar o periodo.',rows:'registros de origen seleccionados',group:'Catálogo / tipo reportado exacto',mean:'Media de M reportada',median:'Mediana de M reportada',range:'Rango de M observado',sd:'Desviación estándar muestral',depth:'Profundidad documentada media',known:'valores documentados en km',sample:'magnitudes válidas',year:'Año UTC',annual:'Registros seleccionados por año',annualNote:'Un cero significa cero registros seleccionados, no ausencia demostrada de sismos. Estos conteos no son tasas.',limits:'Son registros conservados, no un pronóstico ni una historia completa. Los catálogos y tipos de magnitud distintos no se promedian juntos.',output:'Tu reporte está listo para abrir o descargar',export:'Descargar mi archivo',zipShort:'ZIP · estadísticos y evidencia, sin los registros, que son más de {n}',magType:'Tipo de magnitud',openReport:'Abrir vista previa del informe',exportHelp:'El informe HTML permite imprimir o guardar como PDF desde el diálogo de impresión del navegador. CSV, JSON y ZIP conservan los datos seleccionados y su evidencia.',fullNote:'El espacio completo usa la misma selección aplicada y añade todos los controles.',typeNote:'Las magnitudes conservan el tipo reportado. Los tipos desconocidos forman un grupo numérico separado.',applied:'Selección aplicada',editNote:'Los cambios de arriba se aplican al volver a pulsar el botón de acción.',
    older:'Los cuatro de Norteamérica',large:'Catálogos grandes · se descargan al elegirlos',outside:'Fuera de tierra · en el mar o sin país',border:'En un límite entre países',notReported:'No reportado',noTypes:'Este catálogo no lo da',records:'registros',everyMagnitude:'todas las magnitudes',
    hidden:'Quedan ocultos, y fuera de estos conteos, {n} registros de otros tipos, como voladuras de cantera. Explorar puede mostrarlos.',without:'{n} registros no tienen magnitud y quedan fuera con esta mínima. Para incluirlos, escribe {min}.',moreTypes:'Otros {n} tipos de magnitud, con {records} registros',distribution:'Distribución de las magnitudes reportadas',
    download:'Descarga del catálogo',downloading:'Descargando {label}…',bytes:'{loaded} de {total} MB',cancel:'Cancelar',cancelled:'Descarga cancelada. Sigues con {label}.',failed:'No se pudo cargar {label}: {reason}',
    badYears:'Escribe años entre {from} y {to}, el primero no posterior al último.',badMagnitude:'Escribe una magnitud mínima entre {min} y 10.',exporting:'Preparando tu archivo…',saved:'Archivo descargado.',
    magnitudesEyebrow:'MAGNITUDES REPORTADAS',magnitudesTitle:'¿Qué contiene esta selección?',activityEyebrow:'ACTIVIDAD REGISTRADA'
  }};
  function language(options){return options.getLanguage?.()||'en';}
  function catalogLabel(c,lang){return c?.label&&own(c.label,lang)||c?.id||'';}
  function coverageBoundaryText(catalog,lang='en'){
    const c=catalog?.coverage_period,t=own(words,lang);if(!c?.start_utc)return '';
    const end=c.end_exclusive_utc||c.end_inclusive_utc;if(!end)return '';
    return `${t.originCoverage}: ${c.start_utc} (${t.inclusive}) → ${end} (${c.end_exclusive_utc?t.exclusive:t.inclusive})`;
  }
  function regionOptions(data,country){
    if(!data||!country||!(data.tally||Array.isArray(data.events)))return [];
    const counts=data.tally?data.tally({country}).states:new Map();if(!data.tally)for(const row of data.events)if(row.country_id===country&&typeof row.admin1_id==='string')counts.set(row.admin1_id,(counts.get(row.admin1_id)||0)+1);
    return (data.admin1?.regions||[]).filter(r=>r.country_id===country&&(counts.get(r.id)||0)>0).map(r=>({...r,record_count:counts.get(r.id)}));
  }
  // `offered` are the countries that the catalogue has. Without them, the three of North America.
  function validateSelection(selection,catalog,offered=Object.keys(countries)){
    if(!catalog||selection.catalog!==catalog.id)throw Error('QUICK_CATALOG');
    if(!['map','statistics','report'].includes(selection.action))throw Error('QUICK_ACTION');
    if(selection.country!==''&&!offered.includes(selection.country))throw Error('QUICK_COUNTRY');
    if(selection.admin1&&!selection.country)throw Error('QUICK_ADMIN1');
    if(!Number.isInteger(selection.yearFrom)||!Number.isInteger(selection.yearTo)||selection.yearFrom>selection.yearTo||selection.yearFrom<catalog.years[0]||selection.yearTo>catalog.years[1])throw Error('QUICK_YEARS');
    if(typeof selection.magMin!=='number'||!Number.isFinite(selection.magMin)||selection.magMin<catalog.minimum_magnitude||selection.magMin>10)throw Error('QUICK_MAGNITUDE');
    if(typeof selection.magType!=='string')throw Error('QUICK_TYPE');
    return {...selection};
  }
  const icons={map:'<path d="m3 5 6-2 6 2 6-2v16l-6 2-6-2-6 2Z"/><path d="M9 3v16m6-14v16"/><circle cx="15" cy="9" r="2"/>',statistics:'<path d="M4 3v17h17M8 15V9m5 6V5m5 10v-7"/>',report:'<path d="M5 3h9l5 5v13H5Z"/><path d="M14 3v6h5M8 12h8m-8 4h8"/>'};
  function fill(text,values){return text.replace(/\{(\w+)\}/g,(_,key)=>values[key]??'');}
  // Records of each country and of each type of magnitude in a whole catalogue: the menus offer what it has. A large one counts from its columns.
  function tallyOf(data){
    if(data.tally)return data.tally({});
    const countries=new Map(),types=new Map(),add=(counts,id)=>counts.set(id,(counts.get(id)||0)+1);
    for(const row of data.events){add(countries,row.country_id);add(types,row.magType||'__missing__');}
    return {total:data.events.length,countries,types};
  }
  function mount(element,options={}){
    // `before` is the last complete view while another catalogue is on its way: a download that is stopped or fails goes back to it.
    let action='',data=null,offer=null,before=null,busy='',result=null,disposed=false,request=0,format='report',draft=null,stop=null,received=null,failed='',kept='',wrong='';
    const nothing=()=>'';let message=nothing,exported=nothing;
    const t=()=>own(words,lang()),lang=()=>language(options),q=s=>element.querySelector(s),catalogs=()=>options.getCatalogs?.()||[];
    const n=(v,places=2)=>typeof v==='number'&&Number.isFinite(v)?v.toLocaleString(lang(),{maximumFractionDigits:places}):'—';
    const nameOf=id=>catalogLabel(catalogs().find(c=>c.id===id)||{id},lang());
    const typeName=type=>type&&type!=='__missing__'?type:data?.large?t().notReported:t().unknown;
    const placeName=(id,label)=>label&&(globalThis.SeismicI18n?.nameOf?.(id,label.en,label.es,lang())??(label[lang()]||label.en));
    const countryName=id=>id==='outside'?t().outside:id==='boundary'?t().border:placeName(id,countries[id]||data.countries?.find(c=>c.id===id)?.label)||options.countryName?.(id)||id;
    const everyMagnitude=f=>data?.large&&f.magMin<=data.catalog.minimum_magnitude;
    const option=(value,text,chosen)=>`<option value="${esc(value)}"${value===chosen?' selected':''}>${esc(text)}</option>`;
    function defaults(c){return {catalog:c.id,country:'',admin1:'',yearFrom:c.years[0],yearTo:c.years[1],magMin:c.minimum_magnitude,magType:'',action};}
    // An empty box is not a zero.
    const numberIn=id=>{const text=String(q(id).value??'').trim();return text===''?NaN:Number(text);},shownNumber=v=>Number.isFinite(v)?v:'';
    function read(){return {catalog:q('#quickCatalog').value,country:q('#quickRegion').value,admin1:q('#quickAdmin1').value,yearFrom:numberIn('#quickFrom'),yearTo:numberIn('#quickTo'),magMin:numberIn('#quickMagMin'),magType:q('#quickMagType').value,action};}
    // A message is kept as a function, so it changes with the language. A form that changed while a file is written waits for it, and says so.
    // `wrong` is the box with a mistake, or 'all' when something else failed.
    function say(text){message=text;const status=q('.quick-status');if(!status)return;status.textContent=text()||(busy==='export'&&!result?t().exporting:'');status.classList?.toggle?.('is-error',Boolean(wrong||failed));for(const id of ['#quickFrom','#quickTo','#quickMagMin']){const box=q(id);if(id===wrong)box?.setAttribute?.('aria-invalid','true');else box?.removeAttribute?.('aria-invalid');}}
    function sayExported(text){exported=text;if(q('.quick-export-status'))q('.quick-export-status').textContent=text();}
    // Of a large catalogue with many types of magnitude, those with fewer records wait behind a button.
    function folded(items,records){
      if(!data?.large||items.length<9)return items.join('');
      const rest=records.slice(6);
      return items.slice(0,6).join('')+`<details class="quick-more-types"><summary>${fill(t().moreTypes,{n:n(rest.length,0),records:n(rest.reduce((sum,v)=>sum+v,0),0)})}</summary>${items.slice(6).join('')}</details>`;
    }
    function summaryMarkup(summary){
      if(!summary)return '';
      const pairs=summary.groups.map((g,i)=>[g,result.distributions[i]]);if(data?.large)pairs.sort(([a],[b])=>b.n-a.n);
      const records=pairs.map(([g])=>g.n);
      const groups=folded(pairs.map(([g])=>`<article class="quick-group"><div class="quick-group-heading"><h4>${esc(nameOf(g.catalog_id))}</h4><span>${esc(labelled(t().magType,typeName(g.mag_type)))}</span></div><p class="quick-group-sample">${n(g.magnitude.n,0)} ${t().sample}</p><dl class="quick-metrics"><div><dt>${t().mean}</dt><dd>${n(g.magnitude.mean,3)}</dd></div><div><dt>${t().median}</dt><dd>${n(g.magnitude.median,3)}</dd></div><div><dt>${t().range}</dt><dd>${n(g.magnitude.min)} – ${n(g.magnitude.max)}</dd></div><div><dt>${t().sd}</dt><dd>${n(g.magnitude.sample_sd,3)}</dd></div><div class="quick-depth"><dt>${t().depth}</dt><dd>${n(g.depth_km.mean,2)} <small>km</small></dd><span>${n(g.depth_km.n,0)} ${t().known}</span></div></dl></article>`),records);
      const charts=folded(pairs.map(([,d])=>`<div class="quick-distribution-group"><p>${esc(typeName(d.mag_type))}</p><svg viewBox="0 0 720 310" role="img" aria-label="${esc(t().distribution+' · '+typeName(d.mag_type))}">${d.svg}</svg></div>`),records);
      const annual=summary.annual_counts||[];
      const max=Math.max(1,...annual.map(v=>v.record_count));
      // The count above each bar needs few years, and in a large catalogue also numbers that fit in the width of the bar.
      const counted=annual.length<=12&&!(data?.large&&n(max,0).length*9.6>640/annual.length);
      const bars=annual.map((v,i)=>`<rect x="${50+i*640/Math.max(1,annual.length)}" y="${210-v.record_count/max*160}" width="${Math.max(1,640/Math.max(1,annual.length)-2)}" height="${v.record_count/max*160}" fill="var(--green)"><title>${esc(v.year)}: ${n(v.record_count,0)}</title></rect>${counted?`<text class="quick-bar-count" x="${50+(i+.5)*640/annual.length}" y="${200-v.record_count/max*160}" text-anchor="middle">${n(v.record_count,0)}</text>`:''}`).join('');
      const labelYears=annual.length<=12?annual:[annual[0],annual[Math.floor(annual.length/2)],annual[annual.length-1]];
      const labels=annual.length?labelYears.filter((v,i,a)=>a.findIndex(x=>x.year===v.year)===i).map(v=>{const i=annual.indexOf(v);return `<text x="${50+(i+.5)*640/annual.length}" y="236" text-anchor="middle">${esc(v.year)}</text>`;}).join(''):'';
      const partial=data?.catalog.id==='ssn-mx-historical'&&result?.selection.yearFrom<=2026&&result?.selection.yearTo>=2026?t().ssnPartial:'';
      return `<p class="quick-type-note">${t().typeNote}</p><div class="quick-statistics-layout${pairs.length===1?' quick-statistics-single':''}"><div class="quick-summary-groups">${groups}</div><div class="quick-chart-pair"><article class="quick-distribution"><p class="eyebrow">01 · ${t().magnitudesEyebrow}</p><h4>${t().magnitudesTitle}</h4>${charts}<p class="quick-type-note">${t().typeNote}</p></article><article class="quick-annual"><p class="eyebrow">02 · ${t().activityEyebrow}</p><h4>${t().annual}</h4><svg viewBox="0 0 720 270" role="img" aria-label="${t().annual}"><line x1="50" y1="210" x2="690" y2="210" stroke="var(--line)"/><text x="42" y="214" text-anchor="end">0</text><text x="42" y="54" text-anchor="end">${n(max,0)}</text>${bars}${labels}<text x="370" y="263" text-anchor="middle">${t().year}</text></svg><p>${t().annualNote}${partial?' '+partial:''}</p></article></div></div>`;
    }
    // Every step writes the markup again, so the keyboard goes back to the control where it was, or to the catalogue when that one is gone.
    // A button that cannot be used while it works loses the keyboard: `kept` remembers it.
    function focused(){
      const page=element.ownerDocument,node=page?.activeElement;if(!node||node===page.body)return kept;if(!element.contains(node))return '';
      const own=[...node.attributes].find(a=>a.name.startsWith('data-quick'));
      return node.id?'#'+node.id:own?`[${own.name}="${own.value}"]`:node.type==='submit'?'.quick-form [type="submit"]':'';
    }
    function render(preserveForm=true){
      const mapChildren=[...q('#quickMapMount')?.childNodes||[]],focus=focused(),open=q('.quick-extra')?.open?'open':'';
      if(preserveForm&&data&&q('#quickCatalog'))draft=read();
      const waiting=busy==='load',catalog=data?.catalog||catalogs().find(c=>c.id===draft?.catalog)||catalogs()[0],f=draft|| (catalog?defaults(catalog):null);
      const item=c=>option(c.id,catalogLabel(c,lang())+(options.sizeNote?.(c)||''),f?.catalog),older=catalogs().filter(c=>!c.large).map(item).join(''),large=catalogs().filter(c=>c.large).map(item).join('');
      const selected=action?`<div class="quick-step-heading"><div><p class="eyebrow">02 · ${t().place}</p><h3>${t()[action]}</h3></div><button type="button" data-quick-back>${t().back}</button></div>`:'';
      const years=`type="number" step="1" min="${catalog?.years[0]??1900}" max="${catalog?.years[1]??2026}" required ${waiting?'disabled':''}`;
      element.innerHTML=`<div class="quick-heading"><div><p class="eyebrow">${t().eyebrow}</p><h2>${t().title}</h2><p>${t().intro}</p></div><button type="button" class="quick-full" data-quick-full>${t().full} →</button></div><div class="quick-choices" ${action?'hidden':''}>${['map','statistics','report'].map((key,i)=>`<button type="button" data-quick-action="${key}" class="quick-choice"><span class="quick-choice-top"><span class="quick-step">0${i+1}</span><svg viewBox="0 0 24 24" aria-hidden="true">${icons[key]}</svg></span><strong>${t()[key]}</strong><span>${t()[key+'Text']}</span><span class="quick-choice-arrow" aria-hidden="true">→</span></button>`).join('')}</div><div class="quick-work" ${action?'':'hidden'}>${selected}<form class="quick-form" novalidate><div class="quick-core-fields"><label>${t().source}<select id="quickCatalog">${large?`<optgroup label="${t().older}">${older}</optgroup><optgroup label="${t().large}">${large}</optgroup>`:older}</select></label><label>${t().region}<select id="quickRegion" ${waiting?'disabled':''}>${option('',t().all,f?.country)}</select></label><label id="quickAdmin1Label" hidden>${t().state}<select id="quickAdmin1" ${waiting?'disabled':''}><option value="">${t().allStates}</option></select></label></div><div class="quick-download" ${received?'':'hidden'}><progress max="1"></progress><span></span><button type="button" data-quick-cancel>${t().cancel}</button></div><p id="quickCoverage" class="quick-coverage"></p><p id="quickCriteriaPreview" class="quick-criteria-preview"></p><p id="quickNote" class="quick-note" hidden></p><details class="quick-extra" ${open}><summary>${t().extra}</summary><div class="quick-extra-fields"><label>${t().from}<input id="quickFrom" ${years} value="${esc(shownNumber(f?.yearFrom))}"></label><label>${t().to}<input id="quickTo" ${years} value="${esc(shownNumber(f?.yearTo))}"></label><label>${t().minimum}<input id="quickMagMin" type="number" min="${catalog?.minimum_magnitude??3.5}" max="10" step="any" value="${esc(shownNumber(f?.magMin??3.5))}" required ${waiting?'disabled':''}></label><label>${t().type}<select id="quickMagType" ${waiting?'disabled':''}><option value="">${t().allTypes}</option></select></label></div></details><label class="quick-format" ${action==='report'?'':'hidden'}>${t().format}<select id="quickFormat">${['report','csv','json','zip','html'].map(k=>option(k,k==='zip'&&data?.large&&(result?.count??0)>options.packageRows?fill(t().zipShort,{n:n(options.packageRows,0)}):t()[k==='report'?'reportFormat':k],format)).join('')}</select></label><div class="quick-submit-row"><p>${t().footprint} ${t().counted}</p><button type="submit" class="primary" ${busy||!data?'disabled':''}>${t()[action==='map'?'runMap':action==='statistics'?'runStatistics':'runReport']} <span aria-hidden="true">↗</span></button></div><div class="quick-status-row"><p class="quick-status" role="status" aria-live="polite"></p><button type="button" data-quick-retry ${failed?'':'hidden'}>${t().retry}</button></div><p class="quick-edit-note">${t().editNote}</p></form><div class="quick-answer" ${result?'':'hidden'}><div class="quick-answer-heading"><div><p class="eyebrow">${t().applied}</p><h3>${n(result?.count||0,0)} <span>${t().rows}</span></h3></div><span class="quick-ready">✓ ${t().done}</span></div><p class="quick-selection-label">${esc(result?.selectionLabel||'')}</p><p class="quick-empty" ${result?.count===0?'':'hidden'}>${t().none}</p><div id="quickMapMount" ${result?.selection.action==='map'?'':'hidden'}></div><div class="quick-statistics" ${result?.selection.action==='statistics'?'':'hidden'}>${result?.selection.action==='statistics'?summaryMarkup(result.summary):''}</div><div class="quick-report" ${result?.selection.action==='report'?'':'hidden'}><svg viewBox="0 0 24 24" aria-hidden="true">${icons.report}</svg><div><h4>${t().output}</h4><p>${t().exportHelp}</p><button type="button" class="primary" data-quick-export ${busy?'disabled':''}>${format==='report'?t().openReport:t().export} ↗</button><p class="quick-export-status" role="status"></p></div></div><p class="quick-result-limit">${t().limits}</p><button type="button" data-quick-full class="quick-result-full">${t().full} →</button><p class="quick-full-note">${t().fullNote}</p></div></div>`;
      populateDependent(f||{});showReceived();say(message);sayExported(exported);
      for(const child of mapChildren)q('#quickMapMount').append(child);
      if(focus)(q(focus)?.offsetParent?q(focus):q('#quickCatalog'))?.focus?.({preventScroll:true});
      if(!busy)kept='';
    }
    function showReceived(){
      if(!received)return;const [loaded,total]=received,box=q('.quick-download');if(!box)return;
      box.hidden=false;box.querySelector('progress').value=loaded/total;box.querySelector('progress').setAttribute('aria-label',t().download);
      box.querySelector('span').textContent=fill(t().bytes,{loaded:n(loaded/1e6,1),total:n(total/1e6,1)});
    }
    function updateCriteriaPreview(filters){
      const target=q('#quickCriteriaPreview'),note=q('#quickNote');if(!target||!data)return;
      target.textContent=`${filters.yearFrom}–${filters.yearTo} UTC · ${everyMagnitude(filters)?t().everyMagnitude:'M ≥ '+n(filters.magMin)} · ${filters.magType?typeName(filters.magType):t().allTypes}`;
      const {catalog}=data,hidden=catalog.large?catalog.event_count-offer.total:0,without=everyMagnitude(filters)?0:offer.without||0;
      note.textContent=[hidden&&fill(t().hidden,{n:n(hidden,0)}),without&&fill(t().without,{n:n(without,0),min:n(catalog.minimum_magnitude)})].filter(Boolean).join(' ');note.hidden=!note.textContent;
    }
    function invalidateDraftResult(){result=null;wrong='';const answer=q('.quick-answer');if(answer)answer.hidden=true;exported=nothing;say(nothing);}
    function populateDependent(filters){
      if(!data)return;
      const f=filters||draft||defaults(data.catalog),name=r=>placeName(r.id,r.label)||r.name||r.id,byName=(a,b)=>a.localeCompare(b,lang()),counted=(text,records)=>text+' · '+n(records,0);
      const first=['MEX','USA','CAN','outside','boundary'],place=id=>first.includes(id)?first.indexOf(id):first.length;
      q('#quickRegion').innerHTML=option('',t().all,f.country)+[...offer.countries.keys()].sort((a,b)=>place(a)-place(b)||byName(countryName(a),countryName(b))).map(id=>option(id,counted(countryName(id),offer.countries.get(id)),f.country)).join('');
      const states=regionOptions(data,f.country).sort((a,b)=>byName(name(a),name(b)));
      q('#quickAdmin1').innerHTML=option('',t().allStates,f.admin1)+states.map(r=>option(r.id,counted(name(r),r.record_count),f.admin1)).join('');
      q('#quickAdmin1Label').hidden=!states.length;
      const types=[...offer.types.keys()].sort();
      q('#quickMagType').innerHTML=option('',types.length?t().allTypes:t().noTypes,f.magType)+types.map(type=>option(type,counted(typeName(type),offer.types.get(type)),f.magType)).join('');
      q('#quickMagType').disabled=!types.length;
      const c=data.catalog,exactCoverage=coverageBoundaryText(c,lang());
      q('#quickCoverage').textContent=`${t().coverage}: ${c.years[0]}–${c.years[1]} · ${c.large?`${options.magnitudes?.(c)||'M ≥ '+n(c.minimum_magnitude)} · ${n(c.event_count,0)} ${t().records}`:`M ≥ ${n(c.minimum_magnitude)} · ${n(offer.total,0)} ${t().rows}`}${exactCoverage?' · '+exactCoverage:''}`;
      updateCriteriaPreview(f);
    }
    async function load(catalogId,reset){
      const own=++request,control=new AbortController(),current=()=>!disposed&&own===request;
      stop?.abort();stop=control;busy='load';received=null;failed='';message=()=>t().loading;render();
      try{
        // A stop counts at once, also when the file is here and only the borders are missing.
        const stopped=new Promise((_,no)=>{control.signal.onabort=()=>no(new DOMException('Stopped','AbortError'));});
        const loaded=await Promise.race([stopped,options.loadData(catalogId,{signal:control.signal,onProgress(...sizes){if(!current())return;if(!received)say(()=>fill(t().downloading,{label:nameOf(catalogId)}));received=sizes;showReceived();}})]);
        if(!current())return;
        data=loaded;offer=tallyOf(loaded);if(reset||!draft)draft=defaults(data.catalog);message=nothing;
      }catch(problem){
        if(!current())return;
        // Stopped before there was any view to go back to: the first catalogue opens.
        if(problem.name==='AbortError'&&!before)return choose(catalogs()[0].id);
        if(before)({data,offer,draft,result}=before);
        if(problem.name==='AbortError')message=()=>fill(t().cancelled,{label:nameOf(draft.catalog)});
        else{failed=catalogId;message=()=>fill(t().failed,{label:nameOf(catalogId),reason:options.failureText?.(problem)||problem.message});}
      }
      busy='';received=stop=before=null;render(false);
      // The map belongs to the main program, which can have another selection by now.
      if(result?.selection.action==='map'&&element.offsetParent)return result.relabel?.()?options.showMap?.(q('#quickMapMount')):run(result.selection);
    }
    // Another catalogue: the last choice wins, and the view that was complete waits until the new one is here.
    function choose(catalogId){
      if(before?.data.catalog.id===catalogId)return stop.abort();
      if(data)before={data,offer,draft:{...read(),catalog:data.catalog.id},result};
      data=null;result=null;exported=nothing;draft=defaults(catalogs().find(c=>c.id===catalogId));
      return load(catalogId,true);
    }
    const mistakes={QUICK_YEARS:c=>fill(t().badYears,{from:c.years[0],to:c.years[1]}),QUICK_MAGNITUDE:c=>fill(t().badMagnitude,{min:n(c.minimum_magnitude)})};
    // The box to correct, open and with the keyboard in it.
    function mistaken(name,f,c){
      const year=v=>Number.isInteger(v)&&v>=c.years[0]&&v<=c.years[1];
      wrong=name==='QUICK_MAGNITUDE'?'#quickMagMin':name==='QUICK_YEARS'?(year(f.yearFrom)?'#quickTo':'#quickFrom'):'all';
      if(wrong==='all')return;const extra=q('.quick-extra');if(extra)extra.open=true;q(wrong)?.focus?.();
    }
    // `asked`: with its button, and not again after a change of language.
    async function run(selection,asked=false){
      if(busy||!data)return;
      let criteria;const {catalog}=data;wrong='';
      try{criteria=validateSelection(selection||read(),catalog,[...offer.countries.keys()]);}catch(problem){mistaken(problem.message,selection||read(),catalog);say(()=>mistakes[problem.message]?.(catalog)||t().error);return;}
      const own=++request;busy='run';failed='';exported=nothing;kept=focused();say(()=>t().working);
      q('.quick-form button[type="submit"]').disabled=true;
      // A large catalogue takes a moment, so the message is painted first.
      if(data.large)await new Promise(resolve=>setTimeout(resolve,40));
      try{
        const answer=await options.applySelection(criteria);if(disposed||own!==request)return;
        result={...answer,selection:{...criteria}};busy='';message=()=>result?.count?labelled(t().done,`${n(result.count,0)} ${t().rows}`):t().none;render();
        // The answer is below the form: in a low window nothing would seem to happen.
        if(asked)q('.quick-answer')?.scrollIntoView?.({block:'start'});
        if(criteria.action==='map')await options.showMap?.(q('#quickMapMount'));
      }catch(_){if(!disposed&&own===request){busy='';wrong='all';message=()=>t().error;render();}}
    }
    async function save(){
      kept=focused();busy='export';render();sayExported(()=>t().exporting);
      try{const told=await options.onExport?.(format,{...result.selection},text=>text&&sayExported(()=>text));sayExported(()=>told||(format==='report'?'':t().saved));}
      catch(_){sayExported(()=>t().error);}
      if(busy==='export'){busy='';render();}
    }
    // Between the tasks the last answer goes away, but not what is told of a download: it goes on meanwhile.
    function clear(){result=null;wrong='';if(before)before.result=null;if(busy!=='load'&&!failed)message=nothing;}
    async function click(event){
      const button=event.target.closest('button');if(!button||!element.contains(button))return;
      const task=button.dataset.quickAction;
      if(task){action=task;clear();render();q('#quickCatalog').focus?.({preventScroll:true});if(!data&&!busy&&catalogs().length)await load(draft?.catalog||catalogs()[0].id,false);}
      else if(button.hasAttribute('data-quick-back')){const last=action;action='';failed='';clear();render();q(`[data-quick-action="${last}"]`)?.focus?.({preventScroll:true});}
      else if(button.hasAttribute('data-quick-cancel'))stop?.abort();
      else if(button.hasAttribute('data-quick-retry'))await choose(failed);
      else if(button.hasAttribute('data-quick-full'))try{await options.openFull?.(result?.selection.action||action||'map',result?.selection||null);}catch(_){say(()=>t().error);}
      else if(button.hasAttribute('data-quick-export')&&result&&!busy)await save();
    }
    async function change(event){
      if(event.target.id==='quickCatalog')await choose(event.target.value);
      else if(event.target.id==='quickRegion'){draft=read();draft.admin1='';populateDependent(draft);invalidateDraftResult();}
      else if(event.target.id==='quickFormat'){format=event.target.value;exported=nothing;render();}
      else if(['quickAdmin1','quickFrom','quickTo','quickMagMin','quickMagType'].includes(event.target.id)){draft=read();invalidateDraftResult();updateCriteriaPreview(draft);}
    }
    function submit(event){if(event.target.matches('.quick-form')){event.preventDefault();draft=read();run(draft,true);}}
    element.addEventListener('click',click);element.addEventListener('change',change);element.addEventListener('submit',submit);render();
    return {async restore(selection){
      action=selection.action;result=null;draft={...selection};data=before=null;await load(selection.catalog,false);
      if(!data)throw Error('QUICK_RESTORE');draft={...selection};render(false);await run(selection);
      if(!result)throw Error('QUICK_RESTORE');return result;
    },activate(){
      if(result&&!busy&&(result.selection.action==='map'||result.stale))return run(result.selection);
      if(action&&!data&&!busy&&!failed&&catalogs().length)return load(draft?.catalog||catalogs()[0].id,false);
      render();return Promise.resolve(result);
    },refreshLanguage(){
      if(busy!=='export')exported=nothing;
      render();if(result?.selection.action==='map')options.showMap?.(q('#quickMapMount'));
      // The main program writes the words of its selection after this call. When it has another one, this view applies its own again, now or on coming back.
      Promise.resolve().then(()=>{
        if(disposed||!result)return;const label=result.relabel?.();result.stale=!label;
        if(label)q('.quick-selection-label').textContent=result.selectionLabel=label;else if(element.offsetParent)run(result.selection);
      });
    },refreshAppearance(){if(result?.selection.action==='statistics')render();},
    dispose(){disposed=true;request++;stop?.abort();element.removeEventListener('click',click);element.removeEventListener('change',change);element.removeEventListener('submit',submit);element.innerHTML='';},getResult:()=>result,getMapMount:()=>q('#quickMapMount')};
  }

  const faqs={en:[
    ['Where should I start?','Use Simple view for a map, descriptive statistics or a report: choose a catalogue and a place, then press the main button. Explore has all the filters, and its menus open any of the nine catalogues. Large catalogues is the place to search by days, draw an area and see known sequences.'],
    ['Does the map show live earthquakes?','No. It shows pinned, archived snapshots. Each catalogue has its own observed coverage and acquisition history. Changing the display does not update the source records.'],
    ['Which catalogues does the observatory have?','Nine, all chosen in the same menus: two packages of the USGS (North America and the Mexico region), the historical Canadian package of NRCan, the Mexican one of SSN/UNAM, ComCat worldwide (USGS), three of southern California (SCEDC) and New Zealand (GeoNet). Several can also be seen together. Several contain the same earthquakes, so they are not independent validations of one another.'],
    ['Does “historical Top 10” mean the ten strongest earthquakes ever?','It means up to ten largest reported magnitudes in the chosen archived catalogue, period, region and magnitude type. The list opens with every type, without converting them. You can choose the four catalogues of North America together or any one of the nine. There is no joint list of the nine, because it would repeat the same earthquake with several magnitudes. Coverage is limited: a missing event or an empty result does not establish that no earthquake occurred.'],
    ['Why is a large offshore earthquake absent from a state selection?','The country and the state are those of the land under the epicentre, with approximate borders. An earthquake at sea has neither, and is not assigned to the nearest one. To see it, choose the option outside land in the menu of countries, or the complete area of the catalogue.'],
    ['Can I compare magnitudes from all catalogues as one scale?','No magnitude conversion or cross-agency event reconciliation is performed. Reported types remain literal and magnitude summaries are separated by catalogue and exact type. Unknown types stay unknown, and two catalogues of southern California do not give the type. Compare countries uses one catalogue at a time: USGS North America 2020–2025 or world ComCat 1980–2025. In Large catalogues, the charts count all the magnitudes of one catalogue together, whatever their type.'],
    ['Does historical proximity estimate seismic risk?','No. Nearby archived large-magnitude records describe observed spatial proximity under explicit criteria. They do not establish independent repeating ruptures, recurrence probabilities, ground-motion hazard, exposure or expected loss. The large catalogues are consulted one at a time.'],
    ['How do I keep a result?','Download CSV records, JSON query evidence or a ZIP package. Above 500,000 records the ZIP leaves them out: download them as CSV. The HTML report provides a preview with the same selected data and can be printed or saved as PDF with the browser print dialog. Input hashes and criteria support reproducibility.'],
    ['Is SQL or Docker running on a server?','No. Published data files load from GitHub Pages. Optional SQL runs through SQLite/WebAssembly in the browser session. The deployed application has no Docker or SQL backend. SQL accepts selections of up to 2,000,000 rows on a computer and 500,000 on a phone.'],
    ['Why can counts differ between maps and sources?','Catalogues differ in geography, period, minimum magnitude and available fields. Map panning changes visibility; query filters define the selected records and exports. New Zealand starts without quarry blasts and other unusual types, which Explore can show. Explore has two joint views: the four catalogues of North America, with which the page opens, and all nine, loaded when you ask for them (66 MB more). Both retain the rows of each source, so the same earthquake can count more than once.'],
    ['What do missing depth values mean?','A missing value is not zero. Depth statistics use only documented kilometre units. NRCan raw depth has no documented unit in this input and is excluded from common kilometre statistics.'],
    ['Can I use this as an emergency or engineering service?','This is research software for exploring preserved catalogue records. It is not an operational alert service, earthquake forecast or validated hazard/risk assessment. Consult the appropriate official agencies for those purposes.'],
    ['Why does the Mexican sequence pilot cover 2016–2025?','Sequences analyses the retained study data. The Mexican SSN–ComCat pilot covers 2016–2025, while Explore provides historical archives whose coverage differs by source. The filters of Explore do not transfer to the NN calculation; each sequence view displays and controls its own selection.'],
    ['How do the article figure links work?','The gallery opens working views in this same application and restores their parameters. In sequence maps and diagnostics you can inspect source records and candidate parents. Sequence links preserve the map centre, zoom, expansion and symbol size. A record link also restores its source ID and inspector. Each map and timeline can be exported as a native SVG from this view.'],
    ['Do sequence groups predict earthquakes or identify duplicate records?','Operational groups describe links under the selected method and its cutoffs. They do not establish physical triggering or predict future earthquakes. Sharing a sequence does not make two records duplicates: each source observation is retained. Exact-copy grouping is a separate function requiring evidence of an exact match.']
  ],es:[
    ['¿Por dónde empiezo?','Usa Vista simplificada para un mapa, estadísticos o un reporte: elige un catálogo y un lugar, y pulsa el botón principal. Explorar tiene todos los filtros, y sus menús abren cualquiera de los nueve catálogos. Catálogos grandes es el lugar para buscar por días, dibujar un área y ver secuencias conocidas.'],
    ['¿El mapa muestra sismos en tiempo real?','No. Muestra instantáneas fijadas y conservadas. Cada catálogo tiene cobertura observada e historial de adquisición propios. Cambiar la visualización no actualiza los registros de origen.'],
    ['¿Qué catálogos tiene el observatorio?','Nueve, y todos se eligen en los mismos menús: dos paquetes del USGS (Norteamérica y la región de México), el histórico canadiense de NRCan, el mexicano del SSN/UNAM, ComCat mundial (USGS), tres del sur de California (SCEDC) y Nueva Zelanda (GeoNet). También pueden verse varios juntos. Varios contienen los mismos sismos, así que no son validaciones independientes entre sí.'],
    ['¿El Top 10 histórico son los diez sismos más fuertes de todos los tiempos?','Son hasta diez magnitudes reportadas mayores del catálogo conservado, periodo, región y tipo de magnitud elegidos. La lista empieza con todos los tipos, sin convertirlos. Puedes elegir los cuatro catálogos de Norteamérica juntos o uno cualquiera de los nueve. No hay lista conjunta de los nueve, porque repetiría el mismo sismo con varias magnitudes. La cobertura es limitada: un evento ausente o un resultado vacío no demuestra que no haya ocurrido un sismo.'],
    ['¿Por qué un gran sismo marino no aparece al elegir un estado?','El país y el estado son los del terreno bajo el epicentro, con límites aproximados. Un sismo en el mar no tiene ninguno de los dos, y no se asigna al más cercano. Para verlo, elige la opción fuera de tierra en el menú de países o el área completa del catálogo.'],
    ['¿Puedo comparar las magnitudes de todos los catálogos como una sola escala?','No se convierte la escala de magnitud ni se reconcilian eventos entre agencias. Los tipos reportados se conservan literalmente y los resúmenes se separan por catálogo y tipo exacto. Los tipos desconocidos siguen siendo desconocidos, y dos catálogos del sur de California no dan el tipo. Comparar países usa un solo catálogo cada vez: USGS Norteamérica 2020–2025 o ComCat mundial 1980–2025. En Catálogos grandes, las gráficas cuentan juntas todas las magnitudes de un catálogo, sea cual sea su tipo.'],
    ['¿La proximidad histórica estima riesgo sísmico?','No. Los registros conservados de gran magnitud próximos entre sí describen cercanía espacial observada bajo criterios explícitos. No demuestran rupturas repetidas independientes, probabilidades de recurrencia, amenaza de movimiento del suelo, exposición ni pérdida esperada. Los catálogos grandes se consultan de uno en uno.'],
    ['¿Cómo conservo un resultado?','Descarga registros CSV, evidencia JSON de la consulta o un paquete ZIP. Con más de 500,000 registros, el ZIP no los lleva: descárgalos como CSV. El informe HTML ofrece una vista previa con la misma selección y permite imprimir o guardar como PDF desde el diálogo del navegador. Los hashes y criterios permiten reproducir la consulta.'],
    ['¿Hay un servidor SQL o Docker ejecutándose?','No. Los archivos de datos publicados se cargan desde GitHub Pages. El SQL opcional se ejecuta con SQLite/WebAssembly en la sesión del navegador. La aplicación publicada no tiene backend SQL ni Docker. El SQL admite selecciones de hasta 2,000,000 de filas en una computadora y 500,000 en un teléfono.'],
    ['¿Por qué difieren los conteos entre mapas y fuentes?','Los catálogos difieren en región, periodo, magnitud mínima y campos disponibles. Desplazar el mapa modifica lo visible; los filtros definen los registros seleccionados y exportados. Nueva Zelanda empieza sin voladuras de cantera ni otros tipos poco comunes, que Explorar puede mostrar. Explorar tiene dos vistas conjuntas: los cuatro catálogos de Norteamérica, con los que se abre la página, y los nueve, que se cargan si los pides (66 MB más). Ambas conservan las filas de cada fuente, así que un mismo sismo puede contar más de una vez.'],
    ['¿Qué significa que falte la profundidad?','Una ausencia no es cero. Los estadísticos de profundidad sólo usan unidades km documentadas. La profundidad cruda de NRCan carece de unidad documentada en esta entrada y se excluye de los estadísticos comunes en km.'],
    ['¿Puedo usarlo como servicio de emergencia o de ingeniería?','Es software de investigación para explorar registros de catálogos conservados. No es un servicio operativo de alertas, pronóstico ni evaluación validada de amenaza o riesgo. Consulta a las autoridades oficiales correspondientes para esos fines.'],
    ['¿Por qué el piloto mexicano de secuencias cubre 2016–2025?','Secuencias analiza los datos conservados para el estudio. El piloto mexicano SSN–ComCat cubre 2016–2025; Explorar permite consultar archivos históricos cuya cobertura difiere según la fuente. Los filtros de Explorar no se transfieren al cálculo NN: cada vista de Secuencias muestra y controla su propia selección.'],
    ['¿Cómo funcionan los enlaces de las figuras del artículo?','La galería abre vistas de trabajo en esta misma aplicación y restaura sus parámetros. En los mapas y diagnósticos de Secuencias puedes inspeccionar registros de origen y padres candidatos. Los enlaces de Secuencias conservan centro, zoom, ampliación y tamaño de símbolos. Un enlace de registro también restaura su ID de fuente y el inspector. Cada mapa y cronología se puede exportar como SVG nativo desde esta vista.'],
    ['¿Los grupos de secuencias predicen sismos o identifican registros duplicados?','Los grupos operativos describen enlaces según el método y sus cortes. No prueban que un sismo haya causado otro ni pronostican futuros sismos. Compartir secuencia no convierte dos registros en duplicados: se conservan las observaciones de cada fuente. Agrupar copias exactas es otra función y requiere evidencia de igualdad exacta.']
  ]};
  function mountHelp(element,options={}){
    const lang=()=>language(options);let search='',shown='';
    const labels=()=>own({es:{eyebrow:'CONOCE EL OBSERVATORIO',title:'Ayuda y acerca del sistema',intro:'Guía breve para consultar los datos y entender lo que puede responder el observatorio.',version:'Versión de la interfaz',authors:'Autores',support:'Contacto académico y soporte',contact:'Gabriel Hurtado Avilés · correspondencia',issues:'Reportar un problema en GitHub',repo:'Código y documentación',question:'Busca una pregunta',placeholder:'Catálogos, mapa, reportes, SQL…',license:'Licencia y derechos de uso',licenseText:'El código de este repositorio se distribuye bajo licencia MIT. Copyright © 2026 Gabriel Hurtado Avilés. Se permite usar, modificar y redistribuir conservando el aviso de copyright y la licencia; el software se proporciona sin garantías.',licenseLink:'Leer la licencia MIT completa',dataRights:'La licencia del código no sustituye los términos de los datos ni de terceros. Se conservan por separado los créditos y condiciones de SSN/UNAM, NRCan, USGS, SCEDC, GeoNet, cartografía, Leaflet y SQLite/sql.js en sus manifiestos y avisos.',ssn:'Términos SSN/UNAM',nrcan:'Open Government Licence – Canada',thirdParty:'Licencias y créditos de datos y componentes',quick:'Abrir vista simplificada',sources:'Consultar las fuentes',none:'No hay preguntas que coincidan. Prueba con otra palabra.',about:'Exploración reproducible de catálogos sísmicos públicos. Carga de archivos verificados desde GitHub Pages y procesamiento local en el navegador.',scope:'La versión de la interfaz y las fechas de los catálogos son distintas. Fuentes da la cobertura y los hashes de los nueve catálogos; Catálogos grandes da además las condiciones de uso de los cinco más grandes.',faqs:'Preguntas frecuentes'},
      en:{eyebrow:'GET TO KNOW THE OBSERVATORY',title:'Help and about',intro:'A short guide to using the data and understanding what the observatory can answer.',version:'Interface version',authors:'Authors',support:'Academic contact and support',contact:'Gabriel Hurtado Avilés · corresponding author',issues:'Report an issue on GitHub',repo:'Code and documentation',question:'Find a question',placeholder:'Catalogues, map, reports, SQL…',license:'Licence and terms of use',licenseText:'The code in this repository is distributed under the MIT licence. Copyright © 2026 Gabriel Hurtado Avilés. Use, modification and redistribution are permitted when the copyright and licence notice are retained; the software is provided without warranty.',licenseLink:'Read the complete MIT licence',dataRights:'The code licence does not replace data or third-party terms. Credits and conditions for SSN/UNAM, NRCan, USGS, SCEDC, GeoNet, cartography, Leaflet and SQLite/sql.js remain separate in their manifests and notices.',ssn:'SSN/UNAM terms',nrcan:'Open Government Licence – Canada',thirdParty:'Data and component licences and credits',quick:'Open Simple view',sources:'Consult the sources',none:'No matching questions. Try another word.',about:'Reproducible exploration of public seismic catalogues. Verified files load from GitHub Pages and are processed locally in the browser.',scope:'The interface version and catalogue dates are distinct. Sources gives the coverage and hashes of the nine catalogues; Large catalogues also gives the terms of use of the five largest.',faqs:'Frequently asked questions'}},lang());
    function render(){const t=labels();shown=lang();element.innerHTML=`<div class="help-heading"><p class="eyebrow">${t.eyebrow}</p><h2>${t.title}</h2><p>${t.intro}</p></div><div class="help-overview"><article><div class="help-brand">∿</div><h3>Seismic Data Observatory</h3><p>${t.about}</p><dl><div><dt>${t.version}</dt><dd>${esc(options.version||'2026.11.10')}</dd></div><div><dt>${t.authors}</dt><dd>José Manuel Villa Vargas<br>Eric Abraham Hurtado-Aviles<br>Gabriel Hurtado Avilés</dd></div></dl><p class="small">${t.scope}</p><div class="help-actions"><button type="button" data-help-route="quick">${t.quick} ↗</button><button type="button" data-help-route="sources">${t.sources} ↗</button></div></article><article><h3>${t.support}</h3><p>${t.contact}</p><a href="mailto:gabrielhurtadoaviles@gmail.com">gabrielhurtadoaviles@gmail.com</a><div class="help-links"><a href="https://github.com/gabrielhuav/Seismic_Data_Geosciences/issues">${t.issues} ↗</a><a href="https://github.com/gabrielhuav/Seismic_Data_Geosciences">${t.repo} ↗</a></div></article></div><div class="help-faq-heading"><h3>${t.faqs}</h3><label>${t.question}<input class="help-search" type="search" value="${esc(search)}" placeholder="${t.placeholder}" autocomplete="off"></label></div><div class="help-faqs">${own(faqs,lang()).map(([question,answer])=>`<details class="help-faq"><summary>${esc(question)}</summary><p>${esc(answer)}</p></details>`).join('')}</div><p class="help-no-results" role="status" hidden>${t.none}</p><article class="help-licence"><h3>${t.license}</h3><p>${t.licenseText}</p><a href="https://github.com/gabrielhuav/Seismic_Data_Geosciences/blob/main/LICENSE">${t.licenseLink} ↗</a><p>${t.dataRights}</p><div class="help-links"><a href="http://www.ssn.unam.mx/aviso-legal/">${t.ssn}</a><a href="https://open.canada.ca/en/open-government-licence-canada">${t.nrcan}</a><a href="https://github.com/gabrielhuav/Seismic_Data_Geosciences/blob/main/docs/LICENSING.md">${t.thirdParty} ↗</a></div></article>`;filter();}
    const normalize=v=>String(v).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
    function filter(){let shown=0;for(const item of element.querySelectorAll('.help-faq')){item.hidden=!normalize(item.textContent).includes(normalize(search.trim()));if(!item.hidden)shown++;}element.querySelector('.help-no-results').hidden=shown>0;}
    function input(event){if(event.target.matches('.help-search')){search=event.target.value;filter();}}
    function click(event){const button=event.target.closest('[data-help-route]');if(button&&element.contains(button))options.onNavigate?.(button.dataset.helpRoute);}
    element.addEventListener('input',input);element.addEventListener('click',click);render();
    // The language can change while another part of the page is open.
    return {activate(){if(shown!==lang())render();},refreshLanguage:render,dispose(){element.removeEventListener('input',input);element.removeEventListener('click',click);element.innerHTML='';}};
  }
  return Object.freeze({mount,mountHelp,validateSelection,regionOptions,coverageBoundaryText,countries,words,faqs});
});
