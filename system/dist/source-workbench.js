(function(root){
  'use strict';
  // A text in the language of the page: English, Spanish or another one of i18n.js.
  const words=(table,lang)=>root.SeismicI18n?.words?.(table,lang)??(table[lang]||table.en),labelled=(label,value)=>root.SeismicI18n?.labelled?.(label,value)??label+': '+value;
  const both=lang=>(en,es,values={})=>words({en,es},lang).replace(/\{(\w+)\}/g,(_,key)=>String(values[key]));
  const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // Catalogue identities, not provider identities: the two USGS packages retain
  // distinct symbols even though they share a distributor and some event IDs.
  const identities=Object.freeze({
    'usgs-na-2020-2025':Object.freeze({catalogue_id:'usgs-na-2020-2025',code:'01',label:'USGS · NA',color:'#2563eb',shape:'circle'}),
    'usgs-mx-historical':Object.freeze({catalogue_id:'usgs-mx-historical',code:'02',label:'USGS · MX',color:'#7c3aed',shape:'square'}),
    'nrcan-ca-historical':Object.freeze({catalogue_id:'nrcan-ca-historical',code:'03',label:'NRCan · CA',color:'#c28112',shape:'triangle'}),
    'ssn-mx-historical':Object.freeze({catalogue_id:'ssn-mx-historical',code:'04',label:'SSN · MX',color:'#0d9471',shape:'diamond'}),
    // The large catalogues. Their hues keep apart, also for colour-blind sight, those that share a region.
    'comcat-global':Object.freeze({catalogue_id:'comcat-global',code:'05',label:'USGS · Global',color:'#0d7faf',shape:'hexagon'}),
    'scsn-hs2011':Object.freeze({catalogue_id:'scsn-hs2011',code:'06',label:'SCEDC · 2011',color:'#d15315',shape:'down'}),
    'scsn-gc2025':Object.freeze({catalogue_id:'scsn-gc2025',code:'07',label:'SCEDC · 2025',color:'#c9268e',shape:'star'}),
    'scedc-qtm':Object.freeze({catalogue_id:'scedc-qtm',code:'08',label:'SCEDC · QTM',color:'#89890b',shape:'plus'}),
    'geonet-nz':Object.freeze({catalogue_id:'geonet-nz',code:'09',label:'GeoNet · NZ',color:'#db2430',shape:'pentagon'})
  });
  // Corners of the symbols for a radius of 1. The circle has none.
  const turns=(n,radii,start=-90)=>Array.from({length:n},(_,k)=>{const a=(start+360*k/n)*Math.PI/180,r=radii[k%radii.length];return [Math.round(Math.cos(a)*r*1e4)/1e4,Math.round(Math.sin(a)*r*1e4)/1e4];});
  const SHAPES=Object.freeze({
    square:[[-.88,-.88],[.88,-.88],[.88,.88],[-.88,.88]],triangle:[[0,-1],[.95,.8],[-.95,.8]],diamond:[[0,-1],[1,0],[0,1],[-1,0]],
    hexagon:turns(6,[1.04],0),down:[[0,1],[-.95,-.8],[.95,-.8]],star:turns(10,[1.2,.55]),
    plus:[[-.38,-1],[.38,-1],[.38,-.38],[1,-.38],[1,.38],[.38,.38],[.38,1],[-.38,1],[-.38,.38],[-1,.38],[-1,-.38],[-.38,-.38]],pentagon:turns(5,[1.08])
  });
  function identity(catalogue){const id=typeof catalogue==='string'?catalogue:catalogue?.id;return identities[id]||{catalogue_id:id||null,code:'?',label:id||'Unknown catalogue',color:'#64748b',shape:'circle'};}
  function markerPath(ctx,x,y,r,shape='circle'){
    if(shape==='square'){ctx.rect(x-r*.88,y-r*.88,r*1.76,r*1.76);return;}
    if(shape==='triangle'){ctx.moveTo(x,y-r);ctx.lineTo(x+r*.95,y+r*.8);ctx.lineTo(x-r*.95,y+r*.8);ctx.closePath();return;}
    if(shape==='diamond'){ctx.moveTo(x,y-r);ctx.lineTo(x+r,y);ctx.lineTo(x,y+r);ctx.lineTo(x-r,y);ctx.closePath();return;}
    if(SHAPES[shape]){SHAPES[shape].forEach(([u,v],k)=>k?ctx.lineTo(x+u*r,y+v*r):ctx.moveTo(x+u*r,y+v*r));ctx.closePath();return;}
    ctx.arc(x,y,r,0,Math.PI*2);
  }
  const swatch=s=>`<i class="source-swatch shape-${escape(s.shape)}" aria-hidden="true"></i>`;
  const distributors={usgs:'USGS ComCat',ssn:'SSN / UNAM',nrcan:'NRCan / GSC',scedc:'SCEDC / Caltech',geonet:'GeoNet'};
  // The reported magnitudes that a catalogue has: from its first one in the large catalogues, whose files have no fixed threshold.
  const magnitudes=(c,lang)=>c.large?(([low,high])=>`M ${low} ${words({en:'to',es:'a'},lang)} ${high}`)(c.entry.magnitude.map(m=>new Intl.NumberFormat(lang,{minimumFractionDigits:1,maximumFractionDigits:1}).format(m))):`M ≥ ${new Intl.NumberFormat(lang).format(c.minimum_magnitude)}`;
  const largeProfiles={
    'comcat-global':{
      tag:{en:'WORLD CATALOGUE · M ≥ 4',es:'CATÁLOGO MUNDIAL · M ≥ 4'},
      purpose:{en:'Study the seismicity of any region of the world since 1980 with one distributor.',es:'Estudia la sismicidad de cualquier región del mundo desde 1980 con un solo distribuidor.'},
      science:{en:'Literal reported magnitude types, the network of each location and depth in km.',es:'Tipos de magnitud reportados literales, la red de cada localización y profundidad en km.'},
      limit:{en:'Many networks with different detection limits: numbers of records do not compare regions or periods by themselves.',es:'Muchas redes con límites de detección distintos: los conteos por sí solos no comparan regiones ni periodos.'}},
    'scsn-hs2011':{
      tag:{en:'RELOCATED EVENTS · 1981–2011',es:'EVENTOS RELOCALIZADOS · 1981–2011'},
      purpose:{en:'Examine faults of southern California with precise relative positions, in the version of 2011.',es:'Examina fallas del sur de California con posiciones relativas precisas, en la versión de 2011.'},
      science:{en:'Depth in km, location method and position errors. The file does not give the type of magnitude.',es:'Profundidad en km, método de localización y errores de posición. El archivo no da el tipo de magnitud.'},
      limit:{en:'Of its 502,962 records, 488,850 have their identifier in the version to 2025 too: do not add both.',es:'De sus 502,962 registros, 488,850 tienen su identificador también en la versión a 2025: no deben sumarse.'}},
    'scsn-gc2025':{
      tag:{en:'RELOCATED EVENTS · 1981–2025',es:'EVENTOS RELOCALIZADOS · 1981–2025'},
      purpose:{en:'Examine 45 years of southern California with precise relative positions.',es:'Examina 45 años del sur de California con posiciones relativas precisas.'},
      science:{en:'Depth in km, location method, type of event and of magnitude, and position errors.',es:'Profundidad en km, método de localización, tipo de evento y de magnitud, y errores de posición.'},
      limit:{en:'The errors of the events located with GrowClust are relative to their cluster.',es:'Los errores de los eventos localizados con GrowClust son relativos a su grupo.'}},
    'scedc-qtm':{
      tag:{en:'SMALLEST EVENTS · 2008–2017',es:'EVENTOS MÁS PEQUEÑOS · 2008–2017'},
      purpose:{en:'Look at the smallest earthquakes of southern California, found by comparing recordings with templates.',es:'Observa los sismos más pequeños del sur de California, hallados al comparar los registros con plantillas.'},
      science:{en:'Depth in km, relocated or not, and how each event was detected. The file does not give the type of magnitude.',es:'Profundidad en km, relocalizado o no, y cómo se detectó cada evento. El archivo no da el tipo de magnitud.'},
      limit:{en:'Its authors estimate about 5 % of false detections at the threshold of this file.',es:'Sus autores estiman cerca de un 5 % de detecciones falsas con el umbral de este archivo.'}},
    'geonet-nz':{
      tag:{en:'NATIONAL CATALOGUE · 1987–2025',es:'CATÁLOGO NACIONAL · 1987–2025'},
      purpose:{en:'Study the seismicity of New Zealand with the records of its national network.',es:'Estudia la sismicidad de Nueva Zelanda con los registros de su red nacional.'},
      science:{en:'Depth in km, type of magnitude and type of event. Quarry blasts and other types start hidden.',es:'Profundidad en km, tipo de magnitud y tipo de evento. Las voladuras de cantera y otros tipos empiezan ocultos.'},
      limit:{en:'The change of processing system in 2012 caused steps in the magnitudes.',es:'El cambio de sistema de procesamiento en 2012 causó escalones en las magnitudes.'}}
  };
  function profile(c,lang='en'){
    const pair=both(lang);
    if(c.large){const none={en:'',es:''},own=largeProfiles[c.id]||{tag:{en:c.id,es:c.id},purpose:none,science:none,limit:none};return {
      tag:words(own.tag,lang),purpose:words(own.purpose,lang),science:words(own.science,lang),
      adapter:pair('Provider identifier retained · columns packed from the original files, derived again and compared in every publication','Identificador del proveedor conservado · columnas empaquetadas de los archivos originales, que se derivan de nuevo y se comparan en cada publicación'),
      limit:words(own.limit,lang),abbr:identity(c).label};}
    if(c.id==='usgs-na-2020-2025')return {
      tag:pair('COMMON COMPARISON WINDOW','VENTANA COMÚN DE COMPARACIÓN'),
      purpose:pair('Compare countries within one distributor and the same 2020–2025 window.','Compara países con un distribuidor y la misma ventana 2020–2025.'),
      science:pair('Reported magnitude types and documented depth in km support separate descriptive groups.','Los tipos de magnitud reportados y la profundidad documentada en km permiten grupos descriptivos separados.'),
      adapter:pair('ComCat ID → source identity · ISO UTC → time · literal magType retained','ID ComCat → identidad de origen · UTC ISO → tiempo · magType literal conservado'),
      limit:pair('A shared window does not establish completeness or equal detection across countries.','Una ventana común no acredita completitud ni detección equivalente entre países.'),abbr:'USGS · NA'};
    if(c.id==='usgs-mx-historical')return {
      tag:pair('HISTORICAL CONTEXT + REVISION PILOT','CONTEXTO HISTÓRICO + PILOTO DE REVISIONES'),
      purpose:pair('Explore the Mexico-region snapshot and inspect retained product revisions separately.','Explora la instantánea regional de México y consulta por separado las revisiones conservadas.'),
      science:pair('Reported origins, magnitude types and uncertainties retain their source semantics.','Orígenes, tipos de magnitud e incertidumbres mantienen su significado de origen.'),
      adapter:pair('ComCat ID retained · exact ID overlap flagged against USGS North America','ID ComCat conservado · coincidencia exacta marcada frente a USGS Norteamérica'),
      limit:pair('The catalogues of the USGS can share events; overlap flags retain every source row.','Los catálogos del USGS pueden compartir eventos; las marcas conservan todas las filas.'),abbr:'USGS · MX'};
    if(c.provider==='ssn')return {
      tag:pair('DIRECT NATIONAL OBSERVATIONS','OBSERVACIONES NACIONALES DIRECTAS'),
      purpose:pair('Examine SSN/UNAM records through 6 November 2026, including offshore observations.','Examina registros SSN/UNAM hasta el 6 de noviembre de 2026, incluidos los de mar adentro.'),
      science:pair('Native reported magnitudes and depth in km; annual coverage is also available for the full CSV.','Magnitudes nativas reportadas y profundidad en km; también hay cobertura anual del CSV completo.'),
      adapter:pair('Source date + UTC time → ISO time · derived row key · raw source text retained','Fecha + hora UTC → tiempo ISO · clave de fila derivada · texto crudo conservado'),
      limit:pair('Magnitude type is unreported. No conversion to Mw; 2026 is partial.','Tipo de magnitud no reportado. Sin conversión a Mw; 2026 es parcial.'),abbr:'SSN · MX'};
    return {
      tag:pair('CANADIAN HISTORICAL CONTEXT','CONTEXTO HISTÓRICO CANADIENSE'),
      purpose:pair('Study preserved Canadian and surrounding observations from 1985–2019.','Estudia observaciones conservadas de Canadá y alrededores de 1985–2019.'),
      science:pair('Historical distributions retain reported magnitude values and their literal types.','Las distribuciones históricas conservan magnitudes reportadas y tipos literales.'),
      adapter:pair('CSV columns → common fields · derived row key · raw depth preserved','Columnas CSV → campos comunes · clave de fila derivada · profundidad cruda conservada'),
      limit:pair('Source depth unit is undocumented: excluded from km summaries and depth filters.','Unidad de profundidad no documentada: se excluye de resúmenes y filtros en km.'),abbr:'NRCan · CA'};
  }
  function cards(catalogs,{lang='en',verified=()=>false,active=''}={}){
    const text=both(lang),n=x=>new Intl.NumberFormat(lang).format(x),e=escape;
    return catalogs.map(c=>{const p=profile(c,lang),label=c.label&&words(c.label,lang)||c.id,s=identity(c),selected=isSelected(c,active);
      const left=(c.years[0]-1900)/126*100,width=Math.max(1,(c.years[1]-c.years[0])/126*100);
      const distributor=distributors[c.provider]||c.provider_name;
      const files=c.large?`<a href="${e(c.entry.source_page)}" target="_blank" rel="noopener noreferrer">${text('Provider','Proveedor')} ↗</a><a href="${e(c.manifest_url)}" download>${text('Manifest','Manifiesto')}</a>`:`<a href="${e(c.events_url)}" download>JSON</a><a href="${e(c.manifest_url)}" download>${text('Manifest','Manifiesto')}</a>`;
      const credit=c.large?`<p>${labelled(text('Cite as','Cítese como'),c.entry.citation.map(e).join(' '))}</p>`:'';
      return `<article class="source-card source-contract${selected?' is-active':''}" data-source-card="${e(c.id)}" style="--catalogue-color:${s.color}"><header><span class="source-number">${swatch(s)}${e(s.code)}</span><div><span class="source-provider">${e(distributor)}</span><h3><button type="button" class="source-select-title" data-source-catalog="${e(c.id)}">${e(p.abbr)} ↗</button></h3></div><span class="source-record-total">${n(c.event_count)}<small>${text('source rows','filas de origen')}</small></span></header><p class="source-map-identity">${swatch(s)}${text('Map symbol','Símbolo en el mapa')} · ${e(s.code)}${selected?' · '+text('Active selection','Selección activa'):''}</p><p class="source-role">${e(p.tag)}</p><p class="source-purpose">${e(p.purpose)}</p><div class="source-times"><b>${c.years[0]}–${c.years[1]}</b><span>${e(magnitudes(c,lang))}</span></div><div class="source-timeline" aria-label="${e(label)}"><i style="left:${left}%;width:${width}%"></i></div><div class="source-time-axis"><span>1900</span><span>2026</span></div><dl><div><dt>${text('Seismological use','Uso sismológico')}</dt><dd>${e(p.science)}</dd></div><div><dt>${text('Computational contract','Contrato computacional')}</dt><dd>${e(p.adapter)}</dd></div></dl><p class="source-caution">${e(p.limit)}</p><div class="source-card-controls"><button data-source-catalog="${e(c.id)}">${text('Explore records','Explorar registros')} ↗</button>${files}</div><details class="source-proof"><summary>${verified(c.id)?'✓ '+text('SHA-256 verified in this session','SHA-256 verificado en esta sesión'):text('Preserved package · SHA-256','Paquete conservado · SHA-256')}</summary><code class="hash">${e(c.sha256)}</code><p>${e(label)}</p>${credit}</details></article>`;
    }).join('');
  }
  // A joint view has the four catalogues of North America, or all of them.
  const isSelected=(c,active)=>active===c.id||active==='world-catalogs'||active==='all-catalogs'&&!c.large;
  function inputs(catalogs,lang='en',active=''){
    return catalogs.map(c=>{const p=profile(c,lang),s=identity(c);return `<button type="button" class="workbench-source ${isSelected(c,active)?'is-active':''}" data-workbench-catalog="${escape(c.id)}" aria-pressed="${isSelected(c,active)}" style="--catalogue-color:${s.color}"><span class="workbench-source-name">${swatch(s)}<span class="source-code">${s.code}</span>${escape(p.abbr)}</span><b>${new Intl.NumberFormat(lang).format(c.event_count)}</b><small>${c.years[0]}–${c.years[1]} · ${escape(magnitudes(c,lang))}</small></button>`;}).join('');
  }
  function focus(catalogs,{lang='en',active='',selectedRows=0,selectionLabel='',extent=()=>null,verified=()=>false}={}){
    const t=both(lang),n=v=>new Intl.NumberFormat(lang).format(v),e=escape;
    const c=catalogs.find(c=>c.id===active),members=catalogs.filter(c=>isSelected(c,active)),many=members.some(c=>c.large);
    const count=(k,capital)=>{const word={3:t('three','tres'),4:t('four','cuatro'),5:t('five','cinco'),9:t('nine','nueve')}[k]||String(k);return capital?word[0].toUpperCase()+word.slice(1):word;};
    const total=count(members.length,true),providers=count(new Set(members.map(c=>c.provider)).size);
    if(!c)return `<div class="source-focus-heading"><div><p class="eyebrow">${t('SOURCE IDENTITY','IDENTIDAD DE ORIGEN')}</p><h3>${t('{total} catalogues, {providers} distributors','{total} catálogos, {providers} distribuidores',{total,providers})}</h3></div></div><div class="source-focus-count"><strong>${n(selectedRows)}</strong><span>${t('selected source rows','filas de origen seleccionadas')}</span></div><div class="source-focus-combined">${members.map(c=>{const s=identity(c);return `<span style="--catalogue-color:${s.color}">${swatch(s)}<b>${s.code} ${e(s.label)}</b><small>${n(c.event_count)}</small></span>`;}).join('')}</div><p>${many?t('Each catalogue keeps its original identifiers, period and reported values. The same earthquake can be in several of them: 97 % of the records of the 2011 catalogue of California have their identifier in the 2025 one, and 62 % of those of USGS Mexico in the global one.','Cada catálogo conserva sus identificadores, periodo y valores reportados. Un mismo sismo puede estar en varios: el 97 % de los registros del catálogo de California de 2011 tiene su identificador en el de 2025, y el 62 % de los de USGS México en el global.'):t('Each package keeps its original identifiers, period, reported values and input hashes. Exact USGS ID overlaps retain both source rows.','Cada paquete conserva sus identificadores, periodo, valores reportados y hashes. Las coincidencias exactas de ID USGS retienen ambas filas de origen.')}</p><p class="source-focus-limit">${t('Overlaying records does not create independent physical earthquakes or a homogenized magnitude scale.','Superponer registros no crea sismos físicos independientes ni una escala de magnitud homogénea.')}</p>`;
    const s=identity(c),p=profile(c,lang),time=extent(c.id),dates=time?.first&&time?.last?`${time.first} → ${time.last}`:t('Select this source to inspect its observed interval.','Selecciona esta fuente para consultar su intervalo observado.');
    const idLabel=c.large?t('Original identifier of the provider retained','Identificador original del proveedor conservado'):c.identifier_kind==='derived_row_key'?t('Derived row key; no official event ID supplied','Clave de fila derivada; sin ID oficial suministrado'):t('Original ComCat event identifier retained','Identificador original de evento ComCat conservado');
    const magLabel=c.magnitude_type_status==='not_provided_in_source'?t('Type unreported; not converted to Mw','Tipo no reportado; sin conversión a Mw'):t('Literal reported types retained; no conversion','Tipos reportados literales; sin conversión');
    const depthLabel=c.provider==='usgs'||c.depth_unit==='km'?t('Documented kilometres','Kilómetros documentados'):t('Raw value only; unit undocumented','Sólo valor crudo; unidad no documentada');
    return `<div class="source-focus-heading" style="--catalogue-color:${s.color}"><span class="source-focus-symbol">${swatch(s)}</span><div><p class="eyebrow">${t('ACTIVE CATALOGUE','CATÁLOGO ACTIVO')} · ${s.code}</p><h3>${e(s.label)}</h3><p>${e(root.SeismicI18n?.providerName?.(c, lang) ?? c.provider_name)}</p></div></div><div class="source-focus-count"><strong>${n(selectedRows)}</strong><span>${t('selected of {n} source rows','seleccionadas de {n} filas de origen',{n:n(c.event_count)})}</span></div><p class="source-focus-selection">${e(selectionLabel)}</p><dl class="source-focus-fields"><div><dt>${t('Coverage','Cobertura')}</dt><dd>${e(c.label&&words(c.label,lang)||c.id)} · ${e(magnitudes(c,lang))}</dd></div><div><dt>${t('Record identity','Identidad de fila')}</dt><dd>${idLabel}</dd></div><div><dt>${t('Magnitude type','Tipo de magnitud')}</dt><dd>${magLabel}</dd></div><div><dt>${t('Depth','Profundidad')}</dt><dd>${depthLabel}</dd></div></dl><p class="source-focus-limit">${e(p.limit)}</p><details class="source-focus-proof"><summary>${t('UTC interval and source evidence','Intervalo UTC y evidencia de origen')}</summary><p>${e(dates)}</p><p>${verified(c.id)?'✓ '+t('Package SHA-256 verified in this session','SHA-256 del paquete verificado en esta sesión'):t('Preserved source hash','Hash de origen conservado')}</p><code>${e(c.sha256)}</code>${c.large?`<p>${e(c.entry.note[lang]||c.entry.note.en)}</p><p><b>${t('Cite as','Cítese como')}</b> ${c.entry.citation.map(e).join(' ')}</p><p><b>${t('Terms','Condiciones')}</b> ${e(c.entry.terms[lang]||c.entry.terms.en)}</p><div><a href="${e(c.entry.source_page)}" target="_blank" rel="noopener noreferrer">${t('Provider','Proveedor')} ↗</a>`:`<div><a href="${e(c.events_url)}" download>JSON</a>`}<a href="${e(c.manifest_url)}" download>${t('Manifest','Manifiesto')}</a></div></details>`;
  }
  function intervalPosition(range){
    const start=Date.UTC(1900,0,1),end=Date.UTC(2027,0,1),first=Date.parse(range?.first),last=Date.parse(range?.last);
    if(!Number.isFinite(first)||!Number.isFinite(last)||first>last)return null;
    const left=Math.max(0,Math.min(1,(first-start)/(end-start))),right=Math.max(0,Math.min(1,(last-start)/(end-start)));
    return {left:left*100,width:(right-left)*100,first:range.first,last:range.last};
  }
  function timeline(catalogs,{lang='en',active='',extent=()=>null}={}){
    const t=both(lang),n=v=>new Intl.NumberFormat(lang).format(v),e=escape;
    const axis=[1900,1920,1940,1960,1980,2000,2026].map(year=>`<span style="left:${(Date.UTC(year,0,1)-Date.UTC(1900,0,1))/(Date.UTC(2027,0,1)-Date.UTC(1900,0,1))*100}%">${year}</span>`).join('');
    return `<div class="source-tracks-axis">${axis}</div>`+catalogs.map(c=>{const s=identity(c),range=intervalPosition(extent(c.id)),selected=isSelected(c,active);
      const actual=range?`${range.first.replace('T',' ').replace('Z',' UTC')} → ${range.last.replace('T',' ').replace('Z',' UTC')}`:t('Observed interval available after verified loading','Intervalo observado disponible tras carga verificada');
      return `<button type="button" class="source-track${selected?' is-active':''}" data-source-catalog="${e(c.id)}" style="--catalogue-color:${s.color}" aria-pressed="${selected}"><span class="source-track-heading">${swatch(s)}<b>${s.code} ${e(s.label)}</b><strong>${n(c.event_count)}</strong></span><span class="source-track-plot" aria-label="${e(actual)}"><span class="source-track-grid"></span>${range?`<i style="left:${range.left}%;width:${Math.max(.3,range.width)}%"></i>`:''}</span><span class="source-track-dates">${e(actual)}</span>${c.provider==='ssn'?`<span class="source-track-partial">${t('2026 partial through 6 November','2026 parcial hasta el 6 de noviembre')}</span>`:''}</button>`;
    }).join('')+`<p class="source-tracks-note">${t('Intervals run from the first to last selected recorded origin time, inclusive. They do not imply continuous observations or completeness. Click a track to inspect its real records on the map.','Los intervalos van de la primera a la última hora de origen seleccionada y registrada, incluidas. No implican observación continua ni completitud. Pulsa una pista para consultar sus registros reales en el mapa.')}</p>`;
  }
  const api={profile,cards,inputs,focus,timeline,intervalPosition,identity,identities,markerPath,SHAPES,magnitudes};if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicSourceWorkbench=api;
})(typeof window==='object'?window:globalThis);
