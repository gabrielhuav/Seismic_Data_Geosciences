(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicHistoryExplorer=api;})(typeof globalThis==='object'?globalThis:this,function(){
  'use strict';
  const EARTH_RADIUS_KM=6371.0088, DISTANCE_TOLERANCE_KM=1e-9, NA=['MEX','CAN','USA'], MISSING='__missing__', WORLD='comcat-global', LEAST=7;
  const finite=v=>typeof v==='number'&&Number.isFinite(v),copy=v=>JSON.parse(JSON.stringify(v??null));
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const rowKey=e=>String(e.source_event_id??e.id??e.record_key??'');
  const magType=e=>(e.magType??e.mag_type)||MISSING;
  // The texts of a table {en, es} in the language of the page, which can be another one of i18n.js, and the name of a place there.
  const own=(table,lang)=>globalThis.SeismicI18n?.words?.(table,lang)??(table[lang]||table.en),listed=items=>globalThis.SeismicI18n?.list?.(items,'; ')??items.join('; ');
  const placeLabel=(text,lang)=>globalThis.SeismicI18n?.placeLabel?.(text,lang)??text;
  const placeName=(id,{en,es},lang)=>globalThis.SeismicI18n?.nameOf?.(id,en,es,lang)??(lang==='es'?es:en);
  const year=e=>Number.isInteger(e.year)?e.year:Number(String(e.time??'').slice(0,4));
  const radians=d=>d*Math.PI/180;
  const normLon=d=>((d+180)%360+360)%360-180;
  function validPoint(e){return finite(e.latitude)&&e.latitude>=-90&&e.latitude<=90&&finite(e.longitude)&&e.longitude>=-180&&e.longitude<=180;}
  function haversine(a,b){
    if(!validPoint(a)||!validPoint(b))return null;
    const dlat=radians(b.latitude-a.latitude),dlon=radians(normLon(b.longitude-a.longitude));
    const h=Math.sin(dlat/2)**2+Math.cos(radians(a.latitude))*Math.cos(radians(b.latitude))*Math.sin(dlon/2)**2;
    return EARTH_RADIUS_KM*2*Math.atan2(Math.sqrt(Math.max(0,Math.min(1,h))),Math.sqrt(Math.max(0,1-h)));
  }
  function utcParts(value){
    if(typeof value!=='string')return null;const match=/^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(?:Z|\+00:00)$/.exec(value);if(!match)return null;
    const parsed=Date.parse(match[1]+'Z');if(!Number.isFinite(parsed)||new Date(parsed).toISOString().slice(0,19)!==match[1])return null;
    return {second:match[1],fraction:(match[2]||'').replace(/0+$/,'')};
  }
  function compareUTC(a,b){
    const p=utcParts(a),q=utcParts(b);if(p&&q){const whole=p.second.localeCompare(q.second);if(whole)return whole;const length=Math.max(p.fraction.length,q.fraction.length);return p.fraction.padEnd(length,'0').localeCompare(q.fraction.padEnd(length,'0'));}
    if(p||q)return p?-1:1;return String(a??'').localeCompare(String(b??''));
  }
  const compare=(a,b)=>b.mag-a.mag||compareUTC(a.time,b.time)||rowKey(a).localeCompare(rowKey(b));
  const countries={MEX:{en:'Mexico',es:'México'},CAN:{en:'Canada',es:'Canadá'},USA:{en:'United States',es:'Estados Unidos'}},countryName=(id,lang)=>countries[id]?placeName(id,countries[id],lang):id;
  // Of a country, a state or a catalogue.
  function label(region,lang){if(!region?.label)return region?.id||'';const name=own(region.label,lang);return placeName(region.id,{en:name,es:name},lang);}
  function types(data){return [...new Set(data.events?data.events.map(magType):data.magTypes.map(type=>type.id))].sort((a,b)=>a.localeCompare(b));}
  function usefulType(data,mode='top'){
    const available=types(data);if(available.includes('mww'))return 'mww';
    const counted=new Map(),maxima=new Map();for(const e of data.events)if(finite(e.mag)&&(mode!=='recurrence'||e.mag>=7)){counted.set(magType(e),(counted.get(magType(e))||0)+1);maxima.set(magType(e),Math.max(e.mag,maxima.get(magType(e))??-Infinity));}
    if(mode==='top')return [...available].sort((a,b)=>(maxima.get(b)??-Infinity)-(maxima.get(a)??-Infinity)||(counted.get(b)||0)-(counted.get(a)||0)||a.localeCompare(b))[0]||MISSING;
    return [...available].sort((a,b)=>(counted.get(b)||0)-(counted.get(a)||0)||a.localeCompare(b))[0]||MISSING;
  }
  function defaults(data,mode='top'){
    const years=data.catalog?.years||[1900,2026];
    if(data.large&&mode==='top')return {...combinedDefaults([data]),catalogueId:data.catalog.id};
    return {catalogueId:data.catalog.id,scope:data.large||mode==='recurrence'&&data.catalog.id==='ssn-mx-historical'?'footprint':'NA',admin1:'',yearFrom:years[0],yearTo:years[1],magType:data.large?ALL_TYPES:usefulType(data,mode),minimumMagnitude:LEAST,radiusKm:100,includeOffshore:false,offshoreKm:100};
  }
  function validate(data,raw,mode){
    if(!data?.catalog?.id||!Array.isArray(data.events)&&!(data.large&&mode==='top'))throw Error('HISTORY_SOURCE');
    const f={...defaults(data,mode),...raw},scopes=data.large?['footprint',...data.countries.map(c=>c.id)]:['NA','footprint',...NA];
    if(f.catalogueId!==data.catalog.id||!scopes.includes(f.scope))throw Error('HISTORY_SCOPE');
    const [lo,hi]=data.catalog.years||[1900,2026];
    if(!Number.isInteger(f.yearFrom)||!Number.isInteger(f.yearTo)||f.yearFrom<lo||f.yearTo>hi||f.yearFrom>f.yearTo)throw Error('HISTORY_YEARS');
    if(!types(data).includes(f.magType)&&!(data.large&&f.magType===ALL_TYPES))throw Error('HISTORY_TYPE');
    if(f.admin1&&!data.large&&!NA.includes(f.scope))throw Error('HISTORY_ADMIN1');
    if(f.admin1&&(!data.admin1?.regions?.some(r=>r.id===f.admin1&&r.country_id===f.scope)))throw Error('HISTORY_ADMIN1');
    if(mode==='recurrence'&&(!finite(f.minimumMagnitude)||f.minimumMagnitude<LEAST||f.minimumMagnitude>9||![25,50,100,200].includes(f.radiusKm)||f.offshoreKm!==100||typeof f.includeOffshore!=='boolean'))throw Error('HISTORY_RECURRENCE');
    if(mode==='top'&&f.includeOffshore)throw Error('HISTORY_OFFSHORE_MODE');
    return f;
  }
  function inLandScope(e,f){return f.scope==='footprint'||(f.scope==='NA'?NA.includes(e.country_id):e.country_id===f.scope)&&(!f.admin1||e.admin1_id===f.admin1);}
  function bearing(a,b){const p=radians(a.latitude),q=radians(b.latitude),dl=radians(normLon(b.longitude-a.longitude));return Math.atan2(Math.sin(dl)*Math.cos(q),Math.cos(p)*Math.sin(q)-Math.sin(p)*Math.cos(q)*Math.cos(dl));}
  // Distance to each finite minor great-circle arc, not to its infinite line.
  // Natural Earth polygons are generalized geographic context, not coast surveys.
  function segmentDistance(p,a,b){
    const length=haversine(a,b)/EARTH_RADIUS_KM,ap=haversine(a,p)/EARTH_RADIUS_KM;
    if(length<1e-12||Math.abs(length-Math.PI)<1e-10)return Math.min(haversine(a,p),haversine(b,p));
    const delta=bearing(a,p)-bearing(a,b),along=Math.atan2(Math.sin(ap)*Math.cos(delta),Math.cos(ap));
    if(along<0||along>length)return Math.min(haversine(a,p),haversine(b,p));
    return Math.abs(Math.asin(Math.max(-1,Math.min(1,Math.sin(ap)*Math.sin(delta)))))*EARTH_RADIUS_KM;
  }
  function polygonRings(feature){const g=feature?.geometry;return g?.type==='Polygon'?g.coordinates:g?.type==='MultiPolygon'?g.coordinates.flat():[];}
  // With `within`, only what is that near is measured. No point of a segment is farther from its end than the
  // degrees between both ends, so a segment whose end is beyond that sum cannot be the nearest one.
  function boundaryDistance(e,features,within=Infinity){
    if(!validPoint(e)||!features.length)return null;let nearest=Infinity;const degree=radians(1)*EARTH_RADIUS_KM,{latitude}=e;
    for(const feature of features)for(const ring of polygonRings(feature))for(let i=1;i<ring.length;i++){
      const p=ring[i-1],q=ring[i],reach=(Math.abs(q[0]-p[0])+Math.abs(q[1]-p[1]))*degree+within+1e-6;
      if(Math.abs(q[1]-latitude)*degree>reach)continue;
      const a={latitude:p[1],longitude:p[0]},b={latitude:q[1],longitude:q[0]};
      if(within<Infinity&&haversine(e,b)>reach)continue;
      nearest=Math.min(nearest,segmentDistance(e,a,b));
    }
    return Number.isFinite(nearest)?nearest:null;
  }
  function contextualFeatures(data,f){
    if(f.admin1)return (data.admin1Geometry?.features||[]).filter(g=>g.properties?.admin1_id===f.admin1);
    return (data.geometry?.features||[]).filter(g=>(f.scope==='NA'?NA:[f.scope]).includes(g.properties?.ISO_A3));
  }
  function baseRows(data,f){return data.events.filter(e=>finite(e.mag)&&year(e)>=f.yearFrom&&year(e)<=f.yearTo&&(f.magType===ALL_TYPES||magType(e)===f.magType));}
  function sourceRecord(e,data,extra={}){
    const documented=data.catalog.provider==='usgs'||data.catalog.depth_unit==='km';
    const record={record_key:rowKey(e),identifier_kind:data.catalog.identifier_kind||'source_event_id',time:e.time??null,year:year(e),latitude:finite(e.latitude)?e.latitude:null,longitude:finite(e.longitude)?e.longitude:null,reported_magnitude:e.mag,magnitude_type:magType(e)===MISSING?null:magType(e),depth_km:documented&&finite(e.depth)?e.depth:null,country_id:e.country_id??null,admin1_id:e.admin1_id??null,place:givesPlace(data)?e.place??null:null,...extra};
    originals.set(record,e);return record;
  }
  // The row of each record of a result. California and GeoNet give no text of the place: the page shows the nearest town, which is not in the exports.
  const originals=new WeakMap(),givesPlace=data=>!data.large||data.pack.fields.includes('place');
  // One large catalogue is named with its version, its files and its citation. Its whole description is in the manifest of the site.
  function largeEvidence({catalog:c,hashes}){
    const {files,citation,terms,source_page}=c.entry;
    return {catalogue_id:c.id,provider:c.provider,provider_name:c.provider_name,label:copy(c.label),version:c.snapshot,records:c.event_count,without_magnitude:c.without_magnitude,period:copy(c.coverage_period),smallest_and_largest_magnitude:copy(c.entry.magnitude),
      files:Object.fromEntries(Object.entries(files).map(([name,file])=>[name,{path:'large-catalogues/data/'+file.path,sha256:file.sha256}])),citation:copy(citation),terms:terms.en,source_page,hashes:copy(hashes),
      geography:{regions_sha256:hashes.regions,method:'Land polygons of Natural Earth. Epicentres at sea have the country "outside".'}};
  }
  function inputEvidence(data){return data.large?largeEvidence(data):{catalogue_id:data.catalog.id,provider:data.catalog.provider,catalogue:copy(data.catalog),hashes:copy(data.hashes),geography:copy(data.geographyEvidence)};}
  const commonLimits=[
    'A single preserved catalogue and literal reported magnitude type are used. Magnitude scales are not converted or homogenized.',
    'Results describe available source records in the selected UTC years, not the strongest earthquakes ever or a complete historical population.',
    'Country and subdivision classes use generalized land polygons. Offshore, boundary and unassigned rows remain separate; catalogue footprint is a separate scope.',
    'Derived SSN/NRCan keys identify retained rows rather than official event identifiers. Rows are not proved unique or independent physical earthquakes.',
    'No completeness, fault recurrence, earthquake probability, forecast, ground-shaking hazard, exposure or seismic risk is estimated.'
  ];
  const largeLimits=[
    'One catalogue, with the magnitudes that its provider reports. Values of different magnitude types are compared without converting them.',
    'A record without magnitude never enters and is not taken as zero. Neither does one of the types of event that this site hides at first: only GeoNet has them, such as quarry blasts, and its records without a label stay. Both are counted in left_out.',
    'Results describe the records of one catalogue in the selected UTC years, not the strongest earthquakes ever.',
    'Country and subdivision are the generalized land polygon under the epicentre. Earthquakes at sea belong to none; the catalogue footprint includes them.',
    'Rows are not proved unique or independent physical earthquakes, and nothing is joined with the other catalogues.',
    commonLimits[4]
  ];
  // What never enters in a result of a large catalogue. A limit on the magnitude leaves out the records without one, and none reaches 9.9.
  function leftOut(data,query){
    const own=data.counts(query),eligible=data.counts({...query,magMax:9.9}),every=Object.fromEntries(Object.keys(data.catalog.usual||{}).map(kind=>[kind,'']));
    return {eligible,left_out:{other_event_types:data.counts({...query,...every})-own,without_magnitude:own-eligible}};
  }
  function computeTop(data,filters={}){
    const f=validate(data,filters,'top'),base=baseRows(data,f),selected=base.filter(e=>inLandScope(e,f)).sort(compare),ranked=selected.slice(0,10);
    return {schema:'seismic-historical-top10/1',filters:f,input:inputEvidence(data),counting_unit:'retained source records',eligible_records:selected.length,ranked_records:ranked.map((e,i)=>sourceRecord(e,data,{rank:i+1})),selection:{before_geography:base.length,excluded_by_geography:base.length-selected.length},rule:{rank_limit:10,sort:['reported magnitude descending','UTC time ascending','record key ascending'],ties:'A deterministic maximum of ten rows; not all ties at the tenth value are included.'},limits:[...commonLimits]};
  }
  const ALL_TYPES='__all__',ALL_CATALOGUES='all';
  const cataloguePriority=id=>id==='usgs-na-2020-2025'?0:id==='usgs-mx-historical'?1:2;
  function verifiedUpdate(e){
    return utcParts(e.updated);
  }
  function representative(members){
    if(members.length===1)return members[0];
    const allUpdated=members.every(m=>verifiedUpdate(m.e)!==null);
    return [...members].sort((a,b)=>(allUpdated?compareUTC(b.e.updated,a.e.updated):0)||cataloguePriority(a.data.catalog.id)-cataloguePriority(b.data.catalog.id)||a.data.catalog.id.localeCompare(b.data.catalog.id))[0];
  }
  function combinedDefaults(datasets){
    const years=datasets.length?datasets.flatMap(d=>d.catalog.years||[1900,2026]):[1900,2026];
    return {catalogueId:ALL_CATALOGUES,scope:'footprint',admin1:'',yearFrom:Math.min(...years),yearTo:Math.max(...years),magType:ALL_TYPES,includeOffshore:false};
  }
  function computeCombinedTop(datasets,raw={}){
    if(!Array.isArray(datasets)||!datasets.length||datasets.some(d=>!d?.catalog?.id||!Array.isArray(d.events)))throw Error('HISTORY_SOURCE');
    if(new Set(datasets.map(d=>d.catalog.id)).size!==datasets.length)throw Error('HISTORY_SOURCE');
    const f={...combinedDefaults(datasets),...raw},selectedDatasets=f.catalogueId===ALL_CATALOGUES?datasets:datasets.filter(d=>d.catalog.id===f.catalogueId);
    if(!selectedDatasets.length||!['footprint','NA',...NA].includes(f.scope)||f.includeOffshore)throw Error('HISTORY_SCOPE');
    const years=selectedDatasets.flatMap(d=>d.catalog.years||[1900,2026]);
    if(!Number.isInteger(f.yearFrom)||!Number.isInteger(f.yearTo)||f.yearFrom>f.yearTo||f.yearFrom<Math.min(...years)||f.yearTo>Math.max(...years))throw Error('HISTORY_YEARS');
    if(f.magType!==ALL_TYPES&&!selectedDatasets.some(d=>types(d).includes(f.magType)))throw Error('HISTORY_TYPE');
    if(f.admin1&&(!NA.includes(f.scope)||!selectedDatasets.some(d=>d.admin1?.regions?.some(r=>r.id===f.admin1&&r.country_id===f.scope))))throw Error('HISTORY_ADMIN1');
    const groups=new Map(),seen=new Set();let sourceRows=0;
    for(const data of selectedDatasets)for(const e of data.events){
      const originalKey=rowKey(e),qualified=data.catalog.id+'~'+originalKey;if(!originalKey||seen.has(qualified))throw Error('HISTORY_DUPLICATE_KEY');seen.add(qualified);sourceRows++;
      const originalUSGS=data.catalog.provider==='usgs'&&(data.catalog.identifier_kind||'source_event_id')==='source_event_id';
      const groupKey=originalUSGS?'usgs-original:'+originalKey:'source-row:'+qualified;
      if(!groups.has(groupKey))groups.set(groupKey,[]);groups.get(groupKey).push({e,data,qualified});
    }
    const ranked=[];let groupedUSGS=0,collapsed=0,eligibleRecords=0;
    const rankingCompare=(a,b)=>compare(a.e,b.e)||a.qualified.localeCompare(b.qualified);
    for(const members of groups.values()){
      if(members.length>1){groupedUSGS++;collapsed+=members.length-1;}
      const chosen=representative(members),e=chosen.e;
      // Resolve the representative before attribute predicates; magnitude and
      // region never choose which retained source version is ranked.
      if(finite(e.mag)&&year(e)>=f.yearFrom&&year(e)<=f.yearTo&&(f.magType===ALL_TYPES||magType(e)===f.magType)&&inLandScope(e,f)){
        eligibleRecords++;
        // Keep all counting and identity resolution, but only ten ordered
        // candidates. Equal comparisons retain original traversal order.
        if(ranked.length===10&&rankingCompare(chosen,ranked[9].chosen)>=0)continue;
        const position=ranked.findIndex(other=>rankingCompare(chosen,other.chosen)<0),candidate={chosen,members};
        if(position<0)ranked.push(candidate);else ranked.splice(position,0,candidate);
        if(ranked.length>10)ranked.pop();
      }
    }
    const provenance=m=>({...sourceRecord(m.e,m.data),catalogue_id:m.data.catalog.id,provider:m.data.catalog.provider,qualified_record_key:m.qualified,reported_update_utc:m.e.updated??null,update_utc_valid:verifiedUpdate(m.e)!==null,hashes:copy(m.data.hashes),geography:copy(m.data.geographyEvidence)});
    return {schema:'seismic-combined-reported-top10/1',filters:f,input:{catalogues:selectedDatasets.map(inputEvidence)},counting_unit:'source records with identical original USGS identifiers grouped only',source_catalogue_count:selectedDatasets.length,source_records:sourceRows,grouped_candidate_records:groups.size,identical_usgs_ids_grouped:groupedUSGS,collapsed_usgs_source_rows:collapsed,eligible_records:eligibleRecords,
      ranked_records:ranked.map(({chosen,members},i)=>({...sourceRecord(chosen.e,chosen.data),rank:i+1,record_key:chosen.qualified,source_record_key:rowKey(chosen.e),catalogue_id:chosen.data.catalog.id,provider:chosen.data.catalog.provider,reported_update_utc:chosen.e.updated??null,provenance:members.map(provenance)})),
      rule:{rank_limit:10,sort:['reported magnitude descending','UTC time ascending','source key ascending','catalogue-qualified key ascending'],utc_comparison:'Validate calendar whole seconds in explicit UTC (Z or +00:00); compare the decimal fraction exactly with zero padding, without millisecond truncation. Missing or invalid origin timestamps sort after valid ones.',ties:'At most ten rows; ties at the tenth value are not all included.',usgs_identity:'Only identical, original USGS identifiers across the retained USGS catalogues are grouped. Derived keys and cross-agency matches are never merged.',representative:'Resolve before filters: newest updated UTC only when every grouped source row has a valid explicit UTC update. Otherwise, or on equal update times: USGS North America before USGS Mexico, then catalogue ID. Magnitude never chooses the representative.',magnitude:'Reported numerical values and exact types are preserved without magnitude conversion, scale homogenization or source-accuracy assessment.',provenance:'Every ranked row retains all grouped source alternatives, their reported values, source keys, catalogue hashes and geographic evidence.'},
      limits:['Largest reported numerical magnitudes in these selected archives; not a magnitude-homogeneous Mw ranking or the strongest earthquakes ever.','The four archives have different geographic windows and observation periods; they do not supply every historical North American earthquake.','Different agencies can contain the same physical earthquake. No SSN/USGS or NRCan/USGS reconciliation is attempted; cross-agency repetitions may occupy multiple ranks.','Grouping identical original USGS IDs preserves all alternatives and chooses a reproducible representative; it does not validate its physical measurements.','Country and subdivision selection uses the representative row\'s generalized terrestrial class. Footprint preserves archived offshore and other land classes without assigning nationality.','No completeness, event independence, earthquake prediction, hazard, exposure or risk is estimated.']};
  }
  // The same list for one large catalogue. Its columns count and choose, without going through its rows one by one.
  function computeLargeTop(data,raw={}){
    const f=validate(data,raw,'top'),query={country:f.scope==='footprint'?'':f.scope,admin1:f.admin1,yearFrom:f.yearFrom,yearTo:f.yearTo,magType:f.magType===ALL_TYPES?'':f.magType},{id,provider,event_count}=data.catalog,{eligible,left_out}=leftOut(data,query);
    return {schema:'seismic-large-reported-top10/1',filters:f,input:{catalogues:[inputEvidence(data)]},counting_unit:'retained source records',source_catalogue_count:1,source_records:event_count,eligible_records:eligible,left_out,
      ranked_records:data.top(query,10).map((e,i)=>{const record=sourceRecord(e,data);return Object.assign(record,{rank:i+1,record_key:id+'~'+record.record_key,source_record_key:record.record_key,catalogue_id:id,provider,reported_update_utc:null,provenance:[]});}),
      rule:{rank_limit:10,sort:['reported magnitude descending','UTC time ascending','source key ascending'],ties:'At most ten rows; ties at the tenth value are not all included.',magnitude:'Reported values, with four decimals at most, and exact types, without magnitude conversion, scale homogenization or source-accuracy assessment.',place:givesPlace(data)?'Text of the provider.':'The provider gives no text of the place.'},
      limits:[...largeLimits]};
  }
  function combinedCSV(result){
    const quote=v=>{if(v===null||v===undefined)return '';const s=String(v);return /[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;};
    const fields=['section','rank','record_key','catalogue_id','provider','source_record_key','time_utc','reported_update_utc','latitude','longitude','reported_magnitude','magnitude_type','depth_km','country_id','admin1_id','place','value'];
    const rows=[fields,['evidence','','','','','','','','','','','','','','','',evidenceOf(result)]];
    for(const e of result.ranked_records){rows.push(['record',e.rank,e.record_key,e.catalogue_id,e.provider,e.source_record_key,e.time,e.reported_update_utc,e.latitude,e.longitude,e.reported_magnitude,e.magnitude_type,e.depth_km,e.country_id,e.admin1_id,e.place,'']);for(const p of e.provenance)rows.push(['provenance',e.rank,p.qualified_record_key,p.catalogue_id,p.provider,p.record_key,p.time,p.reported_update_utc,p.latitude,p.longitude,p.reported_magnitude,p.magnitude_type,p.depth_km,p.country_id,p.admin1_id,p.place,JSON.stringify({hashes:p.hashes,geography:p.geography,update_utc_valid:p.update_utc_valid})]);}
    return rows.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
  }
  // `left_out` only exists in the results of the large catalogues.
  const evidenceOf=({schema,filters,input,left_out,rule,limits})=>JSON.stringify({schema,filters,input,left_out,rule,limits});
  function computeRecurrence(data,filters={}){
    const f=validate(data,filters,'recurrence'),base=baseRows(data,f).filter(e=>e.mag>=f.minimumMagnitude),land=base.filter(e=>inLandScope(e,f));
    const features=f.includeOffshore&&f.scope!=='footprint'?contextualFeatures(data,f):[],selected=[];
    if(f.includeOffshore&&f.scope!=='footprint'&&!features.length)throw Error('HISTORY_GEOMETRY');
    for(const e of base){
      if(inLandScope(e,f)){selected.push({e,scope_basis:'land_class',distance_to_land_km:null});continue;}
      // Proximity only adds unassigned offshore/boundary rows. It never annexes a
      // record already assigned to a different country or subdivision.
      const unassigned=!e.country_id||['outside','boundary','invalid'].includes(e.country_id);
      const unassignedAdmin=f.admin1&&e.country_id===f.scope&&String(e.admin1_id||'').startsWith('admin1-');
      if(f.includeOffshore&&f.scope!=='footprint'&&(unassigned||unassignedAdmin)){
        const distance=boundaryDistance(e,features,f.offshoreKm);if(distance!==null&&distance<=f.offshoreKm+DISTANCE_TOLERANCE_KM)selected.push({e,scope_basis:'nearby_unassigned_context',distance_to_land_km:distance});
      }
    }
    const valid=selected.filter(x=>validPoint(x.e)).sort((a,b)=>compare(a.e,b.e));
    const seen=new Set();for(const x of valid){if(!rowKey(x.e)||seen.has(rowKey(x.e)))throw Error('HISTORY_DUPLICATE_KEY');seen.add(rowKey(x.e));}
    const pairs=[],participating=new Set();
    for(let i=0;i<valid.length;i++)for(let j=i+1;j<valid.length;j++){
      const distance=haversine(valid[i].e,valid[j].e);if(distance<=f.radiusKm+DISTANCE_TOLERANCE_KM){pairs.push({pair_no:pairs.length+1,record_a:rowKey(valid[i].e),record_b:rowKey(valid[j].e),distance_km:distance});participating.add(rowKey(valid[i].e));participating.add(rowKey(valid[j].e));}
    }
    pairs.sort((a,b)=>a.distance_km-b.distance_km||a.record_a.localeCompare(b.record_a)||a.record_b.localeCompare(b.record_b));pairs.forEach((p,i)=>p.pair_no=i+1);
    return {schema:'seismic-historical-proximity/1',filters:f,input:inputEvidence(data),counting_unit:'retained source records',eligible_records:selected.length,located_records:valid.length,nearby_unassigned_records:selected.filter(x=>x.scope_basis==='nearby_unassigned_context').length,paired_records:participating.size,pair_count:pairs.length,records:valid.map(x=>sourceRecord(x.e,data,{scope_basis:f.scope==='footprint'?'catalogue_footprint':x.scope_basis,distance_to_land_km:x.distance_to_land_km,in_proximity_pair:participating.has(rowKey(x.e))})),pairs,selection:{before_geography:base.length,land_records:land.length,excluded_by_geography:base.length-selected.length,invalid_or_missing_coordinates:selected.length-valid.length},...(data.large?{left_out:leftOut(data,{}).left_out}:{}),rule:{distance:'great-circle haversine',earth_radius_km:EARTH_RADIUS_KM,threshold_inclusive:true,numeric_tolerance_km:DISTANCE_TOLERANCE_KM,distance_comparison:'Pair and nearby-context predicates use distance_km <= threshold_km + numeric_tolerance_km before display rounding. The absolute 1e-9 km (one micrometre) tolerance stabilizes floating-point boundary comparisons only; it is not geographic or epicentral uncertainty.',pair_rule:'Every unordered pair of distinct source keys within radiusKm using the declared numerical boundary tolerance; no transitive groups.',time_rule:'UTC year interval only; aftershocks and same-day records are retained, without declustering or independence claims.',nearby_context:f.includeOffshore?{distance_km:100,method:'Minimum spherical point-to-minor-great-circle-segment distance to selected generalized polygon boundaries. Existing country/admin1 classes are preserved; this is contextual proximity, not a reassignment.'}:null},limits:[...(data.large?largeLimits:commonLimits),'A pair means two nearby reported epicentres in this archive, not the same rupture, a verified repeating earthquake, a causal sequence or a danger zone.','Links apply only to direct pairs. Two endpoints linked through a third record need not lie within the chosen radius.','A location without selected pairs is not demonstrated safe; archive coverage and a short time window can omit large historical earthquakes.']};
  }
  function csv(result){
    if(/^seismic-(combined|large)-reported-top10\/1$/.test(result.schema))return combinedCSV(result);
    const quote=v=>{if(v===null||v===undefined)return '';const s=String(v);return /[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;};
    const fields=['section','rank_or_pair','record_key','record_b','time_utc','latitude','longitude','reported_magnitude','magnitude_type','depth_km','country_id','admin1_id','distance_km','scope_basis','distance_to_land_km','place','value'];
    const evidence=Array(fields.length).fill('');evidence[0]='evidence';evidence[fields.length-1]=evidenceOf(result);
    const rows=[fields,evidence];
    for(const e of result.ranked_records||result.records)rows.push(['record',e.rank??'',e.record_key,'',e.time,e.latitude,e.longitude,e.reported_magnitude,e.magnitude_type,e.depth_km,e.country_id,e.admin1_id,'',e.scope_basis??'',e.distance_to_land_km??'',e.place,'']);
    for(const p of result.pairs||[])rows.push(['pair',p.pair_no,p.record_a,p.record_b,'','','','','','','','',p.distance_km,'','','','']);
    return rows.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n';
  }
  // Where a map of the world begins: after the widest stretch of longitudes without records, so that both sides of 180° stay together.
  function firstLongitude(longitudes){
    const sorted=[...new Set(longitudes)].sort((a,b)=>a-b);if(!sorted.length)return -180;
    let first=sorted[0],widest=first+360-sorted[sorted.length-1];
    for(let i=1;i<sorted.length;i++)if(sorted[i]-sorted[i-1]>widest){widest=sorted[i]-sorted[i-1];first=sorted[i];}
    return first;
  }
  // Reuse the main map's pure, continuous antimeridian transformation. These
  // are display copies; query coordinates, geographic classes and exports stay raw.
  function displayGeometry(source,transform){
    if(!source)return source;
    if(source.type==='FeatureCollection')return {...source,features:source.features.map(feature=>displayGeometry(feature,transform))};
    if(source.type==='Feature')return {...source,geometry:displayGeometry(source.geometry,transform)};
    if(!transform?.displayPolygon)return copy(source);
    if(source.type==='Polygon')return {...source,coordinates:transform.displayPolygon(source.coordinates)};
    if(source.type==='MultiPolygon')return {...source,coordinates:source.coordinates.map(rings=>transform.displayPolygon(rings))};
    if(source.type==='LineString')return {...source,coordinates:transform.displayPolygon([source.coordinates])[0]};
    if(source.type==='MultiLineString')return {...source,coordinates:source.coordinates.map(line=>transform.displayPolygon([line])[0])};
    return copy(source);
  }
  const text={en:{topTitle:'The largest records in your selection',topIntro:'Choose a catalogue, a region and a reported magnitude type. Trace the ten largest available records back to their source.',recTitle:'Where do large historical records lie close together?',recIntro:'Explore direct pairs of reported M ≥ 7 epicentres. A nearby pair is an observation in an archive, not an estimate of future danger.',topEyebrow:'HISTORICAL TOP 10',recEyebrow:'HISTORICAL PROXIMITY · DESCRIPTIVE',catalogue:'Source catalogue',scope:'Region or country',north:'North America · Mexico, Canada and USA land classes',footprint:'The whole catalogue · land and sea',state:'State / province with records',allStates:'All land subdivisions',type:'Literal magnitude type',missing:'Not reported',from:'First UTC year',to:'Last UTC year',min:'Reported M at least',radius:'Pair distance at most',offshore:'Include nearby unassigned / offshore records within 100 km of the selected land boundary',run:'Update result',loading:'Loading and verifying the preserved source package…',retry:'Try again',noData:'No records match these criteria. Try another period, region or magnitude type.',noPairs:'No direct pair meets these criteria. This does not establish that the region is safe.',topCount:'ranked records',eligible:'matching source records',pairs:'direct pairs',participants:'records in a pair',single:'single-source selection',map:'Selected historical epicentres',mapNote:'Local Natural Earth context · no live feed. Markers are source records. Rank labels may be offset; leader lines end at the original epicentres.',rank:'Rank',date:'Origin time · UTC',mag:'Reported M',place:'Source place / land class',record:'Source key',open:'Open record',csv:'Download CSV',json:'Download JSON and evidence',evidence:'Criteria, provenance and interpretation',coverage:'Available coverage',notComplete:'The archive is limited to this package. These are not the strongest earthquakes ever, and a zero is not proof of no physical earthquakes.',typeLimit:'One source and one literal magnitude type per result. No magnitude-scale conversion.',landLimit:'Country/state selections use approximate land polygons. Offshore records are separate; choose the whole catalogue to see them.',unknownLimit:'The source does not document a magnitude type. This result is a ranking of its reported numbers, not a homogeneous Mw ranking.',pairA:'First record',pairB:'Second record',distance:'Epicentral distance',directOnly:'Each link is one direct pair within the radius. Links do not define a fault, rupture, recurrence interval or transitive cluster.',coastNote:'The optional 100 km context uses distance to generalized land-polygon boundaries and retains the original geographic class. It does not assign offshore events to a jurisdiction.',shown:'records shown on map',noMap:'Map unavailable; the complete computed rows remain in the table and downloads.',invalid:'Review the selected years, source and magnitude type before updating.',unassigned:'offshore / unassigned',more:'Inspect every selected record',pairsTable:'Direct nearby pairs',timeline:'Selected records through time',sourceRows:'Source rows, not independently verified earthquakes',resultStale:'Criteria changed. Update the result to apply them.',geometry:'The geographic context could not be verified. Try loading this catalogue again.'},es:{topTitle:'Los mayores registros de tu selección',topIntro:'Elige un catálogo, una región y un tipo de magnitud reportado. Sigue los diez mayores registros disponibles hasta su fuente.',recTitle:'¿Dónde hay grandes registros históricos próximos?',recIntro:'Explora pares directos de epicentros con M reportada ≥ 7. Un par próximo es una observación del archivo, no una estimación de peligro futuro.',topEyebrow:'TOP 10 HISTÓRICO',recEyebrow:'PROXIMIDAD HISTÓRICA · DESCRIPTIVA',catalogue:'Catálogo de origen',scope:'Región o país',north:'Norteamérica · clases terrestres de México, Canadá y USA',footprint:'Todo el catálogo · tierra y mar',state:'Estado / provincia con registros',allStates:'Todas las subdivisiones terrestres',type:'Tipo literal de magnitud',missing:'No reportado',from:'Primer año UTC',to:'Último año UTC',min:'M reportada al menos',radius:'Distancia máxima del par',offshore:'Incluir registros sin asignación / marinos a 100 km o menos del límite terrestre seleccionado',run:'Actualizar resultado',loading:'Cargando y verificando el paquete de origen conservado…',retry:'Reintentar',noData:'No hay registros con estos criterios. Prueba otro periodo, región o tipo de magnitud.',noPairs:'Ningún par directo cumple estos criterios. Esto no demuestra que la región sea segura.',topCount:'registros clasificados',eligible:'filas de origen coincidentes',pairs:'pares directos',participants:'registros en un par',single:'selección de una fuente',map:'Epicentros históricos seleccionados',mapNote:'Contexto local Natural Earth · sin datos en vivo. Los símbolos son filas de origen. Los rótulos pueden desplazarse; las líneas terminan en los epicentros originales.',rank:'Puesto',date:'Hora de origen · UTC',mag:'M reportada',place:'Lugar de origen / clase terrestre',record:'Clave de origen',open:'Abrir registro',csv:'Descargar CSV',json:'Descargar JSON y evidencia',evidence:'Criterios, procedencia e interpretación',coverage:'Cobertura disponible',notComplete:'El archivo se limita a este paquete. No son los mayores sismos de toda la historia, y un cero no demuestra ausencia de sismos físicos.',typeLimit:'Una fuente y un tipo literal de magnitud por resultado. No se convierten escalas.',landLimit:'País y estado se seleccionan mediante polígonos terrestres aproximados. Los registros marinos quedan separados; elige todo el catálogo para verlos.',unknownLimit:'La fuente no documenta el tipo de magnitud. Se clasifican sus números reportados, sin afirmar homogeneidad Mw.',pairA:'Primer registro',pairB:'Segundo registro',distance:'Distancia epicentral',directOnly:'Cada enlace representa un par directo dentro del radio. No define una falla, ruptura, intervalo de recurrencia ni un grupo transitivo.',coastNote:'El contexto opcional de 100 km usa distancia a límites terrestres generalizados y conserva la clase geográfica original. No asigna eventos marinos a una jurisdicción.',shown:'registros mostrados en el mapa',noMap:'Mapa no disponible; las filas calculadas completas siguen en la tabla y las descargas.',invalid:'Revisa los años, la fuente y el tipo de magnitud antes de actualizar.',unassigned:'mar / sin asignar',more:'Consultar todos los registros seleccionados',pairsTable:'Pares directos próximos',timeline:'Los registros seleccionados en el tiempo',sourceRows:'Filas de origen, sin validar como sismos independientes',resultStale:'Cambiaste los criterios. Actualiza el resultado para aplicarlos.',geometry:'No se pudo verificar el contexto geográfico. Intenta cargar este catálogo de nuevo.'}};
  // The words of the list of the four together, and of the large catalogues in the same panel.
  const topText={
    en:{title:'Largest reported magnitudes in these archives',intro:'Four available catalogues load from the start. Country and state changes update the result automatically.',all:'All catalogues',allTypes:'All reported types',advanced:'Advanced · type and period',auto:'Automatic result',mixed:'Reported numbers use different scales and coverage: this is not a homogeneous Mw ranking or the ten strongest earthquakes ever.',coverageNote:'Archived rows only: USGS North America 2020–2025; USGS Mexico and SSN 1900–2026 partial; NRCan 1985–2019. For example, the 1964 Alaska earthquake is not included.',catalogueSingular:'source catalogue',cataloguePlural:'source catalogues',source:'Source / reported type',alternatives:'Inspect provenance and alternative values',overlap:'Identical original USGS IDs are grouped; possible cross-agency repetitions remain separate.',loadingAll:'Loading and verifying every selected catalogue…',failed:'Not every selected catalogue could be verified. Retry to obtain a complete result.',candidate:'records after grouping only identical USGS IDs',fit:'Fit records',footprint:'Everything archived · land and sea',
      mexico:'Mexico detail',ranked:'All ranked records',locator:'Continental locator',overview:'North American overview',outside:'Outside the detail: rank {list}. Blue frame: Mexico detail.',detail:'Geographic detail: {shown}/{all} ranked records in the Mexico area. The overview retains all; the Top 10 is unchanged. Only red dots are epicentres; numbered badges are labels linked to those points.',whole:'Overview of all ranked records. Only red dots are epicentres.'},
    es:{title:'Las mayores magnitudes reportadas en estos archivos',intro:'Cuatro catálogos disponibles desde el inicio. Cambia país o estado y el resultado se actualiza.',all:'Todos los catálogos',allTypes:'Todos los tipos reportados',advanced:'Opciones avanzadas · tipo y periodo',auto:'Resultado automático',mixed:'Son números reportados de escalas y coberturas diferentes: no un ranking Mw homogéneo ni los diez mayores sismos de toda la historia.',coverageNote:'Sólo filas archivadas: USGS Norteamérica 2020–2025; USGS México y SSN 1900–2026 parcial; NRCan 1985–2019. No incluye, por ejemplo, el sismo de Alaska de 1964.',catalogueSingular:'catálogo de origen',cataloguePlural:'catálogos de origen',source:'Fuente / tipo reportado',alternatives:'Consultar procedencias y valores alternos',overlap:'Los IDs originales USGS idénticos se agrupan; posibles coincidencias entre agencias siguen separadas.',loadingAll:'Cargando y verificando todos los catálogos seleccionados…',failed:'No se pudieron verificar todos los catálogos seleccionados. Reintenta para obtener un resultado completo.',candidate:'registros tras agrupar solo IDs USGS idénticos',fit:'Ajustar registros',footprint:'Todo lo archivado · tierra y mar',
      mexico:'Detalle de México',ranked:'Todos los clasificados',locator:'Localizador continental',overview:'Vista general de Norteamérica',outside:'Fuera del detalle: puesto {list}. Marco azul: detalle de México.',detail:'Detalle geográfico: {shown}/{all} registros clasificados en el entorno de México. El recuadro conserva todos; el Top 10 no cambia. Sólo los puntos rojos son epicentros; los números son etiquetas conectadas a esos puntos.',whole:'Vista general de todos los registros. Sólo los puntos rojos son epicentros.'}
  };
  // The words for the large catalogues; those above are true for the other four.
  const largeText={
    en:{four:'North America',five:'Large catalogues · each one is downloaded when you choose it',joint:'The four of North America',whole:'The whole catalogue · land and sea',allTypes:'All its magnitude types',every:'All types',noTypes:'This catalogue does not give the magnitude type',noType:'Not given by this catalogue',
      loading:'Downloading and checking {name}…',progress:'Progress of the download',bytes:'{loaded} of {total} MB',cancel:'Cancel',cancelled:'Download cancelled. You are still in the previous view.',failed:'{name} could not be loaded.',retry:'Try again',
      coverage:'{name}: {n} records from {from} to {to} (UTC), with magnitudes from {least} to {most}.',land:'A country or a state is the land under the epicentre, with approximate outlines. Earthquakes at sea belong to none: they are in the whole catalogue and in “Outside land polygons”.',
      leftTypes:'records of other types, such as quarry blasts ({n})',leftNone:'records without magnitude ({n})',town:'The place is the nearest town of a list of this site; the provider gives none.',cite:'Cite as',terms:'Terms of use',page:'Page of the provider ↗',
      more:'The other five are larger: each one is downloaded when you choose it.',nine:'There is no joint list of the nine: it would repeat the same earthquake with several magnitudes. The ten largest of the nine are those of world ComCat.',openWorld:'Open world ComCat',
      matching:'records meet these criteria',matchingOne:'record meets these criteria',rankedOne:'ranked record',left:'Left out with these criteria: {list}.',mixed:'These are the numbers that this catalogue gives, of different magnitude types and without converting them: not a homogeneous ranking, nor the ten largest earthquakes in history.',one:'Only records whose magnitude is of type {type}, as this catalogue gives them: not the ten largest earthquakes in history.',untyped:'The catalogue does not give the magnitude type of these records. Their numbers are ordered as they are: not the ten largest earthquakes in history.',
      places:'Country or region · with its records of M ≥ 7',leftWhole:'Left out of the whole catalogue: {list}.',typeLimit:'A single catalogue, with its magnitudes as it gives them, without converting scales.',single:'Only one record meets these criteria, and a pair needs two.',few:'Only {n} records meet these criteria: too few to say anything about how close large earthquakes are.',
      outlines:'Loading the outlines of the country…',noOutlines:'The outlines of the country could not be loaded. Update the result to try again.',shownOne:'1 record shown on map',pairOne:'direct pair',nearest:'Nearest town',inPair:'In at least one pair',inNone:'In no pair',linked:'Direct pair',around:'{n} km around a record',pairNote:'Local Natural Earth context · no live feed. Markers are source records, larger with the reported magnitude.',years:'The years go from {from} to {to}, and the first cannot be later than the last.',least:'The smallest magnitude of this panel goes from 7 to 9.',ashore:'Only epicentres on land: an earthquake at sea, even beside the coast, is in the whole catalogue and not in a country.',plates:'The long lines are the plate boundaries of the PB2002 model, a static geological context.'},
    es:{four:'Norteamérica',five:'Catálogos grandes · cada uno se descarga al elegirlo',joint:'Los cuatro de Norteamérica',whole:'Todo el catálogo · tierra y mar',allTypes:'Todos sus tipos de magnitud',every:'Todos los tipos',noTypes:'Este catálogo no da el tipo de magnitud',noType:'Este catálogo no lo da',
      loading:'Descargando y comprobando {name}…',progress:'Avance de la descarga',bytes:'{loaded} de {total} MB',cancel:'Cancelar',cancelled:'Descarga cancelada. Sigues en la vista anterior.',failed:'No se pudo cargar {name}.',retry:'Reintentar',
      coverage:'{name}: {n} registros del {from} al {to} (UTC), con magnitudes de {least} a {most}.',land:'El país y el estado son el terreno bajo el epicentro, con contornos aproximados. Los sismos en el mar no pertenecen a ninguno: están en todo el catálogo y en «Fuera de polígonos terrestres».',
      leftTypes:'registros de otros tipos, como voladuras de cantera ({n})',leftNone:'registros sin magnitud ({n})',town:'El lugar es el pueblo más cercano de una lista de este sitio; el proveedor no da ninguno.',cite:'Cítese como',terms:'Condiciones de uso',page:'Página del proveedor ↗',
      more:'Los otros cinco son más grandes: cada uno se descarga al elegirlo.',nine:'No hay lista conjunta de los nueve: repetiría el mismo sismo con varias magnitudes. Los diez mayores de los nueve son los de ComCat mundial.',openWorld:'Abrir ComCat mundial',
      matching:'registros cumplen estos criterios',matchingOne:'registro cumple estos criterios',rankedOne:'registro clasificado',left:'Con estos criterios quedan fuera: {list}.',mixed:'Son los números que da este catálogo, de tipos de magnitud distintos y sin convertirlos: no es una clasificación homogénea ni los diez mayores sismos de toda la historia.',one:'Solo registros con magnitud de tipo {type}, tal como los da este catálogo: no son los diez mayores sismos de toda la historia.',untyped:'El catálogo no da el tipo de magnitud de estos registros. Se ordenan sus números tal como están: no son los diez mayores sismos de toda la historia.',
      places:'País o región · con sus registros de M ≥ 7',leftWhole:'De todo el catálogo quedan fuera: {list}.',typeLimit:'Un solo catálogo, con sus magnitudes tal como las da, sin convertir escalas.',single:'Solo un registro cumple estos criterios, y un par necesita dos.',few:'Solo {n} registros cumplen estos criterios: son muy pocos para decir algo sobre la cercanía de los grandes sismos.',
      outlines:'Cargando los contornos del país…',noOutlines:'No se pudieron cargar los contornos del país. Actualiza el resultado para intentarlo de nuevo.',shownOne:'1 registro mostrado en el mapa',pairOne:'par directo',nearest:'Pueblo más cercano',inPair:'En al menos un par',inNone:'En ningún par',linked:'Par directo',around:'{n} km alrededor de un registro',pairNote:'Contexto local Natural Earth · sin datos en vivo. Los símbolos son filas de origen, más grandes con la magnitud reportada.',years:'Los años van de {from} a {to}, y el primero no puede ser posterior al último.',least:'La magnitud mínima de este panel va de 7 a 9.',ashore:'Solo epicentros en tierra: un sismo en el mar, aunque esté junto a la costa, está en todo el catálogo y no en un país.',plates:'Las líneas largas son los límites de placas del modelo PB2002, un contexto geológico estático.'}
  };
  const say=(words,values)=>words.replace(/\{(\w+)\}/g,(_,name)=>values[name]),SHORT={usgs:'ComCat',scedc:'SCEDC',geonet:'GeoNet'};
  const option=([id,title],chosen)=>'<option value="'+esc(id)+'"'+(id===chosen?' selected':'')+'>'+esc(title)+'</option>';
  // The controls are written again after some changes: the keyboard stays in its control or, if this is gone, goes to the menu of catalogues.
  function rewrite(element,html){
    const active=document.activeElement,held=active&&element.contains?.(active)&&(active.dataset.history||'catalogueId');element.innerHTML=html;
    if(held)element.querySelector('[data-history="'+held+'"]')?.focus({preventScroll:true});
  }
  // What both panels do with the large catalogues.
  function largeTools(element,options,lang,n){
    const l=()=>own(largeText,lang()),all=()=>options.getLarge?.()||[],find=id=>all().find(c=>c.id===id),q=s=>element.querySelector(s);
    const nameOf=c=>(c?.large?(SHORT[c.provider]||c.provider_name)+' · ':'')+label(c,lang()),sized=c=>nameOf(c)+(options.sizeNote?.(c)||''),openWorld=()=>l().openWorld+(options.sizeNote?.(find(WORLD))||'');
    return {l,all,find,nameOf,openWorld,
      menu(older,chosen){
        const list=items=>items.map(item=>option(item,chosen)).join('');
        return '<select data-history="catalogueId">'+(all().length?'<optgroup label="'+esc(l().four)+'">'+list(older)+'</optgroup><optgroup label="'+esc(l().five)+'">'+list(all().map(c=>[c.id,sized(c)]))+'</optgroup>':list(older))+'</select>';
      },
      // A catalogue may have been opened in another part of the page: its size is no longer shown. And their list may have arrived after the panel was written.
      refreshMenu(write){for(const c of all()){const item=q('[data-history="catalogueId"] option[value="'+c.id+'"]');if(!item)return write();item.textContent=sized(c);}const button=q('[data-open-world]');if(button)button.textContent=openWorld();},
      // The places of a catalogue, in the order of Explore: the three countries of North America, the sea, and then by name.
      places(data,count){
        const first=['MEX','USA','CAN','outside'],order=id=>(first.indexOf(id)+first.length+1)%(first.length+1);
        return [['footprint',l().whole],...data.countries.map(c=>[c.id,label(c,lang())+' · '+n(count(c),0)]).sort((a,b)=>order(a[0])-order(b[0])||a[1].localeCompare(b[1],lang()))];
      },
      // The first sentence of the note of GeoNet ends with the filter of Explore, which these panels do not have: they say how many records are left out.
      coverage(c){const {start_utc,end_inclusive_utc}=c.coverage_period,[least,most]=c.entry.magnitude,whole=own(c.entry.note,lang()),note=c.entry.note.en.includes('; these types start unchecked')?whole.replace(/[;；][^.。]*/,''):whole;return say(l().coverage,{name:nameOf(c),n:n(c.event_count,0),from:start_utc.slice(0,10),to:end_inclusive_utc.slice(0,10),least:n(least),most:n(most)})+' '+note;},
      leftOut(words,{other_event_types:types,without_magnitude:none}){const list=[types&&say(l().leftTypes,{n:n(types,0)}),none&&say(l().leftNone,{n:n(none,0)})].filter(Boolean);return list.length?say(words,{list:listed(list)}):'';},
      // What is wrong in the fields that are written by hand.
      invalid(years,error,words){
        const key={HISTORY_YEARS:'years',HISTORY_RECURRENCE:'least'}[error.message],[from,to]=years||[],year=name=>Number(q('[data-history="'+name+'"]')?.value),inside=v=>Number.isInteger(v)&&v>=from&&v<=to;
        const wrong=key==='least'?'minimumMagnitude':key==='years'?inside(year('yearFrom'))?'yearTo':'yearFrom':'';
        q('[data-history="'+wrong+'"]')?.setAttribute?.('aria-invalid','true');q('.history-status')?.classList?.add?.('is-error');
        return years&&key?say(l()[key],{from,to}):words;
      },
      valid(){for(const name of ['yearFrom','yearTo','minimumMagnitude'])q('[data-history="'+name+'"]')?.removeAttribute?.('aria-invalid');q('.history-status')?.classList?.remove?.('is-error');},
      credit(c){const {citation,terms,source_page}=c.entry;return '<p><b>'+l().cite+'</b><br>'+citation.map(esc).join('<br>')+'</p><p><b>'+l().terms+'</b><br>'+esc(own(terms,lang()))+'</p><p><a href="'+esc(source_page)+'" target="_blank" rel="noopener">'+l().page+'</a></p>';},
      // The figures of a download are beside the status and not in it, so that a screen reader does not say every one.
      bar:'<div class="history-download" hidden><progress max="1" value="0"></progress><span></span><button type="button"></button></div>',
      showDownload(c,loaded,cancel){
        const box=q('.history-download'),progress=box.querySelector('progress'),button=box.querySelector('button');box.hidden=false;progress.value=loaded/c.bytes;progress.setAttribute('aria-label',l().progress);
        box.querySelector('span').textContent=say(l().bytes,{loaded:(loaded/1e6).toLocaleString(lang(),{minimumFractionDigits:1,maximumFractionDigits:1}),total:n(c.bytes/1e6,1)});button.textContent=l().cancel;button.onclick=cancel;
      },
      showFailure(c,error,retry){const status=q('.history-status'),button=document.createElement('button');status.textContent=say(l().failed,{name:nameOf(c)})+' '+(options.failureText?.(error)||'')+' ';button.type='button';button.textContent=l().retry;button.addEventListener('click',retry);status.append(button);}
    };
  }
  // A map takes the size of its box around the same centre, and only while it is seen: the box of a closed panel has no size.
  function settle(map){if(!map)return;const {clientWidth,clientHeight}=map.getContainer?.()||{};if(!clientWidth||!clientHeight)return;
    // Leaflet goes back inside the limits with an animation, which would end after the next frame has been chosen and undo it: here it is immediate.
    const inside=map.panInsideBounds;if(inside)map.panInsideBounds=(limits,options)=>inside.call(map,limits,{animate:false,...options});
    map.invalidateSize({pan:true,animate:false});if(inside)map.panInsideBounds=inside;
  }
  // Until the reader moves it, the map is also fitted again.
  function follow(map,fit){
    for(const [name,key] of [['in','zoomIn'],['out','zoomOut']]){const button=map.getContainer?.()?.querySelector?.('.leaflet-control-zoom-'+name),word=window.SeismicI18n?.t?.(key);if(button&&word){button.title=word;button.setAttribute('aria-label',word);}}
    const box=map.getContainer?.();if(!box||typeof ResizeObserver!=='function')return {fitted(){}};
    const size=()=>box.clientWidth+'x'+box.clientHeight;let moved=false,last=size();
    map.on('movestart zoomstart',()=>{moved=true;});
    const seen=new ResizeObserver(()=>{if(!box.clientWidth||!box.clientHeight||size()===last)return;last=size();const own=!moved;settle(map);if(own)fit();});
    seen.observe(box);map.on('unload',()=>seen.disconnect());return {fitted(){moved=false;}};
  }
  // The map of a large catalogue: the whole world, with the outlines of the site. The records stay together, also across 180°.
  function worldMap(container,rows,{files,lang,color,scope,admin1,plates,towns}){
    const L=window.L,first=firstLongitude(rows.map(e=>e.longitude)),point=e=>[e.latitude,first+((e.longitude-first)%360+360)%360],middle=rows.length?L.latLngBounds(rows.map(point)).getCenter().lng:0;
    const map=L.map(container,{scrollWheelZoom:false,trackResize:false,zoomSnap:.25,maxBounds:[[-85.05,middle-180],[85.05,middle+180]]});
    // Before the first view: afterwards the change would be a slow zoom, which ends later than the one to the records and undoes it.
    // The whole world has to fit in the width. In quarters: Leaflet would round it up and leave records outside.
    const least=()=>map.setMinZoom(Math.floor(4*Math.log2(Math.max(map.getSize().x,256)/256))/4);least();map.setView([0,middle],1).on('resize',least);
    const pane=(name,level)=>{const own=map.createPane(name);own.style.zIndex=level;return own;},ground=pane('historyGround',250);
    const world=window.SeismicWorldMap.create({map,files,panes:{ground,events:ground,top:pane('historyNames',350)},styleOf:()=>({}),colour:name=>color(name,''),getLanguage:lang,towns});
    // The panel draws the records itself. The view of densities is the quickest way to draw none.
    world.setDisplay('density');world.show([]);world.setCountry(scope==='footprint'?'':scope).catch(()=>{});world.setState(admin1);if(plates)world.setPlates(plates);
    map.on('layeradd layerremove',({type,layer})=>{if(layer instanceof L.TileLayer)world.setBase(type==='layeradd'?'tiles':'local');});
    map.attributionControl.addAttribution('Natural Earth · public domain'+(plates?' · PB2002 · Bird (2003) · Ahlenius / Nordpil / csterling · ODC-BY 1.0':''));L.control.scale({imperial:false,maxWidth:140}).addTo(map);
    const tools=window.SeismicMapTools?.install(map,{getLanguage:lang,placeAt:latlng=>world.placeAt(latlng)||{}});
    // In a small map, the box that follows the pointer would hide a third of the world.
    if(Math.min(map.getSize().x,map.getSize().y)<500)tools?.control.remove();
    return {map,world,point};
  }
  // A stop counts at once, also when the file has come and only the outlines of the plates are missing.
  const unlessStopped=(signal,work)=>Promise.race([work,new Promise((_,no)=>{signal.onabort=()=>no(new DOMException('Stopped','AbortError'));})]);
  // The boxes in the corners of the map would hide some records: these go beside each box, or below or above it, where they are larger. Not when they need the whole world,
  // nor when a small map has no room left between the boxes: Leaflet would answer with its largest zoom.
  function fitClear(map,points,maxZoom){
    if(!points.length)return;
    const L=window.L,bounds=L.latLngBounds(points),frame=map.getContainer(),[left,right]=['left','right'].map(side=>frame.querySelector('.leaflet-top.leaflet-'+side)),key=frame.querySelector('.tectonic-key');
    const starts=[[left.offsetWidth+30,right.offsetHeight+30],[30,left.offsetHeight+30]],ends=key?[[key.offsetWidth+40,50],[40,key.offsetHeight+60]]:[[40,50]];
    const size=map.getSize(),roomy=([start,end])=>size.x-start[0]-end[0]>=60&&size.y-start[1]-end[1]>=60;
    const zoom=([start,end])=>map.getBoundsZoom(bounds,false,L.point(start).add(end)),[best]=starts.flatMap(start=>ends.map(end=>[start,end])).filter(roomy).sort((a,b)=>zoom(b)-zoom(a));
    map.fitBounds(bounds,{maxZoom,animate:false,...(best&&zoom(best)>map.getMinZoom()&&{paddingTopLeft:best[0],paddingBottomRight:best[1]})});
  }
  // Where a record is in the maps of North America, which leave the Pacific to the left.
  const olderPoint=e=>{const move=window.SeismicMapGeometry?.displayLongitude;return [e.latitude,move?move(e.longitude):e.longitude>0?e.longitude-360:e.longitude];};
  function mountCombinedTop(element,options={}){
    let datasets=[],filters=null,result=null,map=null,frame=null,overviewMap=null,detailFocus=true,disposed=false,pending=true,loadingPromise=null,request=0,timer=null,advancedOpen=false,loadFailed=false,world=null,point=olderPoint,stop=null,kept=null,loaded=0,cancelled=false;
    const cache=new Map(),lang=()=>options.getLanguage?.()||'en',q=s=>element.querySelector(s),n=(v,d=2)=>finite(v)?v.toLocaleString(lang(),{maximumFractionDigits:d}):'—';
    const tools=largeTools(element,options,lang,n),chosen=()=>tools.find(filters?.catalogueId),large=()=>datasets[0]?.large?datasets[0]:null;
    const catalogs=()=>options.getCatalogs?.()||[],catalogLabel=tools.nameOf,regionLabel=id=>label(datasets[0]?.admin1?.regions?.find(r=>r.id===id),lang())||id;
    function tx(){return {...own(text,lang()),...own(topText,lang()),...largeWords()};}
    // With a large catalogue, the words that are only true for the other four give way to its own.
    function largeWords(){
      const c=chosen(),l=tools.l();if(!c)return tools.all().length?{all:l.joint}:{};
      const untyped=c.magnitude_type_status||filters.magType===MISSING;
      return {all:l.joint,footprint:l.whole,allTypes:c.magnitude_type_status?l.noType:l.every,coverageNote:tools.coverage(c),...(result?.eligible_records===1?{candidate:l.matchingOne,topCount:l.rankedOne}:{candidate:l.matching}),landLimit:l.land,overlap:'',...(large()&&!givesPlace(large())&&{place:l.nearest}),mixed:untyped?l.untyped:filters.magType===ALL_TYPES?l.mixed:say(l.one,{type:filters.magType}),loadingAll:say(l.loading,{name:tools.nameOf(c)})};
    }
    function sourceStyle(id){return (typeof window!=='undefined'?window.SeismicSourceWorkbench?.identity?.(id):null)||{catalogue_id:id,color:({'usgs-na-2020-2025':'#2563eb','usgs-mx-historical':'#7c3aed','nrcan-ca-historical':'#c28112','ssn-mx-historical':'#0d9471'})[id]||'#64748b',shape:'circle',code:''};}
    function swatch(id){const s=sourceStyle(id);return '<i class="source-swatch shape-'+esc(s.shape)+'" style="--catalogue-color:'+esc(s.color)+'" aria-hidden="true"></i>';}
    function select(name,items,value,off=false){return '<select data-history="'+name+'"'+(off?' disabled':'')+'>'+items.map(item=>option(item,value)).join('')+'</select>';}
    function initial(){return combinedDefaults(catalogs().map(catalog=>({catalog})));}
    function scopeOptions(){
      const data=large(),t=tx();if(data)return tools.places(data,c=>c.n);
      return [['footprint',t.footprint],...(chosen()?[]:[['NA',t.north],...NA.map(id=>[id,countryName(id,lang())])])];
    }
    function stateOptions(){
      if(large())return large().admin1.regions.filter(r=>r.country_id===filters.scope).map(r=>[r.id,label(r,lang())+' · '+n(r.n,0)]).sort((a,b)=>a[1].localeCompare(b[1],lang()));
      const counts=new Map();for(const data of datasets)for(const e of data.events)if(e.country_id===filters.scope&&e.admin1_id)counts.set(e.admin1_id,(counts.get(e.admin1_id)||0)+1);
      return (datasets[0]?.admin1?.regions||[]).filter(r=>r.country_id===filters.scope&&counts.has(r.id)).sort((a,b)=>label(a,lang()).localeCompare(label(b,lang()),lang())).map(r=>[r.id,label(r,lang())]);
    }
    function markup(){
      if(disposed)return;destroyMap();filters??=initial();const t=tx(),l=tools.l(),c=chosen(),untyped=!!c?.magnitude_type_status,total=new Map((large()?.magTypes||[]).map(type=>[type.id,' · '+n(type.n,0)]));
      const allTypes=untyped?[]:[...new Set(datasets.flatMap(types))].sort(),waiting=!!c&&!datasets.length,off=waiting?' disabled':'';
      const states=stateOptions();if(datasets.length&&filters.admin1&&!states.some(([id])=>id===filters.admin1))filters.admin1='';
      element.classList.add('history-explorer','history-top-auto');
      rewrite(element,'<div class="history-heading"><div><p class="history-eyebrow">'+t.topEyebrow+'</p><h2>'+t.title+'</h2><p>'+t.intro+(tools.all().length?' '+l.more:'')+'</p></div><span class="history-source-badge">'+t.auto+'</span></div><div class="history-controls history-top-controls"><label>'+t.catalogue+tools.menu([[ALL_CATALOGUES,t.all],...catalogs().map(c=>[c.id,catalogLabel(c)])],filters.catalogueId)+'</label><label>'+t.scope+select('scope',scopeOptions(),filters.scope,waiting)+'</label><label class="history-admin-label"'+(!(c?states.length:NA.includes(filters.scope))?' hidden':'')+'>'+t.state+select('admin1',[['',t.allStates],...states],filters.admin1)+'</label></div><details class="history-top-advanced"'+(advancedOpen?' open':'')+'><summary>'+t.advanced+'</summary><div class="history-controls"><label>'+t.type+select('magType',[[ALL_TYPES,t.allTypes],...allTypes.map(type=>[type,(type===MISSING?t.missing:type)+(total.get(type)||'')])],filters.magType,waiting||untyped)+'</label><div class="history-years"><label>'+t.from+'<input data-history="yearFrom" type="number" step="1" value="'+filters.yearFrom+'"'+off+'></label><label>'+t.to+'<input data-history="yearTo" type="number" step="1" value="'+filters.yearTo+'"'+off+'></label></div></div></details>'+(filters.catalogueId===ALL_CATALOGUES&&tools.find(WORLD)?'<div class="world-offer"><span>'+l.nine+'</span><button type="button" data-open-world>'+esc(tools.openWorld())+'</button></div>':'')+'<p class="history-status" role="status" aria-live="polite"></p>'+tools.bar+'<p class="history-coverage">'+esc(t.coverageNote)+'</p><div class="history-output"></div>');
      q('.history-top-advanced').addEventListener('toggle',()=>advancedOpen=q('.history-top-advanced').open);
      q('[data-history="catalogueId"]').addEventListener('change',()=>{const catalogueId=q('[data-history="catalogueId"]').value;try{filters=read();}catch(error){}filters={...filters,catalogueId,magType:ALL_TYPES};load(catalogueId);});
      // For the page it is a change as those of the menus, with which it leaves the figure of the article.
      q('[data-open-world]')?.addEventListener('click',({currentTarget})=>{currentTarget.dispatchEvent(new Event('change'));filters=initial();load(WORLD);});
      q('[data-history="scope"]').addEventListener('change',()=>{filters={...read(),admin1:''};markup();run();});
      for(const control of element.querySelectorAll('[data-history]'))if(!['catalogueId','scope'].includes(control.dataset.history))control.addEventListener(control.tagName==='INPUT'?'input':'change',()=>{pending=true;for(const b of element.querySelectorAll('[data-history-download]'))b.disabled=true;clearTimeout(timer);timer=setTimeout(run,control.tagName==='INPUT'?180:0);});
      if(loadFailed&&c)tools.showFailure(c,loadFailed,()=>load(c.id));
      else if(loadFailed){q('.history-status').textContent=t.failed;const retry=document.createElement('button');retry.textContent=t.retry;retry.addEventListener('click',()=>load(filters.catalogueId));q('.history-status').append(retry);}
      else if(loadingPromise){q('.history-status').textContent=t.loadingAll;if(c)tools.showDownload(c,loaded,()=>stop.abort());}
      if(result&&!pending)render();if(cancelled)q('.history-status').textContent=l.cancelled;
    }
    function read(){
      const a=q('[data-history="yearFrom"]').value,b=q('[data-history="yearTo"]').value;
      if(!a.trim()||!b.trim())throw Error('HISTORY_YEARS');
      return {...filters,scope:q('[data-history="scope"]').value,admin1:q('[data-history="admin1"]').value,catalogueId:q('[data-history="catalogueId"]').value,magType:q('[data-history="magType"]').value,yearFrom:Number(a),yearTo:Number(b)};
    }
    function run(){
      if(disposed||!datasets.length||loadingPromise)return;
      cancelled=false;tools.valid();try{filters=read();result=large()?computeLargeTop(large(),filters):computeCombinedTop(datasets,filters);pending=false;q('.history-status').textContent='';render();}
      catch(error){pending=true;result=null;destroyMap();q('.history-output').innerHTML='';const years=datasets.flatMap(d=>d.catalog.years);q('.history-status').textContent=tools.invalid(chosen()?.years||[Math.min(...years),Math.max(...years)],error,tx().invalid);}
    }
    function scopeTitle(){return filters.scope==='footprint'?tx().footprint:filters.scope==='NA'?tx().north:(label(large()?.countries.find(c=>c.id===filters.scope),lang())||countryName(filters.scope,lang()))+(filters.admin1?' / '+regionLabel(filters.admin1):'');}
    function place(row){return placeLabel(row.place,lang())||large()&&originals.get(row)?.place||regionLabel(row.admin1_id)||row.country_id||tx().unassigned;}
    function openRecord(row){const data=datasets.find(d=>d.catalog.id===row.catalogue_id),original=data?.large?originals.get(row):data?.events.find(e=>rowKey(e)===row.source_record_key);if(original)options.onOpenRecord?.(original,data.catalog.id);}
    function render(){
      if(!result)return;destroyMap();const t=tx(),l=tools.l(),c=chosen(),rows=result.ranked_records,notes=c?[t.mixed,/^(footprint|outside|boundary)$/.test(filters.scope)?'':l.ashore,tools.leftOut(l.left,result.left_out),givesPlace(large())?'':l.town]:[t.mixed,t.overlap];
      const provenance=e=>c?'':'<details class="history-top-provenance"><summary>'+t.alternatives+' ('+e.provenance.length+')</summary>'+e.provenance.map(p=>'<p>'+swatch(p.catalogue_id)+'<b>'+esc(catalogLabel(datasets.find(d=>d.catalog.id===p.catalogue_id)?.catalog))+'</b> · '+n(p.reported_magnitude)+' '+esc(p.magnitude_type||t.missing)+'<br>'+esc(p.record_key)+' · '+esc(p.time||'')+'<br>'+esc(p.reported_update_utc||'')+'</p>').join('')+'</details>';
      q('.history-output').innerHTML='<div class="history-applied"><strong>'+esc(scopeTitle())+'</strong><span>'+filters.yearFrom+'–'+filters.yearTo+' UTC</span><span>'+(c?swatch(c.id)+esc(catalogLabel(c)):result.source_catalogue_count+' '+(result.source_catalogue_count===1?t.catalogueSingular:t.cataloguePlural))+'</span></div><p class="history-meaning">'+esc(notes.filter(Boolean).join(' '))+'</p><div class="history-observation"><div class="history-focus"><div class="history-metric"><b>'+rows.length+'</b><span>'+t.topCount+'</span><small>'+n(result.eligible_records,0)+' '+t.candidate+'</small></div><div class="history-rank-chart">'+rows.map(e=>'<div><span>'+String(e.rank).padStart(2,'0')+'</span><div><b>'+esc(place(e))+'</b><small>'+swatch(e.catalogue_id)+esc(e.time?.slice(0,10)||'')+' · '+esc(e.magnitude_type||t.missing)+'</small><i style="width:'+Math.max(0,e.reported_magnitude/10*100)+'%;background:'+esc(sourceStyle(e.catalogue_id).color)+'"></i></div><strong>'+n(e.reported_magnitude)+'</strong></div>').join('')+'</div></div><article class="history-map-card"><div><h3>'+t.map+'</h3><div class="history-map-actions"><button class="history-detail">'+t.mexico+'</button><button class="history-fit">'+t.ranked+'</button></div></div><div class="history-map-wrap"><div class="history-map" role="region" aria-label="'+t.map+'"></div><aside class="history-overview" hidden><b>'+t.locator+'</b><small class="history-overview-purpose"></small><div class="history-overview-map" role="region" aria-label="'+t.overview+'"></div></aside></div><p class="history-map-scope"></p><p>'+t.mapNote+'</p></article></div>'+(!rows.length?'<p class="history-empty">'+t.noData+'</p>':'<div class="history-table-scroll" tabindex="0"><table><thead><tr><th>'+t.rank+'</th><th>'+t.date+'</th><th>'+t.mag+'</th><th>'+t.source+'</th><th>'+t.place+'</th><th>'+t.record+'</th></tr></thead><tbody>'+rows.map(e=>'<tr><td class="history-rank">'+e.rank+'</td><td>'+esc(e.time?.replace('T',' ')||'')+'</td><td class="history-mag">'+n(e.reported_magnitude)+'<small>'+esc(e.magnitude_type||t.missing)+'</small></td><td>'+swatch(e.catalogue_id)+'<b>'+esc(catalogLabel(datasets.find(d=>d.catalog.id===e.catalogue_id)?.catalog))+'</b>'+provenance(e)+'</td><td>'+esc(place(e))+'</td><td><button class="history-record-link" data-open-top="'+e.rank+'">'+esc(e.source_record_key)+'</button></td></tr>').join('')+'</tbody></table></div>')+'<div class="history-downloads"><button data-history-download="csv">↓ '+t.csv+'</button><button data-history-download="json">↓ '+t.json+'</button><p>'+t.sourceRows+'</p></div><details class="history-evidence"><summary>'+t.evidence+'</summary><p>'+t.landLimit+'</p>'+(c?tools.credit(c):'')+'<pre>'+esc(JSON.stringify({filters:result.filters,input:result.input,rule:result.rule,selection:{source_records:result.source_records,left_out:result.left_out,grouped_candidate_records:result.grouped_candidate_records,identical_usgs_ids_grouped:result.identical_usgs_ids_grouped,eligible_records:result.eligible_records},limits:result.limits},null,2))+'</pre></details>';
      for(const button of element.querySelectorAll('[data-open-top]'))button.addEventListener('click',()=>openRecord(rows[Number(button.dataset.openTop)-1]));
      for(const button of element.querySelectorAll('[data-history-download]'))button.addEventListener('click',()=>download(button.dataset.historyDownload));
      q('.history-fit').addEventListener('click',()=>{detailFocus=false;fit();});q('.history-detail').addEventListener('click',()=>{detailFocus=true;fit();});renderMap();
    }
    function renderMap(){
      if(!result||disposed)return;const L=typeof window!=='undefined'?window.L:null,container=q('.history-map');if(!container)return;if(!L){container.textContent=tx().noMap;return;}if(!container.clientWidth)return;
      try{const transform=window.SeismicMapGeometry,styles=window.getComputedStyle(document.documentElement),color=(key,fallback)=>styles.getPropertyValue(key).trim()||fallback;
        container.style.backgroundColor=color('--map-ocean','#dcece9');
        if(large())({map,world,point}=worldMap(container,result.ranked_records.filter(validPoint),{files:options.getFiles(),lang,color,...filters,towns:large().pack?.entry?.places}));
        else{point=olderPoint;map=L.map(container,{scrollWheelZoom:false,trackResize:false,worldCopyJump:true,zoomSnap:.25,zoomControl:true,attributionControl:true}).setView([38,-105],3);
        if(datasets[0]?.geometry)L.geoJSON(displayGeometry(datasets[0].geometry,transform),{style:{color:color('--map-boundary','#6b8992'),weight:1,fillColor:color('--map-land','#dce8e7'),fillOpacity:.9},interactive:false}).addTo(map);
        window.SeismicMapTools?.addCountryLabels?.(map,datasets[0]?.geometry,lang());
        if(datasets[0]?.admin1Geometry&&NA.includes(filters.scope))L.geoJSON(displayGeometry(datasets[0].admin1Geometry,transform),{filter:f=>f.properties?.country_id===filters.scope,style:f=>({color:color('--map-boundary','#6b8992'),weight:f.properties?.admin1_id===filters.admin1?2:1,fillOpacity:0}),interactive:false}).addTo(map);
        map.attributionControl.addAttribution('Natural Earth · public domain');L.control.scale({imperial:false,maxWidth:140}).addTo(map);
        window.SeismicMapTools?.install(map,{getLanguage:lang,geometry:typeof datasets!=='undefined'?datasets[0]?.geometry:data.geometry,getAdmin1:()=>typeof datasets!=='undefined'?datasets[0]?.admin1Geometry:data.admin1Geometry});}
        const rankedMarkers=[];for(const e of result.ranked_records){if(!validPoint(e))continue;const style=sourceStyle(e.catalogue_id),longitude=point(e)[1];
          const labelHtml='<span style="--catalogue-color:'+esc(style.color)+'">'+swatch(e.catalogue_id)+'<b>'+e.rank+'</b></span>';const rankedMarker=L.marker([e.latitude,longitude],{icon:L.divIcon({className:'history-top-rank-marker',html:labelHtml,iconSize:[34,34],iconAnchor:[17,17]})}).addTo(map).bindTooltip('<b>#'+e.rank+' · M '+n(e.reported_magnitude)+' '+esc(e.magnitude_type||tx().missing)+'</b><br>'+esc(catalogLabel(datasets.find(d=>d.catalog.id===e.catalogue_id)?.catalog))+'<br>'+esc(e.time||'')+'<br>'+esc(place(e))).on('click',()=>openRecord(e));rankedMarkers.push({marker:rankedMarker,point:[e.latitude,longitude],html:labelHtml});
        }frame=follow(map,fit);fit();window.SeismicMapTools?.declutterRanks(map,rankedMarkers);requestAnimationFrame(()=>settle(map));
      }catch(error){console.error('Top map initialization',error);destroyMap();container.textContent=tx().noMap;}
    }
    function detailRows(){return (result?.ranked_records||[]).filter(e=>validPoint(e)&&e.latitude>=12&&e.latitude<=33&&e.longitude>=-118&&e.longitude<=-86);}
    function fit(){
      if(!map||!result)return;const L=window.L,transform=window.SeismicMapGeometry,rows=result.ranked_records.filter(validPoint),regional=large()?[]:detailRows(),available=regional.length>1&&regional.length<rows.length&&['NA','footprint'].includes(filters.scope),detail=available&&detailFocus;
      q('.history-detail').hidden=!available;q('.history-overview').hidden=!detail;const outside=rows.filter(e=>!regional.includes(e));q('.history-overview-purpose').textContent=say(tx().outside,{list:listed(outside.map(e=>'#'+e.rank+' · '+place(e)))});
      const points=(detail?regional:rows).map(point);
      if(large())fitClear(map,points,8);else if(points.length){let bounds=L.latLngBounds(points);if(detail)bounds.extend([14,-107]).extend([25,-90]);else if(['NA','footprint'].includes(filters.scope))bounds.extend([74,-52]).extend([12,-118]);map.fitBounds(bounds.pad(.02),{padding:[35,35],maxZoom:8,animate:false});}
      frame?.fitted();
      q('.history-map-scope').textContent=detail?say(tx().detail,{shown:regional.length,all:rows.length}):tx().whole;
      if(detail){if(!overviewMap){const box=q('.history-overview-map');overviewMap=L.map(box,{trackResize:false,zoomControl:false,attributionControl:false,scrollWheelZoom:false,dragging:false,keyboard:false,doubleClickZoom:false,touchZoom:false,zoomSnap:.25}).setView([45,-110],1);L.geoJSON(displayGeometry(datasets[0].geometry,transform),{interactive:false,style:{color:'#6b8992',weight:.6,fillColor:'#e5e9df',fillOpacity:1}}).addTo(overviewMap);L.rectangle([[14,-107],[25,-90]],{color:'#176d99',weight:2,fill:false,interactive:false}).addTo(overviewMap);for(const e of rows){const point=[e.latitude,transform?.displayLongitude?transform.displayLongitude(e.longitude):e.longitude];L.circleMarker(point,{radius:4,color:'#fff',weight:1,fillColor:'#a32232',fillOpacity:1}).addTo(overviewMap).bindTooltip('#'+e.rank+' · M '+n(e.reported_magnitude));if(outside.includes(e))L.marker(point,{interactive:false,icon:L.divIcon({className:'history-overview-rank',html:'<b>#'+e.rank+'</b>',iconSize:[36,28],iconAnchor:[18,38]})}).addTo(overviewMap);} }overviewMap.invalidateSize({pan:true,animate:false});overviewMap.fitBounds(L.latLngBounds(rows.map(e=>[e.latitude,transform?.displayLongitude?transform.displayLongitude(e.longitude):e.longitude])).extend([74,-52]).extend([12,-118]),{padding:[8,8],animate:false});}
    }
    function destroyMap(){world?.hide();world=null;if(overviewMap){overviewMap.remove();overviewMap=null;}if(map){map.remove();map=null;}}
    function download(format){if(!result||pending)return;const value=format==='csv'?csv(result):JSON.stringify({...result,created_utc:new Date().toISOString()},null,2),url=URL.createObjectURL(new Blob([value],{type:format==='csv'?'text/csv;charset=utf-8':'application/json;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='historical-top10-'+filters.catalogueId+'.'+format;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
    async function load(id=ALL_CATALOGUES){
      // The last choice counts: it stops the download of the one before. The last complete list is kept for a download that is cancelled.
      const own=++request;stop?.abort();const {signal}=stop=new AbortController();if(result)kept={datasets,result};
      pending=true;result=null;loadFailed=false;cancelled=false;loaded=0;filters??=initial();filters.catalogueId=id;datasets=[];
      const wanted=id===ALL_CATALOGUES?catalogs():[...catalogs(),...tools.all()].filter(c=>c.id===id);if(!wanted.length)return;
      const onProgress=bytes=>{if(own===request&&loadingPromise){loaded=bytes;tools.showDownload(chosen(),loaded,()=>stop.abort());}};
      // The panel is written first: the question before a download gives the focus back to the menu that it finds.
      const active=(async()=>{try{
        await null;
        const packs=await unlessStopped(signal,Promise.all(wanted.map(async c=>{if(cache.has(c.id))return cache.get(c.id);const d=await options.loadData(c.id,{signal,onProgress});if(d?.catalog?.id!==c.id)throw Error('HISTORY_SOURCE');cache.set(c.id,d);return d;})));
        if(disposed||own!==request)return;datasets=packs;const range=combinedDefaults(packs);filters={...filters,yearFrom:range.yearFrom,yearTo:range.yearTo};if(!scopeOptions().some(([scope])=>scope===filters.scope))filters.scope='footprint';loadingPromise=null;markup();run();return copy(result);
      }catch(error){
        if(disposed||own!==request)return;loadingPromise=null;
        if(error?.name==='AbortError'){if(!kept)return load();({datasets,result}=kept);filters={...result.filters};pending=false;cancelled=true;markup();return copy(result);}
        datasets=[];result=null;loadFailed=error||true;markup();
      }})();
      loadingPromise=active;markup();return active;
    }
    function refreshLanguage(){if(datasets.length&&!loadingPromise){try{filters=read();}catch(error){}}markup();}
    markup();
    return {
      // The list as it opens: the four catalogues together, without filters nor the message of a cancelled download.
      restore(){const first=initial();if(filters&&(cancelled||Object.keys(first).some(name=>filters[name]!==first[name]))){filters=first;load();}},
      activate(){tools.refreshMenu(refreshLanguage);if(loadFailed&&chosen())return Promise.resolve(null);if(result&&!pending){if(!map)renderMap();requestAnimationFrame(()=>settle(map));return Promise.resolve(copy(result));}return loadingPromise||load(filters?.catalogueId||ALL_CATALOGUES);},refreshLanguage,refreshAppearance(){destroyMap();renderMap();},dispose(){disposed=true;request++;stop?.abort();clearTimeout(timer);destroyMap();element.innerHTML='';},getResult:()=>pending?null:copy(result)};
  }
  function mount(element,options={}){
    if(options.mode!=='recurrence')return mountCombinedTop(element,options);
    const mode=options.mode==='recurrence'?'recurrence':'top';let data=null,filters=null,result=null,map=null,frame=null,layers=null,disposed=false,request=0,pending=false,world=null,point=olderPoint,wanted='',loading=null,failed=null,stop=null,kept=null,loaded=0,cancelled=false,turn=0;
    const lang=()=>options.getLanguage?.()||'en',t=()=>own(text,lang()),n=(v,d=2)=>finite(v)?v.toLocaleString(lang(),{maximumFractionDigits:d}):'—';
    const catalogs=()=>options.getCatalogs?.()||[],tools=largeTools(element,options,lang,n),catalogLabel=tools.nameOf;
    // The large catalogue that is shown, or on its way.
    const chosen=()=>tools.find(wanted||data?.catalog.id);
    const regionLabel=id=>label(data?.admin1?.regions?.find(r=>r.id===id),lang())||id;
    const q=s=>element.querySelector(s);
    function select(name,items,value){return '<select data-history="'+name+'">'+items.map(item=>option(item,value)).join('')+'</select>';}
    function scopeOptions(){
      const near=new Map();if(!chosen())return [['NA',t().north],...NA.map(id=>[id,countryName(id,lang())]),['footprint',t().footprint]];if(!data)return [['footprint',tools.l().whole]];
      for(const e of data.events)near.set(e.country_id,(near.get(e.country_id)||0)+1);return tools.places(data,c=>near.get(c.id)||0);
    }
    function writeMarkup(){
      if(disposed)return;destroyMap();const tx=t(),cs=catalogs(),shown=wanted||filters?.catalogueId||cs.find(c=>c.id==='usgs-na-2020-2025')?.id||cs[0]?.id||'';
      element.classList.add('history-explorer');rewrite(element,'<div class="history-heading"><div><p class="history-eyebrow">'+tx[mode==='top'?'topEyebrow':'recEyebrow']+'</p><h2>'+tx[mode==='top'?'topTitle':'recTitle']+'</h2><p>'+tx[mode==='top'?'topIntro':'recIntro']+'</p></div><span class="history-source-badge">'+tx.single+'</span></div><div class="history-controls"><label>'+tx.catalogue+tools.menu(cs.map(c=>[c.id,catalogLabel(c)]),shown)+'</label><label>'+(chosen()?tools.l().places:tx.scope)+select('scope',scopeOptions(),filters?.scope||'NA')+'</label><label class="history-admin-label">'+tx.state+select('admin1',[['',tx.allStates]],filters?.admin1||'')+'</label><label>'+tx.type+select('magType',[],filters?.magType||'')+'</label><div class="history-years"><label>'+tx.from+'<input data-history="yearFrom" type="number" step="1" value="'+esc(filters?.yearFrom??'')+'"></label><label>'+tx.to+'<input data-history="yearTo" type="number" step="1" value="'+esc(filters?.yearTo??'')+'"></label></div>'+(mode==='recurrence'?'<label>'+tx.min+'<input data-history="minimumMagnitude" type="number" step="0.1" min="7" max="9" value="'+(filters?.minimumMagnitude??7)+'"></label><label>'+tx.radius+select('radiusKm',[25,50,100,200].map(k=>[String(k),k+' km']),String(filters?.radiusKm??100))+'</label><label class="history-offshore"><input type="checkbox" data-history="includeOffshore"'+(filters?.includeOffshore?' checked':'')+'><span>'+tx.offshore+'</span></label>':'')+'<button class="history-run">'+tx.run+' ↗</button></div><p class="history-status" role="status" aria-live="polite"></p>'+tools.bar+'<p class="history-coverage"></p><div class="history-output"></div>');
      q('[data-history="catalogueId"]').addEventListener('change',()=>load(q('[data-history="catalogueId"]').value));
      q('[data-history="scope"]').addEventListener('change',()=>{if(!data)return;filters={...read(),admin1:''};populateState();pendingResult();});
      for(const control of element.querySelectorAll('[data-history]'))if(!['catalogueId','scope'].includes(control.dataset.history))control.addEventListener('change',()=>{if(data)pendingResult();});
      q('.history-run').addEventListener('click',()=>run());
      if(data){populateControls();if(result)render();if(cancelled)q('.history-status').textContent=tools.l().cancelled;return;}
      // Without data, only another catalogue can be chosen.
      for(const control of element.querySelectorAll('input,select,button'))control.disabled=!control.matches('[data-history="catalogueId"],.history-download button');
      const c=chosen(),status=q('.history-status');
      if(loading){status.textContent=c?say(tools.l().loading,{name:catalogLabel(c)}):tx.loading;if(c)tools.showDownload(c,loaded,()=>stop.abort());}
      else if(failed&&c)tools.showFailure(c,failed,()=>load(c.id));
      else if(failed){const again=q('.history-run'),id=wanted;status.textContent=tx.geometry+' '+(String(failed.message||'').startsWith('HISTORY_')?'':String(failed.message||''));again.disabled=false;again.textContent=tx.retry;again.onclick=()=>load(id);}
    }
    function populateState(){
      const scope=q('[data-history="scope"]').value,selected=filters?.admin1||'',counts=new Map();
      for(const e of data.events)if(e.country_id===scope&&e.admin1_id)counts.set(e.admin1_id,(counts.get(e.admin1_id)||0)+1);
      const regions=(data.admin1?.regions||[]).filter(r=>r.country_id===scope&&(data.large||counts.has(r.id))).sort((a,b)=>label(a,lang()).localeCompare(label(b,lang()),lang()));
      const stateControl=q('[data-history="admin1"]'),names=data.large?regions.length:NA.includes(scope);stateControl.innerHTML='<option value="">'+t().allStates+'</option>'+regions.map(r=>'<option value="'+esc(r.id)+'"'+(r.id===selected?' selected':'')+'>'+esc(label(r,lang()))+' · '+n(counts.get(r.id)||0,0)+'</option>').join('');
      stateControl.disabled=!names;q('.history-admin-label').hidden=!names;
      const offshore=q('[data-history="includeOffshore"]');if(offshore){offshore.disabled=['footprint','outside','boundary'].includes(scope);if(offshore.disabled)offshore.checked=false;}
    }
    function populateControls(){
      q('[data-history="scope"]').value=filters.scope;
      const untyped=data.catalog.magnitude_type_status&&data.large,of=type=>data.large?' · '+n(data.events.filter(e=>type===ALL_TYPES||magType(e)===type).length,0):'';
      q('[data-history="magType"]').innerHTML=[...(data.large?[[ALL_TYPES,untyped?tools.l().noType:tools.l().every+of(ALL_TYPES)]]:[]),...(untyped?[]:types(data).map(type=>[type,(type===MISSING?t().missing:type)+of(type)]))].map(item=>option(item,filters.magType)).join('');
      const [lo,hi]=data.catalog.years;for(const key of ['yearFrom','yearTo']){const input=q('[data-history="'+key+'"]');input.min=lo;input.max=hi;input.value=filters[key];}
      populateState();
      const coverage=data.catalog.coverage_period;
      q('.history-coverage').textContent=data.large?tools.coverage(data.catalog)+' '+t().notComplete:(globalThis.SeismicI18n?.labelled?.(t().coverage,catalogLabel(data.catalog))??t().coverage+': '+catalogLabel(data.catalog))+' · '+(coverage?.start_utc||lo)+' → '+(coverage?.end_exclusive_utc?'< '+coverage.end_exclusive_utc:coverage?.end_inclusive_utc||hi)+' · '+t().notComplete;
      for(const b of element.querySelectorAll('input,select,button'))b.disabled=false;if(untyped)q('[data-history="magType"]').disabled=true;populateState();
    }
    function read(){return {...filters,catalogueId:q('[data-history="catalogueId"]').value,scope:q('[data-history="scope"]').value,admin1:q('[data-history="admin1"]').value,yearFrom:Number(q('[data-history="yearFrom"]').value),yearTo:Number(q('[data-history="yearTo"]').value),magType:q('[data-history="magType"]').value,...(mode==='recurrence'?{minimumMagnitude:Number(q('[data-history="minimumMagnitude"]').value),radiusKm:Number(q('[data-history="radiusKm"]').value),includeOffshore:q('[data-history="includeOffshore"]').checked}:{includeOffshore:false})};}
    function pendingResult(){pending=true;turn++;tools.valid();q('.history-status').textContent=t().resultStale;for(const b of element.querySelectorAll('[data-history-download]'))b.disabled=true;}
    function errorMessage(error){return error.message==='HISTORY_GEOMETRY'?t().geometry:tools.invalid(data?.catalog.years,error,t().invalid);}
    // The outlines of a country of the world, or of its states, for the option of the 100 km.
    async function outlines({scope,admin1}){
      const files=options.getFiles(),[rings,states]=await Promise.all([files.world(),admin1?files.states(scope):null]),{outline}=data.regions.countries.find(c=>c.id===scope);
      return {geometry:{type:'FeatureCollection',features:[{type:'Feature',properties:{ISO_A3:scope},geometry:{type:'Polygon',coordinates:rings[outline].rings}}]},admin1Geometry:states};
    }
    function run(){
      if(!data)return;const own=++turn,next=read();
      if(!data.large||!next.includeOffshore)return compute(next);
      pending=true;q('.history-status').textContent=tools.l().outlines;
      return outlines(next).then(found=>{if(own===turn&&!disposed){Object.assign(data,found);compute(next);}},()=>{if(own===turn&&!disposed)q('.history-status').textContent=tools.l().noOutlines;});
    }
    function compute(next){
      cancelled=false;tools.valid();try{const computed=mode==='top'?computeTop(data,next):computeRecurrence(data,next);filters=next;result={...computed,cartographic_context:data.tectonicHash?{model:'PB2002',geometry_sha256:data.tectonicHash,role:'Static plate context; not a query predicate, risk or forecast.'}:null};pending=false;q('.history-status').textContent='';render();}catch(error){pending=true;q('.history-status').textContent=errorMessage(error);element.querySelector('[aria-invalid="true"]')?.focus?.();for(const b of element.querySelectorAll('[data-history-download]'))b.disabled=true;}
    }
    function scopeTitle(){const f=result.filters;return (f.scope==='footprint'?data.large?tools.l().whole:t().footprint:f.scope==='NA'?t().north:placeName(f.scope))+(f.admin1?' / '+regionLabel(f.admin1):'');}
    function placeName(id){return data.large&&label(data.countries.find(c=>c.id===id),lang())||countryName(id,lang());}
    function recordPlace(e){return placeLabel(e.place,lang())||data.large&&originals.get(e)?.place||(e.admin1_id&&!String(e.admin1_id).startsWith('admin1-')?regionLabel(e.admin1_id):NA.includes(e.country_id)?countryName(e.country_id,lang()):t().unassigned);}
    function tableRows(rows,rank=false){return '<div class="history-table-scroll" tabindex="0"><table><thead><tr>'+(rank?'<th>'+t().rank+'</th>':'')+'<th>'+t().date+'</th><th>'+t().mag+'</th><th>'+(givesPlace(data)?t().place:tools.l().nearest)+'</th><th>'+t().record+'</th></tr></thead><tbody>'+rows.map(e=>'<tr>'+(rank?'<td class="history-rank">'+e.rank+'</td>':'')+'<td>'+esc(e.time?.replace('T',' ').replace(/Z$/,'')||'—')+'</td><td class="history-mag">'+n(e.reported_magnitude)+' <small>'+esc(e.magnitude_type||t().missing)+'</small></td><td>'+esc(recordPlace(e))+'</td><td><button class="history-record-link" data-open-record="'+esc(e.record_key)+'">'+esc(e.record_key)+'</button></td></tr>').join('')+'</tbody></table></div>';}
    function rankChart(rows){return '<div class="history-rank-chart" role="img" aria-label="'+esc(t().topTitle)+'">'+rows.map(e=>'<div><span>'+String(e.rank).padStart(2,'0')+'</span><div><b>'+esc(recordPlace(e))+'</b><small>'+esc(String(e.time||'').slice(0,10))+'</small><i style="width:'+Math.max(0,e.reported_magnitude/10*100)+'%"></i></div><strong>'+n(e.reported_magnitude)+'</strong></div>').join('')+'</div>';}
    function render(){
      if(!result)return;destroyMap();const tx=t(),rows=result.ranked_records||result.records,rec=mode==='recurrence',paired=result.paired_records||0,applied=result.filters,l=tools.l();
      const notes=[data.large?l.typeLimit:tx.typeLimit,!data.large&&applied.magType===MISSING?tx.unknownLimit:'',!data.large||applied.includeOffshore||/^(footprint|outside|boundary)$/.test(applied.scope)?'':l.ashore,data.large?tools.leftOut(l.leftWhole,result.left_out):'',givesPlace(data)?'':l.town].filter(Boolean).join(' '),few=!data.large||!rows.length||rows.length>9?'':rows.length===1?l.single:say(l.few,{n:rows.length});
      q('.history-output').innerHTML='<div class="history-applied"><strong>'+esc(scopeTitle())+'</strong><span>'+applied.yearFrom+'–'+applied.yearTo+' UTC</span><span>'+esc(applied.magType===ALL_TYPES?data.catalog.magnitude_type_status?l.noTypes:l.allTypes:applied.magType===MISSING?tx.missing:applied.magType)+'</span>'+(rec?'<span>M ≥ '+n(applied.minimumMagnitude)+' · ≤ '+applied.radiusKm+' km</span>':'')+'</div><p class="history-meaning">'+esc(notes)+'</p>'+(few?'<p class="history-empty">'+few+'</p>':'')+'<div class="history-observation"><div class="history-focus">'+(rec?'<div class="history-metric"><b>'+n(result.pair_count,0)+'</b><span>'+(result.pair_count===1?l.pairOne:tx.pairs)+'</span></div><div class="history-metric"><b>'+n(paired,0)+'</b><span>'+tx.participants+'</span></div><p>'+tx.directOnly+'</p>':'<div class="history-metric"><b>'+rows.length+'</b><span>'+tx.topCount+'</span><small>'+n(result.eligible_records,0)+' '+tx.eligible+'</small></div>'+rankChart(rows))+'</div><article class="history-map-card"><div><h3>'+tx.map+'</h3><span>'+(rows.length===1?l.shownOne:rows.length+' '+tx.shown)+'</span></div><div class="history-map" role="region" aria-label="'+esc(tx.map)+'"></div>'+(rec?'<p class="history-key">'+[['paired',l.inPair],['alone',l.inNone],['link',l.linked],['radius',say(l.around,{n:applied.radiusKm})]].map(([kind,words])=>'<span><i class="history-key-'+kind+'" aria-hidden="true"></i>'+esc(words)+'</span>').join('')+'</p>':'')+'<p>'+(rec?l.pairNote:tx.mapNote)+(data.large?' '+l.plates:'')+'</p></article></div>'+(!rows.length?'<p class="history-empty">'+tx.noData+'</p>':rec&&!result.pair_count&&!(few&&rows.length===1)?'<p class="history-empty">'+tx.noPairs+'</p>':'')+(rec?'<article class="history-pairs-card"><h3>'+tx.pairsTable+'</h3>'+pairTable()+'</article><details class="history-records"><summary>'+tx.more+' ('+rows.length+')</summary>'+tableRows(rows)+'</details>':tableRows(rows,true))+'<div class="history-downloads"><button data-history-download="csv">↓ '+tx.csv+'</button><button data-history-download="json">↓ '+tx.json+'</button><p>'+tx.sourceRows+'</p></div><details class="history-evidence"><summary>'+tx.evidence+'</summary><p>'+(data.large?l.land:tx.landLimit)+'</p>'+(data.large?tools.credit(data.catalog):'')+(rec?'<p>'+tx.directOnly+'</p>'+(applied.includeOffshore?'<p>'+tx.coastNote+'</p>':''):'')+'<p>'+tx.notComplete+'</p><pre>'+esc(JSON.stringify({filters:result.filters,input:result.input,rule:result.rule,selection:result.selection,left_out:result.left_out,limits:result.limits},null,2))+'</pre></details>';
      for(const button of element.querySelectorAll('[data-open-record]'))button.addEventListener('click',()=>{const e=data.events.find(e=>rowKey(e)===button.dataset.openRecord);if(e)options.onOpenRecord?.(e,data.catalog.id);});
      for(const button of element.querySelectorAll('[data-history-download]'))button.addEventListener('click',()=>download(button.dataset.historyDownload));
      const fit=document.createElement('button');fit.className='history-fit';fit.textContent=own(topText,lang()).fit;fit.addEventListener('click',fitMapRows);q('.history-map-card>div').append(fit);
      renderMap(rows);
    }
    function pairTable(){
      if(!result.pairs.length)return '<p class="small">'+t().noPairs+'</p>';
      const lookup=new Map(result.records.map(e=>[e.record_key,e]));
      return '<div class="history-table-scroll'+(result.pairs.length>20?' is-long':'')+'" tabindex="0"><table><thead><tr><th>#</th><th>'+t().pairA+'</th><th>'+t().pairB+'</th><th>'+t().distance+'</th></tr></thead><tbody>'+result.pairs.map(p=>{const a=lookup.get(p.record_a),b=lookup.get(p.record_b);return '<tr><td>'+p.pair_no+'</td><td><b>'+esc(a.time?.slice(0,10))+' · M '+n(a.reported_magnitude)+'</b><small>'+esc(recordPlace(a))+'</small><button class="history-record-link" data-open-record="'+esc(a.record_key)+'">'+esc(a.record_key)+'</button></td><td><b>'+esc(b.time?.slice(0,10))+' · M '+n(b.reported_magnitude)+'</b><small>'+esc(recordPlace(b))+'</small><button class="history-record-link" data-open-record="'+esc(b.record_key)+'">'+esc(b.record_key)+'</button></td><td><strong>'+n(p.distance_km,2)+' km</strong></td></tr>';}).join('')+'</tbody></table></div>';
    }
    function renderMap(rows){
      const L=typeof window!=='undefined'?window.L:null;if(!L){q('.history-map').textContent=t().noMap;return;}
      const container=q('.history-map');if(!container.clientWidth)return;try{
        const transform=window.SeismicMapGeometry,styles=window.getComputedStyle(document.documentElement),color=(name,fallback)=>styles.getPropertyValue(name).trim()||fallback;
        const accent=color('--green','#176d99'),boundary=color('--map-boundary','#6b8992'),land=color('--map-land','#dce8e7'),focus=color('--map-focus-land','#f1e8ce'),halo=color('--selection-halo','#fff'),muted=color('--point-unknown','#82939e');
        container.style.backgroundColor=color('--map-ocean','#dcece9');
        if(data.large)({map,world,point}=worldMap(container,rows.filter(validPoint),{files:options.getFiles(),lang,color,...result.filters,plates:data.tectonics,towns:data.pack?.entry?.places}));
        else{point=olderPoint;map=L.map(container,{scrollWheelZoom:false,trackResize:false,worldCopyJump:true,zoomSnap:.25,zoomControl:true,attributionControl:true}).setView([38,-105],3);
        if(data.geometry)L.geoJSON(displayGeometry(data.geometry,transform),{style:f=>({color:boundary,weight:1,fillColor:(result.filters.scope==='NA'?NA:[result.filters.scope]).includes(f.properties?.ISO_A3)?focus:land,fillOpacity:.9}),interactive:false}).addTo(map);
        if(data.admin1Geometry&&NA.includes(result.filters.scope))L.geoJSON(displayGeometry(data.admin1Geometry,transform),{filter:f=>f.properties?.country_id===result.filters.scope,style:f=>({color:f.properties?.admin1_id===result.filters.admin1?accent:boundary,weight:f.properties?.admin1_id===result.filters.admin1?2:1,fillOpacity:0}),interactive:false}).addTo(map);
        map.attributionControl.addAttribution('Natural Earth · public domain');L.control.scale({imperial:false,maxWidth:140}).addTo(map);
        window.SeismicMapTools?.install(map,{getLanguage:lang,geometry:typeof datasets!=='undefined'?datasets[0]?.geometry:data.geometry,getAdmin1:()=>typeof datasets!=='undefined'?datasets[0]?.admin1Geometry:data.admin1Geometry});
        window.SeismicMapTools?.addTectonicContext?.(map,displayGeometry(data.tectonics,transform),lang(),rows.filter(validPoint).map(point));}
        layers=L.layerGroup().addTo(map);
        const location=new Map();for(const e of rows){if(!validPoint(e))continue;const xy=point(e);location.set(e.record_key,xy);
          const selected=mode==='top'||e.in_proximity_pair,pointColor=selected?accent:muted;
          const marker=(mode==='top'?L.marker(xy,{icon:L.divIcon({className:'history-rank-marker',html:'<span>'+e.rank+'</span>',iconSize:[28,28],iconAnchor:[14,14]})}):L.circleMarker(xy,{radius:5+e.reported_magnitude*.6,color:halo,weight:1.5,fillColor:pointColor,fillOpacity:selected?.9:.55})).addTo(layers);
          marker.bindTooltip('<b>'+(e.rank?'#'+e.rank+' · ':'')+'M '+n(e.reported_magnitude)+' '+esc(e.magnitude_type||t().missing)+'</b><br>'+esc(String(e.time||'').slice(0,10))+'<br>'+esc(recordPlace(e))+'<br>'+esc(e.record_key));
          marker.on('click',()=>{const original=data.events.find(row=>rowKey(row)===e.record_key);if(original)options.onOpenRecord?.(original,data.catalog.id);});
        }
        if(mode==='recurrence'){
          for(const p of result.pairs){const a=location.get(p.record_a),b=location.get(p.record_b);if(a&&b)L.polyline([a,b],{color:accent,weight:2,opacity:.75}).bindTooltip(n(p.distance_km,2)+' km').addTo(layers);}
          // Circles are query radii around paired rows, never risk boundaries.
          for(const e of rows.filter(e=>e.in_proximity_pair)){const xy=location.get(e.record_key);if(xy)L.circle(xy,{radius:result.filters.radiusKm*1000,color:accent,weight:1,dashArray:'4 5',fillOpacity:.025,interactive:false}).addTo(layers);}
        }
        frame=follow(map,fitMapRows);fitMapRows();
        requestAnimationFrame(()=>settle(map));
      }catch(error){destroyMap();container.textContent=t().noMap;}
    }
    function destroyMap(){world?.hide();world=null;if(map){map.remove();map=null;layers=null;}}
    // The views of the published figures keep their frame.
    function fitMapRows(){if(!map||!result)return;const coordinates=(result.ranked_records||result.records).filter(validPoint).map(point);if(data.large||coordinates.length&&!document.body?.dataset.articleFigure)fitClear(map,coordinates,9);else if(coordinates.length)map.fitBounds(window.L.latLngBounds(coordinates).pad(.04),{padding:[26,26],maxZoom:9,animate:false});else map.setView([38,-105],3,{animate:false});frame?.fitted();}
    function download(kind){if(!result||pending)return;const name=mode==='top'?'historical-top10':'historical-proximity',value=kind==='csv'?csv(result):JSON.stringify({...result,created_utc:new Date().toISOString()},null,2),blob=new Blob([value],{type:kind==='csv'?'text/csv;charset=utf-8':'application/json;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name+'-'+data.catalog.id+'.'+kind;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
    const initial=()=>{const cs=catalogs();return cs.find(c=>c.id===(mode==='recurrence'?'ssn-mx-historical':'usgs-na-2020-2025'))?.id||cs[0]?.id;};
    // The last choice counts: it stops the download of the one before. The last complete result is kept for a download that is cancelled.
    function load(id){
      const own=++request;turn++;stop?.abort();const {signal}=stop=new AbortController();if(result)kept={data,result};
      pending=true;result=null;data=null;filters=null;failed=null;cancelled=false;loaded=0;wanted=id;
      const onProgress=bytes=>{if(own===request&&loading){loaded=bytes;tools.showDownload(chosen(),loaded,()=>stop.abort());}};
      // The panel is written first, as with the list above.
      const active=(async()=>{
        try{
          await null;
          const next=await unlessStopped(signal,options.loadData(id,{signal,onProgress}));if(disposed||own!==request)return;
          if(next.large)next.events=next.rows({magMin:LEAST});
          loading=null;wanted='';data=next;filters=defaults(data,mode);writeMarkup();run();return result;
        }catch(error){
          if(disposed||own!==request)return;loading=null;
          if(error?.name!=='AbortError'){failed=error||Error('');writeMarkup();return;}
          if(!kept)return load(initial());
          wanted='';({data,result}=kept);filters={...result.filters};pending=false;cancelled=true;writeMarkup();return result;
        }
      })();
      loading=active;writeMarkup();return active;
    }
    function refreshLanguage(){if(data)filters=read();writeMarkup();if(pending&&data){q('.history-status').textContent=t().resultStale;for(const b of element.querySelectorAll('[data-history-download]'))b.disabled=true;}}
    writeMarkup();
    return {async restore(selection){
      if(!data||data.catalog.id!==selection.catalogueId)await load(selection.catalogueId);
      if(!data)throw Error('HISTORY_RESTORE');filters={...defaults(data,mode),...selection};
      writeMarkup();run();if(pending||!result)throw Error('HISTORY_RESTORE');return copy(result);
    },activate(){tools.refreshMenu(refreshLanguage);if(loading||failed&&chosen())return Promise.resolve(loading);if(data){if(!map&&result)renderMap(result.ranked_records||result.records);if(map)requestAnimationFrame(()=>settle(map));return Promise.resolve(result);}return load(initial());},refreshLanguage,refreshAppearance(){if(result)renderMapAfterAppearance();},dispose(){disposed=true;request++;stop?.abort();destroyMap();element.innerHTML='';},getResult:()=>pending?null:copy(result)};
    function renderMapAfterAppearance(){destroyMap();renderMap(result.ranked_records||result.records);}
  }
  return Object.freeze({mount,computeTop,computeCombinedTop,computeLargeTop,computeRecurrence,firstLongitude,csv,haversine,boundaryDistance,displayGeometry,defaults,combinedDefaults,types,usefulType,EARTH_RADIUS_KM,DISTANCE_TOLERANCE_KM,MISSING,ALL_TYPES,ALL_CATALOGUES});
});
