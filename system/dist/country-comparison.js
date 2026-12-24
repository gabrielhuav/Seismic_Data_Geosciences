(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicCountryComparison=api;})(typeof globalThis==='object'?globalThis:this,function(){
  'use strict';
  // The texts of a table {en, es} in the language of the page, which can be another one of i18n.js.
  const words=(table,lang)=>globalThis.SeismicI18n?.words?.(table,lang)??(table[lang]||table.en),labelled=(label,value)=>globalThis.SeismicI18n?.labelled?.(label,value)??label+': '+value;
  const countryNames={CAN:{es:'Canadá',en:'Canada'},MEX:{es:'México',en:'Mexico'},USA:{es:'Estados Unidos',en:'United States'}};
  const countryCodes={CAN:'CA',MEX:'MX',USA:'US'};
  const defaults=Object.freeze({countryA:'CAN',countryB:'MEX',yearFrom:2020,yearTo:2025,minMag:4.5,magType:'mww'});
  // Each comparison uses one of these catalogues. `start` is what it opens with, and `minimum` the lowest magnitude that can be asked for.
  // The first one is Figure 7 of the article: its charts, words and files stay as they were published.
  const published='usgs-na-2020-2025';
  const sources=Object.freeze({[published]:Object.freeze({start:defaults,minimum:3.5}),
    'comcat-global':Object.freeze({start:Object.freeze({countryA:'MEX',countryB:'CHL',yearFrom:1980,yearTo:2025,minMag:5,magType:'mb'}),minimum:4})});
  const finite=v=>typeof v==='number'&&Number.isFinite(v),copy=v=>JSON.parse(JSON.stringify(v??null));
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function describe(values){
    const x=values.filter(finite).sort((a,b)=>a-b);let mean=0,m2=0,n=0;
    for(const v of x){const d=v-mean;mean+=d/++n;m2+=d*(v-mean);}
    return {n,mean:n?mean:null,median:n?(n%2?x[Math.floor(n/2)]:(x[n/2-1]+x[n/2])/2):null,sample_sd:n>1?Math.sqrt(Math.max(0,m2/(n-1))):null,minimum:n?x[0]:null,maximum:n?x[n-1]:null};
  }
  // The countries and the types that a source offers. A large catalogue brings its lists, with the records of each one.
  const countriesOf=data=>data?.countries?data.countries.filter(c=>c.n&&!['outside','boundary','invalid'].includes(c.id)):Object.keys(countryNames).map(id=>({id}));
  const typesOf=data=>data?.magTypes?data.magTypes.filter(type=>type.id!=='__missing__'):[...new Set((data?.events||[]).map(e=>e.magType??e.mag_type).filter(Boolean))].sort().map(id=>({id}));
  const nameOf=(country,lang)=>{const id=country.country_id??country.id,label=countryNames[id]||country.label;return label?globalThis.SeismicI18n?.nameOf?.(id,label.en,label.es,lang)??(label[lang]||label.en):id;};
  function validate(data,raw){
    const source=sources[data?.catalog?.id];
    if(!source||data.catalog.provider!=='usgs'||!(data.rows||Array.isArray(data.events)))throw new Error('COMPARISON_SOURCE');
    const f={...source.start,...raw},known=countriesOf(data).map(c=>c.id);
    if(!known.includes(f.countryA)||!known.includes(f.countryB)||f.countryA===f.countryB)throw new Error('COMPARISON_COUNTRIES');
    const [lo,hi]=data.catalog.years;
    if(!Number.isInteger(f.yearFrom)||!Number.isInteger(f.yearTo)||f.yearFrom<lo||f.yearTo>hi||f.yearFrom>f.yearTo||!finite(f.minMag)||f.minMag<source.minimum||f.minMag>10)throw new Error('COMPARISON_FILTERS');
    if(typeof f.magType!=='string'||!f.magType||!typesOf(data).some(type=>type.id===f.magType))throw new Error('COMPARISON_TYPE');
    return f;
  }
  function compute(data,filters={}){
    const f=validate(data,filters);
    // A large catalogue answers from its columns, and the same conditions are checked again on its rows.
    const large=typeof data.rows==='function',rows=large?data.rows({yearFrom:f.yearFrom,yearTo:f.yearTo,magMin:f.minMag,magType:f.magType}):data.events,keyOf=e=>large?e.source_event_id:e.id??e.record_key;
    const all=rows.filter(e=>{const year=Number.isInteger(e.year)?e.year:Number(String(e.time).slice(0,4));return year>=f.yearFrom&&year<=f.yearTo&&finite(e.mag)&&e.mag>=f.minMag&&(e.magType??e.mag_type)===f.magType;});
    const countries=[f.countryA,f.countryB].map(id=>{
      const selected=all.filter(e=>e.country_id===id),years=[];
      for(let year=f.yearFrom;year<=f.yearTo;year++)years.push({year,record_count:selected.filter(e=>(Number.isInteger(e.year)?e.year:Number(String(e.time).slice(0,4)))===year).length});
      return {country_id:id,...(large?{label:copy(data.countries.find(c=>c.id===id).label)}:{}),record_count:selected.length,magnitude:describe(selected.map(e=>e.mag)),depth_km:describe(selected.map(e=>e.depth_km??e.depth)),annual_counts:years,
        ordered_record_ids:selected.map(keyOf),records:selected.map(e=>({record_key:keyOf(e),year:Number.isInteger(e.year)?e.year:Number(String(e.time).slice(0,4)),mag:e.mag,mag_type:e.magType??e.mag_type,depth_km:finite(e.depth_km??e.depth)?(e.depth_km??e.depth):null}))};
    });
    // Quarter-unit bins have exactly representable edges. The two selections use
    // one domain, one width and the same [lower,upper) rule. No density smoothing
    // or population/area normalization is performed. Even an empty case has an
    // explicitly labelled zero bin rather than an invented magnitude summary.
    const width=.25,start=Math.floor(f.minMag/width)*width;
    let maximum=start;for(const c of countries)for(const e of c.records)maximum=Math.max(maximum,e.mag);
    const count=Math.max(1,Math.floor((maximum-start)/width)+1);
    const edges=Array.from({length:count+1},(_,i)=>start+i*width);
    for(const c of countries){
      c.magnitude_bins=Array.from({length:count},(_,i)=>({lower:edges[i],upper:edges[i+1],record_count:0}));
      for(const e of c.records)c.magnitude_bins[Math.floor((e.mag-start)/width)].record_count++;
    }
    const outside=all.filter(e=>['outside','boundary','invalid'].includes(e.country_id)).length;
    const {entry,...catalogue}=data.catalog,described=large?{...catalogue,citation:entry?.citation,terms:entry?.terms,source_page:entry?.source_page}:data.catalog;
    return {schema:'seismic-country-comparison/1',filters:f,countries,distribution:{bin_width:width,edges,closure:'lower inclusive; upper exclusive',counting_unit:'retained source rows',normalization:'none'},input:{catalogue_id:data.catalog.id,provider:data.catalog.provider,catalogue:copy(described),hashes:copy(data.hashes),geography:copy(data.geographyEvidence)},scope:{matching_before_country:all.length,selected_country_records:countries.reduce((n,c)=>n+c.record_count,0),outside_boundary_or_invalid:outside},
      limits:[`Two terrestrial classes from the same fixed ${large?'world ComCat catalogue of the USGS':'USGS North America catalogue'}, common UTC years, reported magnitude threshold and exact magnitude type.`,'Counts are preserved source records, not independent earthquakes or measures normalized by area/population.','Offshore, boundary and invalid-coordinate rows are excluded from country selections.','A zero annual or magnitude bin means no selected rows in this snapshot, not no physical earthquakes.','Common magnitude bins are 0.25 units wide and lower-inclusive, upper-exclusive; no smoothing or scale conversion.','Completeness, scale homogenization, hazard, causal attribution and earthquake prediction are not established.']};
  }
  // Existing CSV columns and row types are retained. The additive JSON output
  // also contains exact shared-bin counts; every original selected row remains.
  function csv(result){
    const h=['row_type','country_id','utc_year','record_key','reported_mag','mag_type','depth_km','record_count','mean_mag','median_mag','sample_sd_mag','mean_depth_km','depth_n','catalogue_id','from_year','to_year','min_mag','exact_mag_type','source_hashes','geography_evidence'];
    const rows=[h],f=result.filters;
    const tail=[result.input.catalogue_id,f.yearFrom,f.yearTo,f.minMag,f.magType,JSON.stringify(result.input.hashes),JSON.stringify(result.input.geography)];
    for(const c of result.countries){
      rows.push(['summary',c.country_id,'','','','','',c.record_count,c.magnitude.mean,c.magnitude.median,c.magnitude.sample_sd,c.depth_km.mean,c.depth_km.n,...tail]);
      for(const y of c.annual_counts)rows.push(['annual',c.country_id,y.year,'','','','',y.record_count,'','','','','',...tail]);
      for(const e of c.records)rows.push(['record',c.country_id,e.year,e.record_key,e.mag,e.mag_type,e.depth_km,'','','','','','',...tail]);
    }
    return rows.map(row=>row.map(v=>{const s=v==null?'':String(v);return /[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;}).join(',')).join('\r\n')+'\r\n';
  }
  const text={
    es:{eyebrow:'UNA FUENTE · DOS SELECCIONES',title:'Compara dos regiones en el mismo contexto',intro:'Observa cómo se distribuyen las magnitudes y los registros anuales con criterios compartidos.',source:'USGS Norteamérica · 2020–2025',world:'USGS ComCat mundial · 1980–2025',catalogue:'Catálogo',one:'Cada comparación usa un solo catálogo, para no mezclar redes ni magnitudes.',sea:'Solo los epicentros en tierra tienen país: el {p} % de los registros de este catálogo está en el mar.',countryA:'Primer país',countryB:'Segundo país',period:'Período compartido · UTC',from:'Año inicial',to:'Año final',min:'M reportada mínima',type:'Tipo exacto de magnitud',run:'Actualizar comparación',pendingFirst:'Pulsa el botón para comparar.',sameCountry:'Elige dos países distintos.',badYear:'Escribe años de {from} a {to}.',badOrder:'El último año es anterior al primero.',badMagnitude:'Escribe una magnitud mínima de {min} a 10.',criteria:'Criterios de magnitud',loading:'Preparando el catálogo verificado…',downloading:'Descargando {label}…',download:'Descarga del catálogo',bytes:'{loaded} de {total} MB',cancel:'Cancelar',cancelled:'Descarga cancelada. Sigues con {label}.',failed:'No se pudo cargar {label}: {reason}',retry:'Reintentar',pending:'Tienes cambios sin aplicar. Actualiza la comparación; las vistas anteriores siguen identificadas por sus criterios.',count:'registros seleccionados',mean:'M media',median:'Mediana',sd:'DE muestral',depth:'Profundidad media',valid:'n válido',range:'Rango observado de M',records:'Registros',annual:'Conteos anuales · mismo período',distribution:'Distribución de magnitudes',distributionSub:'Los mismos intervalos para ambos países',annualSub:'Cada punto conserva el conteo de su año',annualNote:'Las líneas sólo conectan conteos anuales; no representan una tasa continua.',binsNote:'Intervalos comunes de {width} M: incluyen el límite inferior y excluyen el superior. Sin suavizado ni conversión de escala.',zero:'Un cero significa cero filas seleccionadas; no ausencia de terremotos físicos.',null:'NULL · desconocido o no calculable',empty:'No hay filas seleccionadas. No se estiman medias ni rangos.',tryOther:'Prueba otro tipo de magnitud, una mínima menor u otro período.',unknownDepth:'profundidades sin km documentados',exact:'Consultar los conteos exactos',year:'Año UTC',bin:'Intervalo de M',downloadCsv:'Descargar CSV',downloadJson:'Descargar JSON y evidencia',evidence:'Procedencia y límites de esta comparación',notice:'País significa contención terrestre aproximada; se excluyen mar y límites. Los conteos no están normalizados por área o población ni establecen independencia. No se estima completitud, amenaza o probabilidad.',error:'Revisa que los países sean distintos, el período esté entre {from} y {to} y la magnitud sea válida.',scope:'Registros de origen conservados; no terremotos únicos ni una medida de amenaza.',note:'CSV: resúmenes, años y cada fila seleccionada. JSON: también los intervalos compartidos. Ambos conservan criterios, identificadores y hashes.',applied:'Criterios aplicados',same:'Un catálogo, un período y un tipo literal de magnitud',magnitudeAxis:'M reportada',countAxis:'Filas seleccionadas'},
    en:{eyebrow:'ONE SOURCE · TWO SELECTIONS',title:'Compare two regions in the same context',intro:'See the magnitude distribution and annual records under shared selection criteria.',source:'USGS North America · 2020–2025',world:'USGS world ComCat · 1980–2025',catalogue:'Catalogue',one:'Each comparison uses one catalogue, so that networks and magnitudes are not mixed.',sea:'Only epicentres on land have a country: {p}% of the records of this catalogue are at sea.',countryA:'First country',countryB:'Second country',period:'Shared period · UTC',from:'First year',to:'Last year',min:'Minimum reported M',type:'Exact magnitude type',run:'Update comparison',pendingFirst:'Press the button to compare.',sameCountry:'Choose two different countries.',badYear:'Write years from {from} to {to}.',badOrder:'The last year is before the first.',badMagnitude:'Write a minimum magnitude from {min} to 10.',criteria:'Magnitude criteria',loading:'Preparing the verified catalogue…',downloading:'Downloading {label}…',download:'Download of the catalogue',bytes:'{loaded} of {total} MB',cancel:'Cancel',cancelled:'Download cancelled. You are still with {label}.',failed:'{label} could not be loaded: {reason}',retry:'Try again',pending:'You have unapplied changes. Update the comparison; previous views remain labelled with their applied criteria.',count:'selected source rows',mean:'Mean M',median:'Median',sd:'Sample SD',depth:'Mean depth',valid:'valid n',range:'Observed M range',records:'Records',annual:'Annual counts · same period',distribution:'Magnitude distribution',distributionSub:'The same intervals for both countries',annualSub:'Each point retains its annual record count',annualNote:'Lines only connect annual counts; they do not represent a continuous rate.',binsNote:'Common {width} M bins: lower-inclusive, upper-exclusive. No smoothing or magnitude-scale conversion.',zero:'A zero means zero selected rows, not no physical earthquakes.',null:'NULL · unknown or not calculable',empty:'No selected rows. Means and ranges are not estimated.',tryOther:'Try another magnitude type, a lower minimum or another period.',unknownDepth:'depths without documented km',exact:'Inspect the exact counts',year:'UTC year',bin:'M interval',downloadCsv:'Download CSV',downloadJson:'Download JSON and evidence',evidence:'Provenance and limits of this comparison',notice:'Country means approximate land containment; offshore and boundary rows are excluded. Counts are not normalized by area or population and do not establish independence. Completeness, hazard or probability is not estimated.',error:'Check that countries differ, the period is within {from}–{to} and the magnitude is valid.',scope:'Preserved source records, not unique earthquakes or a measure of hazard.',note:'CSV: summaries, years and every selected row. JSON: shared bins too. Both retain criteria, identifiers and input hashes.',applied:'Applied criteria',same:'One catalogue, one period and one literal magnitude type',magnitudeAxis:'Reported M',countAxis:'Selected rows'}
  };
  const colors=['var(--compare-a,#176d99)','var(--compare-b,#c36b32)'];
  const fill=(text,values)=>text.replace(/\{(\w+)\}/g,(_,key)=>values[key]??'');
  // Numbers of a chart: those of Figure 7 are written as in English, the others in the language of the page.
  const plotNumbers=lang=>v=>Number(v).toLocaleString(lang,{maximumFractionDigits:2});
  const binsNote=(result,lang)=>fill(words(text,lang).binsNote,{width:plotNumbers(lang)(result.distribution.bin_width)});
  // The distance between the lines of an axis: a whole one, and outside Figure 7 a round one (1, 2 or 5 and zeros).
  function axisStep(result,least){
    if(result.input.catalogue_id===published)return Math.max(1,Math.ceil(least));
    const ten=10**Math.floor(Math.log10(Math.max(1,least)));return [1,2,5,10].map(k=>k*ten).find(step=>step>=least);
  }
  function plotStart(title,description,viewBox){return `<svg class="comparison-native-chart" viewBox="${viewBox}" role="img" aria-label="${esc(title)}"><title>${esc(title)}</title><desc>${esc(description)}</desc><g font-family="Arial,Helvetica,sans-serif" fill="currentColor">`;}
  function chart(result,lang='en'){
    const t=words(text,lang),a=result.countries[0],b=result.countries[1],years=a.annual_counts,number=plotNumbers(lang);
    const maximum=Math.max(1,...result.countries.flatMap(c=>c.annual_counts.map(y=>y.record_count))),step=axisStep(result,maximum/4),ceiling=Math.ceil(maximum/step)*step;
    // Beyond eight years there is no room for the count of every point nor for every year: the tooltips and the table have them.
    const long=years.length>8,every=[1,2,5,10,20,50].find(k=>years.length/k<=8);
    const left=result.input.catalogue_id===published?64:Math.max(64,20+15*number(ceiling).length),right=770,top=42,bottom=280,span=right-left,x=i=>left+span*(i+.5)/years.length,y=n=>bottom-(bottom-top)*n/ceiling;
    const description=result.countries.map(c=>nameOf(c,lang)+': '+c.annual_counts.map(r=>r.year+'='+r.record_count).join(', ')).join('. ')+'. '+t.zero;
    let s=plotStart(t.annual,description,'0 0 800 370');
    for(let n=0;n<=ceiling;n+=step)s+=`<path d="M${left} ${y(n)}H${right}" stroke="currentColor" opacity="${n?.11:.3}" fill="none"/><text class="comparison-axis" x="${left-14}" y="${y(n)+8}" text-anchor="end">${number(n)}</text>`;
    for(let i=0;i<years.length;i++)if(!long||years[i].year%every===0)s+=`<text class="comparison-axis" x="${x(i)}" y="331" text-anchor="middle">${years[i].year}</text>`;
    for(let j=0;j<2;j++){
      const c=result.countries[j],points=c.annual_counts.map((v,i)=>[x(i),y(v.record_count)]),name=nameOf(c,lang);
      s+=`<path d="${points.map((p,i)=>(i?'L':'M')+p.join(' ')).join(' ')}" fill="none" stroke="${colors[j]}" stroke-width="3" opacity=".75"/>`;
      for(let i=0;i<points.length;i++){
        const [px,py]=points[i],n=c.annual_counts[i].record_count,tip=esc(name+' · '+years[i].year+': '+number(n));
        if(long){s+=(j?`<path d="M${px} ${py-5.5}l5.5 5.5-5.5 5.5-5.5-5.5Z"`:`<circle cx="${px}" cy="${py}" r="4.5"`)+` fill="${n?colors[j]:'var(--compare-paper,#fff)'}" stroke="${colors[j]}" stroke-width="2"/>`;continue;}
        s+=j?`<path d="M${px} ${py-8}l8 8-8 8-8-8Z" fill="${n?colors[j]:'var(--compare-paper,#fff)'}" stroke="${colors[j]}" stroke-width="3"><title>${tip}</title></path>`:`<circle cx="${px}" cy="${py}" r="7" fill="${n?colors[j]:'var(--compare-paper,#fff)'}" stroke="${colors[j]}" stroke-width="3"><title>${tip}</title></circle>`;
        s+=`<text class="comparison-value" x="${px}" y="${py+(j?28:-14)}" text-anchor="middle" fill="${colors[j]}">${number(n)}</text>`;
      }
    }
    // Pointing anywhere at a year of a long series tells both counts.
    if(long)for(let i=0;i<years.length;i++)s+=`<rect x="${x(i)-span/years.length/2}" y="${top}" width="${span/years.length}" height="${bottom-top}" fill="transparent"><title>${esc(years[i].year+result.countries.map(c=>' · '+nameOf(c,lang)+': '+number(c.annual_counts[i].record_count)).join(''))}</title></rect>`;
    s+=`<text class="comparison-axis-title" x="${left}" y="22">${esc(t.countAxis)}</text><text class="comparison-axis-title" x="417" y="366" text-anchor="middle">${esc(t.year)}</text></g></svg>`;
    return s;
  }
  function distributionChart(result,lang='en'){
    const t=words(text,lang),a=result.countries[0],b=result.countries[1],bins=a.magnitude_bins,number=plotNumbers(lang);
    const max=Math.max(1,...result.countries.flatMap(c=>c.magnitude_bins.map(x=>x.record_count)));
    const step=axisStep(result,max/3),ceiling=Math.ceil(max/step)*step,mid=400,half=260,gutter=70,top=52,row=result.input.catalogue_id===published?28:32,height=top+bins.length*row+58;
    const description=result.countries.map(c=>nameOf(c,lang)+': '+c.magnitude_bins.map(bin=>'['+bin.lower+','+bin.upper+')='+bin.record_count).join('; ')).join('. ')+'. '+binsNote(result,lang)+' '+t.zero;
    let s=plotStart(t.distribution,description,'0 0 800 '+height);
    for(let n=0;n<=ceiling;n+=step){const dx=n/ceiling*half;for(const sign of [-1,1]){const px=mid+sign*(gutter+dx);s+=`<path d="M${px} ${top-5}V${top+bins.length*row}" stroke="currentColor" opacity=".09" fill="none"/><text class="comparison-axis" x="${px}" y="${top-19}" text-anchor="middle">${number(n)}</text>`;}}
    for(let i=0;i<bins.length;i++){
      const cy=top+i*row+10,label=number(bins[i].lower)+'–'+number(bins[i].upper);
      s+=`<text class="comparison-bin-label" x="${mid}" y="${cy+5}" text-anchor="middle">${esc(label)}</text>`;
      for(let j=0;j<2;j++){
        const n=result.countries[j].magnitude_bins[i].record_count,w=n/ceiling*half,px=j?mid+gutter:mid-gutter-w;
        if(n)s+=`<rect x="${px}" y="${cy-8}" width="${w}" height="16" rx="4" fill="${colors[j]}"><title>${esc(nameOf(result.countries[j],lang))} · [${number(bins[i].lower)}, ${number(bins[i].upper)}): ${number(n)}</title></rect>`;
        else s+=`<circle cx="${j?mid+gutter:mid-gutter}" cy="${cy}" r="3" fill="none" stroke="${colors[j]}" opacity=".55"><title>${esc(nameOf(result.countries[j],lang))}: 0</title></circle>`;
      }
    }
    s+=`<text class="comparison-axis-title" x="${mid}" y="${height-20}" text-anchor="middle">${esc(t.magnitudeAxis)} · ${esc(t.countAxis)}</text></g></svg>`;
    return s;
  }
  function rangeChart(c,result,lang){
    const t=words(text,lang),m=c.magnitude,plotNumber=plotNumbers(lang);if(!m.n)return `<p class="comparison-null">${esc(t.empty)}</p>`;
    const edges=result.distribution.edges,min=edges[0],max=edges[edges.length-1],x=v=>16+328*(v-min)/(max-min),label=labelled(t.range,plotNumber(m.minimum)+'–'+plotNumber(m.maximum))+' · '+labelled(t.median,plotNumber(m.median));
    return `<svg class="comparison-range" viewBox="0 0 360 32" role="img" aria-label="${esc(label)}"><title>${esc(label)}</title><path d="M16 16H344" stroke="currentColor" opacity=".13" stroke-width="6" stroke-linecap="round"/><path d="M${x(m.minimum)} 16H${x(m.maximum)}" stroke="currentColor" stroke-width="8" opacity=".55" stroke-linecap="round"/><circle cx="${x(m.minimum)}" cy="16" r="5" fill="currentColor"/><circle cx="${x(m.maximum)}" cy="16" r="5" fill="currentColor"/><path d="M${x(m.median)} 3V29" stroke="currentColor" stroke-width="3"/></svg>`;
  }
  function mount(element,options={}){
    // Each source keeps its own form. `before` is the last complete comparison while another source is on its way.
    const forms=Object.fromEntries(Object.entries(sources).map(([id,source])=>[id,{...source.start}])),nothing=()=>'';
    let source=published,data=null,result=null,before=null,request=0,disposed=false,pending=false,stop=null,received=null,failed='',message=nothing,shown='';
    const lang=()=>options.getLanguage?.()||'es',t=()=>words(text,lang()),form=()=>forms[source],q=selector=>element.querySelector(selector);
    const fmt=(v,digits=4)=>v==null?'NULL':Number(v).toLocaleString(lang(),{maximumFractionDigits:digits});
    const labelOf=id=>id===published?t().source:t().world;
    const offers=()=>{const known=options.getCatalogs?.().filter(c=>sources[c.id])||[];return known.length?known:[{id:published}];},offerName=c=>labelOf(c.id)+(options.sizeNote?.(c)||''),offerNames=()=>offers().map(offerName).join();
    function criteriaLabel(){return 'M ≥ '+fmt(form().minMag)+' · '+form().magType;}
    // A message is kept as a function, so it changes with the language.
    function say(words){message=words;q('.comparison-status').textContent=words();q('.comparison-status').classList?.toggle?.('is-error',Boolean(failed||words.wrong));q('[data-compare-retry]').hidden=!failed;}
    function showReceived(){
      const box=q('.comparison-download');box.hidden=!received;if(!received)return;
      box.querySelector('progress').value=received[0]/received[1];box.querySelector('span').textContent=fill(t().bytes,{loaded:fmt(received[0]/1e6,1),total:fmt(received[1]/1e6,1)});
    }
    // What the reader should know of the source, with the share of its records that have no country.
    function aboutSource(){
      if(!data)return t().one;
      const [outside,total]=data.countries?[data.countries.find(c=>c.id==='outside')?.n||0,data.catalog.event_count]:[data.events.filter(e=>e.country_id==='outside').length,data.events.length];
      return t().one+' '+fill(t().sea,{p:fmt(100*outside/total,0)});
    }
    function markup(){
      const v=t(),l=lang(),f=form(),waiting=!data&&source!==published;shown=offerNames();element.classList.add('country-comparison');element.classList.toggle('comparison-world',source!==published);
      const catalogs=offers(),off=waiting?' disabled':'';
      const [from,to]=(data?.catalog||catalogs.find(c=>c.id===source))?.years||[2020,2025],years=`type="number" min="${from}" max="${to}" required${off}`;
      const option=(id,words,chosen)=>`<option value="${esc(id)}"${chosen===id?' selected':''}>${esc(words)}</option>`,counted=(words,n)=>n?words+' · '+fmt(n,0):words;
      const countries=countriesOf(data).map(c=>({...c,name:nameOf(c,l)}));if(source!==published)countries.sort((a,b)=>a.name.localeCompare(b.name,l));
      const country=chosen=>waiting?'<option>…</option>':countries.map(c=>option(c.id,counted(c.name,c.n),chosen)).join(''),types=data?typesOf(data):[{id:f.magType}];if(source!==published)types.sort((a,b)=>b.n-a.n);
      // The keyboard goes back to the control where it was, or to the first one.
      const active=element.ownerDocument?.activeElement,inside=active&&element.contains(active),kept=active?.dataset?.compare;
      element.innerHTML=`<header class="comparison-heading"><div><p class="comparison-eyebrow">${esc(v.eyebrow)}</p><h2>${esc(v.title)}</h2><p class="comparison-intro">${esc(v.intro)}</p></div><p class="comparison-source"><span class="comparison-verified-mark" aria-hidden="true">${data?'✓':'·'}</span>${esc(labelOf(source))}</p></header><form class="comparison-controls" novalidate><div class="comparison-catalogue"><label>${esc(v.catalogue)}<select data-compare-source>${catalogs.map(c=>option(c.id,offerName(c),source)).join('')}</select></label><p>${esc(aboutSource())}</p></div><div class="comparison-region-inputs"><label>${esc(v.countryA)}<select data-compare="countryA"${off}>${country(f.countryA)}</select></label><span class="comparison-between" aria-hidden="true">↔</span><label>${esc(v.countryB)}<select data-compare="countryB"${off}>${country(f.countryB)}</select></label></div><fieldset class="comparison-period"><legend>${esc(v.period)}</legend><div class="comparison-period-inputs"><label><span class="comparison-sr-only">${esc(v.from)}</span><input data-compare="yearFrom" ${years} value="${f.yearFrom}"></label><span aria-hidden="true">—</span><label><span class="comparison-sr-only">${esc(v.to)}</span><input data-compare="yearTo" ${years} value="${f.yearTo}"></label></div></fieldset><details class="comparison-criteria"><summary><span>${esc(v.criteria)}</span><strong data-criteria-label>${esc(criteriaLabel())}</strong></summary><div><label>${esc(v.min)}<input data-compare="minMag" type="number" min="${sources[source].minimum}" max="10" step="any" required value="${f.minMag}"${off}></label><label>${esc(v.type)}<select data-compare="magType"${off}>${types.map(type=>option(type.id,counted(type.id,type.n),f.magType)).join('')}</select></label></div></details><button class="primary comparison-run" type="submit"${data?'':' disabled'}>${esc(v.run)} <span aria-hidden="true">↗</span></button></form><div class="comparison-download" hidden><progress max="1" aria-label="${esc(v.download)}"></progress><span></span><button type="button" data-compare-cancel>${esc(v.cancel)}</button></div><p class="comparison-status" role="status" aria-live="polite"></p><button type="button" data-compare-retry hidden>${esc(v.retry)}</button><div class="comparison-output"></div>`;
      // An empty box is not a zero.
      function readControls(){for(const [name,value]of Object.entries(f)){const control=q(`[data-compare="${name}"]`);f[name]=typeof value==='number'?(String(control.value).trim()===''?NaN:Number(control.value)):control.value;}q('[data-criteria-label]').textContent=criteriaLabel();}
      for(const control of element.querySelectorAll('[data-compare]'))control.addEventListener('input',()=>{readControls();pending=true;failed='';element.classList.add('comparison-pending');say(()=>result?t().pending:t().pendingFirst);for(const button of element.querySelectorAll('[data-format]'))button.disabled=true;});
      q('form').addEventListener('submit',event=>{event.preventDefault();readControls();run();});
      q('[data-compare-source]').addEventListener('change',event=>choose(event.target.value));
      q('[data-compare-cancel]').addEventListener('click',()=>stop?.abort());
      q('[data-compare-retry]').addEventListener('click',()=>choose(failed));
      say(message);showReceived();
      if(inside)q(kept?`[data-compare="${kept}"]`:'[data-compare-source]').focus({preventScroll:true});
    }
    function legend(){const l=lang();return `<div class="comparison-key">${result.countries.map((c,i)=>`<span><i class="comparison-marker comparison-marker-${i}" aria-hidden="true"></i>${esc(nameOf(c,l))}</span>`).join('')}</div>`;}
    function render(){
      if(!result)return;const v=t(),l=lang(),a=result.countries[0],b=result.countries[1],applied=result.filters;
      const metric=(label,value,note='')=>`<div><dt>${esc(label)}</dt><dd${value==='NULL'?` title="${esc(v.null)}"`:''}>${esc(value)}</dd>${note?`<small>${esc(note)}</small>`:''}</div>`;
      const focus=result.countries.map((c,i)=>`<article class="comparison-country comparison-country-${i}"><div class="comparison-country-top"><div><span class="comparison-country-code">${c.label?/^[A-Z]{3}$/.test(c.country_id)?c.country_id:'':countryCodes[c.country_id]}</span><h3>${esc(nameOf(c,l))}</h3></div><div class="comparison-count"><strong>${fmt(c.record_count,0)}</strong><span>${esc(v.count)}</span></div></div><dl class="comparison-metrics">${metric(v.mean,fmt(c.magnitude.mean))}${metric(v.sd,fmt(c.magnitude.sample_sd))}${metric(v.depth,c.depth_km.mean==null?'NULL':fmt(c.depth_km.mean)+' km',v.valid+' = '+fmt(c.depth_km.n,0))}</dl><div class="comparison-range-block"><div class="comparison-range-label"><span>${esc(v.range)}</span><strong>${c.magnitude.n?fmt(c.magnitude.minimum)+'–'+fmt(c.magnitude.maximum):'NULL'}</strong></div>${rangeChart(c,result,l)}${c.magnitude.n?`<p>${esc(v.median)} <strong>${fmt(c.magnitude.median)}</strong></p>`:''}</div>${c.depth_km.n<c.record_count?`<p class="comparison-null">${fmt(c.record_count-c.depth_km.n,0)} ${esc(v.unknownDepth)}</p>`:''}${c.record_count?'':`<p class="comparison-null">${esc(v.tryOther)}</p>`}</article>`).join('');
      element.querySelector('.comparison-output').innerHTML=`<div class="comparison-applied"><span>${esc(v.applied)}</span><strong>${esc(applied.yearFrom+'–'+applied.yearTo)} UTC</strong><strong>M ≥ ${fmt(applied.minMag)}</strong><strong>${esc(applied.magType)}</strong><p>${esc(v.same)}</p></div><div class="comparison-observatory"><div class="comparison-focus">${focus}<p class="comparison-scope">${esc(v.scope)}</p></div><div class="comparison-visuals"><article class="comparison-plot comparison-distribution"><div class="comparison-plot-heading"><span class="comparison-step" aria-hidden="true">01</span><div><h3>${esc(v.distribution)}</h3><p>${esc(v.distributionSub)}</p></div></div>${legend()}${distributionChart(result,l)}<p class="comparison-chart-note">${esc(binsNote(result,l))}</p></article><article class="comparison-plot comparison-annual"><div class="comparison-plot-heading"><span class="comparison-step" aria-hidden="true">02</span><div><h3>${esc(v.annual)}</h3><p>${esc(v.annualSub)}</p></div></div>${legend()}${chart(result,l)}<p class="comparison-chart-note">${esc(v.annualNote)}</p><p class="comparison-zero-note">${esc(v.zero)}</p></article></div></div><div class="comparison-bottom"><div class="comparison-downloads"><button data-format="csv">↓ ${esc(v.downloadCsv)}</button><button data-format="json">↓ ${esc(v.downloadJson)}</button></div><p>${esc(v.note)}</p></div><div class="comparison-documentation"><details class="comparison-exact"><summary>${esc(v.exact)}</summary><div class="comparison-table-scroll" tabindex="0" role="region" aria-label="${esc(v.annual)}"><table><caption>${esc(v.annual)}</caption><thead><tr><th scope="col">${esc(v.year)}</th><th scope="col">${esc(nameOf(a,l))}</th><th scope="col">${esc(nameOf(b,l))}</th></tr></thead><tbody>${a.annual_counts.map((y,i)=>`<tr><th scope="row">${y.year}</th><td>${fmt(y.record_count,0)}</td><td>${fmt(b.annual_counts[i].record_count,0)}</td></tr>`).join('')}</tbody></table></div><div class="comparison-table-scroll" tabindex="0" role="region" aria-label="${esc(v.distribution)}"><table><caption>${esc(v.distribution)}</caption><thead><tr><th scope="col">${esc(v.bin)} [a,b)</th><th scope="col">${esc(nameOf(a,l))}</th><th scope="col">${esc(nameOf(b,l))}</th></tr></thead><tbody>${a.magnitude_bins.map((bin,i)=>`<tr><th scope="row">[${fmt(bin.lower,2)}, ${fmt(bin.upper,2)})</th><td>${fmt(bin.record_count,0)}</td><td>${fmt(b.magnitude_bins[i].record_count,0)}</td></tr>`).join('')}</tbody></table></div></details><details><summary>${esc(v.evidence)}</summary><p>${esc(v.notice)}</p><pre>${esc(JSON.stringify({filters:result.filters,input:result.input,distribution:result.distribution,scope:result.scope,limits:result.limits},null,2))}</pre></details></div><p class="comparison-limit">${esc(v.notice)}</p>`;
      for(const button of element.querySelectorAll('[data-format]'))button.addEventListener('click',()=>{if(!result||pending)return;const format=button.dataset.format,own=result.input.catalogue_id,file='country-comparison'+(own===published?'':'-'+own)+'.'+format,body=format==='csv'?csv(result):JSON.stringify({...result,created_utc:new Date().toISOString()},null,2);if(options.download)options.download(body,file,format==='csv'?'text/csv;charset=utf-8':'application/json');else{const url=URL.createObjectURL(new Blob([body],{type:format==='csv'?'text/csv;charset=utf-8':'application/json'})),link=document.createElement('a');link.href=url;link.download=file;link.click();setTimeout(()=>URL.revokeObjectURL(url),0);}});
      element.classList.toggle('comparison-pending',pending);for(const button of element.querySelectorAll('[data-format]'))button.disabled=pending;
    }
    // The first thing to correct, and its box.
    function mistake(){
      const f=form(),[from,to]=data.catalog.years,min=sources[source].minimum,year=v=>Number.isInteger(v)&&v>=from&&v<=to;
      if(f.countryA===f.countryB)return ['countryB',()=>t().sameCountry];
      for(const name of ['yearFrom','yearTo'])if(!year(f[name]))return [name,()=>fill(t().badYear,{from,to})];
      if(f.yearFrom>f.yearTo)return ['yearTo',()=>t().badOrder];
      if(!finite(f.minMag)||f.minMag<min||f.minMag>10)return ['minMag',()=>fill(t().badMagnitude,{min:fmt(min)})];
      return ['',()=>fill(t().error,{from,to})];
    }
    function run(){
      failed='';for(const control of element.querySelectorAll('[data-compare]'))control.removeAttribute?.('aria-invalid');
      try{result=compute(data,form());pending=false;element.classList.remove('comparison-pending');say(nothing);render();}
      catch(exc){
        const [name,words]=mistake(),control=name&&q(`[data-compare="${name}"]`);result=null;pending=false;element.classList.remove('comparison-pending');q('.comparison-output').innerHTML='';say(Object.assign(words,{wrong:true}));
        if(control){const criteria=control.closest?.('.comparison-criteria');if(criteria)criteria.open=true;control.setAttribute?.('aria-invalid','true');control.focus?.();}
      }
    }
    // Another source: the last choice wins, and the comparison that was complete waits until the new one is here.
    function choose(id){
      if(before?.source===id)return stop.abort();
      if(data)before={source,data,result,pending};
      source=id;data=result=null;pending=false;element.classList.remove('comparison-pending');
      return refresh();
    }
    async function refresh(){
      const own=++request,control=new AbortController(),asked=source,current=()=>!disposed&&own===request;
      stop?.abort();stop=control;received=null;failed='';message=()=>t().loading;markup();
      try{
        // A stop counts at once, also when the file is here and only the borders are missing.
        const stopped=new Promise((_,no)=>{control.signal.onabort=()=>no(new DOMException('Stopped','AbortError'));});
        const loaded=await Promise.race([stopped,options.loadData(asked,{signal:control.signal,onProgress(...sizes){if(!current())return;if(!received)say(()=>fill(t().downloading,{label:labelOf(asked)}));received=sizes;showReceived();}})]);
        if(!current())return null;
        data=loaded;before=received=stop=null;message=nothing;markup();run();
      }catch(exc){
        if(!current())return null;
        const back=before;before=received=stop=null;if(back)({source,data,result,pending}=back);
        // Stopped before there was any comparison to go back to: the one of the start opens.
        else if(exc.name==='AbortError'){source=published;return refresh();}
        if(exc.name==='AbortError')message=()=>fill(t().cancelled,{label:labelOf(source)});
        else{failed=asked;message=()=>fill(t().failed,{label:labelOf(asked),reason:options.failureText?.(exc)||exc.message});}
        markup();if(result)render();
      }
      return pending?null:result;
    }
    // The comparison of the start, as Figure 7 of the article shows it.
    function startOver(){forms[published]={...defaults};source=published;data=result=before=null;pending=false;element.classList.remove('comparison-pending');return refresh();}
    const atStart=()=>source===published&&!pending&&!failed&&Object.entries(defaults).every(([name,value])=>form()[name]===value);
    function refreshLanguage(){markup();if(result)render();}
    markup();if(options.autoLoad!==false)refresh();
    return {refresh,activate(){
      if(options.startsOver?.()&&!atStart())return startOver();
      // Another language, or a menu of sources that has changed: the list of catalogues arrived later, or one of them is now in memory.
      if(shown!==offerNames())refreshLanguage();
      // A download that is on its way goes on, and one that failed waits for its button.
      return data?Promise.resolve(pending?null:result):failed||source!==published?Promise.resolve(null):refresh();
    },refreshLanguage,dispose(){disposed=true;request++;stop?.abort();element.innerHTML='';},getResult:()=>pending?null:result};
  }
  return Object.freeze({compute,validate,csv,chart,distributionChart,mount,defaults,sources,countryNames});
});
