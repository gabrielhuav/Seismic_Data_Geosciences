'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),H=require('../system/dist/history-explorer.js');
let passed=0;function test(name,fn){fn();passed++;console.log('PASS '+name);}
const registry=JSON.parse(fs.readFileSync('system/dist/data/catalogs.json','utf8'));
const countries=JSON.parse(fs.readFileSync('system/dist/data/country-index.json','utf8'));
const admin=JSON.parse(fs.readFileSync('system/dist/data/admin1-index.json','utf8'));
function input(id){const catalog=registry.catalogs.find(c=>c.id===id),raw=JSON.parse(fs.readFileSync('system/dist/'+catalog.events_url,'utf8'));return {catalog,events:raw.rows.map((row,i)=>({...Object.fromEntries(raw.fields.map((f,j)=>[f,row[j]])),country_id:countries.catalogs[id].country_ids[i],admin1_id:admin.catalogs[id].admin1_ids[i]})),admin1:admin,hashes:{events:catalog.sha256,manifest:catalog.manifest_sha256},geographyEvidence:{index_sha256:'synthetic-geography-evidence',admin1:{index_sha256:'synthetic-admin-evidence'}}};}
const basic={catalog:{id:'fixture',provider:'usgs',years:[1900,2026]},admin1:{regions:[{id:'MEX-X',country_id:'MEX',label:{en:'Fixture state'}}]},events:[]};
function event(id,mag,longitude=0,extra={}){return {id,time:'2020-01-01T00:00:00Z',year:2020,latitude:0,longitude,mag,magType:'mww',country_id:'MEX',admin1_id:'MEX-X',...extra};}
test('Top 10 uses one exact literal type, deterministic ties and an explicit maximum of ten',()=>{
 const data={...basic,events:Array.from({length:14},(_,i)=>event('key-'+String(i).padStart(2,'0'),7+(i%3)/10,0,{time:'2020-01-'+String(1+i).padStart(2,'0')+'T00:00:00Z'}))};
 data.events.push(event('different-type',9,0,{magType:'mb'}),event('null-mag',null),event('other-year',9,0,{year:1899}),event('foreign',9,0,{country_id:'GTM'}));
 const before=JSON.stringify(data),result=H.computeTop(data,{magType:'mww'});
 const expected=data.events.filter(e=>e.mag!==null&&e.magType==='mww'&&e.year>=1900&&e.year<=2026&&['MEX','CAN','USA'].includes(e.country_id)).sort((a,b)=>b.mag-a.mag||a.time.localeCompare(b.time)||a.id.localeCompare(b.id));
 assert.deepEqual(result.ranked_records.map(e=>e.record_key),expected.slice(0,10).map(e=>e.id));assert.equal(result.eligible_records,14);assert.equal(result.ranked_records.length,10);assert.equal(JSON.stringify(data),before);assert(result.rule.ties.includes('not all ties'));
});
test('countries and only their own known subdivisions are accepted, with footprint distinct from North America',()=>{
 const data={...basic,events:[event('mex',7),event('ca',8,0,{country_id:'CAN',admin1_id:'CAN-X'}),event('offshore',9,0,{country_id:'outside',admin1_id:'admin1-outside'}),event('guatemala',8.5,0,{country_id:'GTM'})]};
 assert.equal(H.computeTop(data,{scope:'NA',magType:'mww'}).eligible_records,2);assert.equal(H.computeTop(data,{scope:'footprint',magType:'mww'}).eligible_records,4);
 assert.deepEqual(H.computeTop(data,{scope:'MEX',admin1:'MEX-X',magType:'mww'}).ranked_records.map(e=>e.record_key),['mex']);
 assert.throws(()=>H.computeTop(data,{scope:'CAN',admin1:'MEX-X',magType:'mww'}),/HISTORY_ADMIN1/);assert.throws(()=>H.computeTop(data,{scope:'NA',admin1:'MEX-X',magType:'mww'}),/HISTORY_ADMIN1/);
 assert.throws(()=>H.computeTop(data,{yearFrom:1899}),/HISTORY_YEARS/);assert.throws(()=>H.computeTop(data,{yearFrom:2025,yearTo:2020}),/HISTORY_YEARS/);assert.throws(()=>H.computeTop(data,{magType:'Mw'}),/HISTORY_TYPE/);
});
test('unknown type remains a distinct group, and undocumented Canadian depth is never treated as km',()=>{
 const data={...basic,catalog:{...basic.catalog,provider:'nrcan',identifier_kind:'derived_row_key'},events:[event('unknown',7,0,{magType:null,depth:40}),event('typed',8,0,{magType:'mww',depth:50})]};
 const result=H.computeTop(data,{magType:H.MISSING});assert.equal(result.ranked_records.length,1);assert.equal(result.ranked_records[0].magnitude_type,null);assert.equal(result.ranked_records[0].depth_km,null);assert.equal(result.ranked_records[0].identifier_kind,'derived_row_key');assert.equal(result.eligible_records,1);
});
test('haversine is spherical, antimeridian-safe, stable at antipodes, and rejects missing points',()=>{
 const a={latitude:0,longitude:0},b={latitude:0,longitude:1};assert(Math.abs(H.haversine(a,b)-111.1950802335329)<1e-9);assert(Math.abs(H.haversine({latitude:0,longitude:179},{latitude:0,longitude:-179})-222.3901604670658)<1e-9);assert.equal(H.haversine(a,a),0);assert(Math.abs(H.haversine(a,{latitude:0,longitude:180})-Math.PI*H.EARTH_RADIUS_KM)<1e-7);assert.equal(H.haversine({latitude:null,longitude:0},b),null);assert.equal(H.haversine({latitude:91,longitude:0},b),null);
});
test('map display copies reuse continuous main-map antimeridian polygons without changing source or computation coordinates',()=>{
 const vm=require('node:vm'),context={window:{}};vm.runInNewContext(fs.readFileSync('system/dist/map.js','utf8'),context);const transform=context.window.SeismicMapGeometry;
 const raw={type:'FeatureCollection',features:[{type:'Feature',properties:{ISO_A3:'USA'},geometry:{type:'MultiPolygon',coordinates:[[[[179,51],[-179,51],[-179,52],[179,52],[179,51]]],[[[-165,54],[-164,54],[-164,55],[-165,54]]]]}},{type:'Feature',properties:{admin1_id:'USA-AK'},geometry:{type:'Polygon',coordinates:[[[179,51],[-179,51],[-179,52],[179,52],[179,51]]]}}]};
 const before=JSON.stringify(raw),display=H.displayGeometry(raw,transform);assert.equal(JSON.stringify(raw),before);assert.notEqual(display,raw);assert.notEqual(display.features[0],raw.features[0]);assert.notEqual(display.features[0].geometry,raw.features[0].geometry);
 const firstRing=display.features[0].geometry.coordinates[0][0];assert(firstRing.every(point=>point[0]<0));for(let i=1;i<firstRing.length;i++)assert(Math.abs(firstRing[i][0]-firstRing[i-1][0])<=180);assert.equal(transform.displayLongitude(179),-181);assert.equal(firstRing[0][0],-181);assert.equal(display.features[1].geometry.coordinates[0][0][0],-181);
 const point={latitude:51,longitude:179},other={latitude:51,longitude:-179};const distance=H.haversine(point,other);assert(distance>139&&distance<141);assert.equal(point.longitude,179);assert.equal(raw.features[0].geometry.coordinates[0][0][0][0],179);
});
test('recurrence contains direct pairs only: a chain never becomes a mutually near three-event group',()=>{
 const data={...basic,events:[event('a',7,0),event('b',7,.6),event('c',7,1.2),event('too-small',6.99,.4),event('other-type',9,.4,{magType:'mb'})]};
 const result=H.computeRecurrence(data,{magType:'mww',radiusKm:100});assert.equal(result.located_records,3);assert.equal(result.pair_count,2);assert.equal(result.paired_records,3);assert.deepEqual(result.pairs.map(p=>[p.record_a,p.record_b]),[['a','b'],['b','c']]);assert(result.pairs.every(p=>p.distance_km<=100));assert(result.rule.pair_rule.includes('no transitive'));assert(!('recurrence_interval' in result));assert(!('probability' in result));
 const smaller=H.computeRecurrence(data,{magType:'mww',radiusKm:50});assert.equal(smaller.pair_count,0);assert.equal(smaller.paired_records,0);assert.equal(smaller.records.length,3);assert(result.limits.some(s=>s.includes('independent')));
});
test('declared one-micrometre tolerance makes inclusive pair and coast boundaries stable before rounding',()=>{
 const epsilon=1e-9,longitudeFor=km=>km/H.EARTH_RADIUS_KM*180/Math.PI;
 assert.equal(H.DISTANCE_TOLERANCE_KM,epsilon);
 for(const [distance,included] of [[50,true],[50+epsilon/2,true],[50+10*epsilon,false]]){
  const data={...basic,events:[event('a',7),event('b',7,longitudeFor(distance))]},result=H.computeRecurrence(data,{magType:'mww',radiusKm:50});
  assert.equal(result.pair_count,included?1:0,'pair '+distance);assert.equal(result.rule.numeric_tolerance_km,epsilon);assert(result.rule.distance_comparison.includes('before display rounding'));assert(result.rule.distance_comparison.includes('not geographic'));
 }
 const polygon={type:'Feature',properties:{ISO_A3:'MEX'},geometry:{type:'Polygon',coordinates:[[[0,-1],[1,-1],[1,1],[0,1],[0,-1]]]}};
 for(const [distance,included] of [[100,true],[100+epsilon/2,true],[100+10*epsilon,false]]){
  const data={...basic,geometry:{type:'FeatureCollection',features:[polygon]},events:[event('land',7,.9),event('offshore',7,1+longitudeFor(distance),{country_id:'outside',admin1_id:'admin1-outside'})]};
  const result=H.computeRecurrence(data,{scope:'MEX',magType:'mww',includeOffshore:true});assert.equal(result.nearby_unassigned_records,included?1:0,'coast '+distance);
 }
});
test('M threshold is inclusive; invalid points are counted but not paired, and repeated source keys cannot inflate pairs',()=>{
 const data={...basic,events:[event('a',7),event('b',7,.1),event('invalid',8,.2,{latitude:null}),event('below',6.999,.15)]};
 const result=H.computeRecurrence(data,{magType:'mww'});assert.equal(result.eligible_records,3);assert.equal(result.located_records,2);assert.equal(result.selection.invalid_or_missing_coordinates,1);assert.equal(result.pair_count,1);
 assert.throws(()=>H.computeRecurrence({...data,events:[event('same',7),event('same',7.5,.1)]},{magType:'mww'}),/HISTORY_DUPLICATE_KEY/);
 assert.throws(()=>H.computeRecurrence(data,{magType:'mww',minimumMagnitude:6.9}),/HISTORY_RECURRENCE/);assert.throws(()=>H.computeRecurrence(data,{magType:'mww',radiusKm:75}),/HISTORY_RECURRENCE/);
});
test('optional offshore context uses distance to finite boundary arcs, preserves classes and does not annex foreign land',()=>{
 const polygon={type:'Feature',properties:{ISO_A3:'MEX'},geometry:{type:'Polygon',coordinates:[[[0,0],[1,0],[1,1],[0,1],[0,0]]]}};
 const data={...basic,geometry:{type:'FeatureCollection',features:[polygon]},events:[event('land',7,.9,{latitude:.5}),event('near-offshore',7,1.5,{latitude:.5,country_id:'outside',admin1_id:'admin1-outside'}),event('far-offshore',8,3,{latitude:.5,country_id:'outside'}),event('foreign-land',8,1.3,{latitude:.5,country_id:'GTM'})]};
 assert(Math.abs(H.boundaryDistance({latitude:.5,longitude:1.5},[polygon])-55.595)<.02);
 const plain=H.computeRecurrence(data,{scope:'MEX',magType:'mww'}),near=H.computeRecurrence(data,{scope:'MEX',magType:'mww',includeOffshore:true});assert.equal(plain.located_records,1);assert.equal(near.located_records,2);assert.equal(near.nearby_unassigned_records,1);assert.equal(near.pair_count,1);assert.equal(near.records.find(e=>e.record_key==='near-offshore').country_id,'outside');assert(near.records.every(e=>e.record_key!=='foreign-land'));assert(near.rule.nearby_context.method.includes('not a reassignment'));
 const endpoint=H.boundaryDistance({latitude:2,longitude:1.5},[polygon]);assert(endpoint>120&&endpoint<125);
 assert.throws(()=>H.computeRecurrence({...data,geometry:null},{scope:'MEX',magType:'mww',includeOffshore:true}),/HISTORY_GEOMETRY/);
});
function parseCSV(text){const rows=[],row=[];let value='',quoted=false;for(let i=0;i<text.length;i++){const c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){value+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(value);value='';}else if(c==='\n'&&!quoted){row.push(value.replace(/\r$/,''));rows.push([...row]);row.length=0;value='';}else value+=c;}return rows;}
test('exports contain all displayed records, every pair and reproducibility evidence with explicit NULL',()=>{
 const data={...basic,hashes:{events:'sha-event',manifest:'sha-manifest'},geographyEvidence:{index_sha256:'sha-geo'},events:[event('a,quoted',7,0,{depth:null,place:'A "quoted" place'}),event('b',7,.2,{depth:0})]};
 const result=H.computeRecurrence(data,{magType:'mww'}),roundtrip=JSON.parse(JSON.stringify(result));assert.equal(roundtrip.records[0].depth_km,null);assert.equal(roundtrip.records[1].depth_km,0);const rows=parseCSV(H.csv(result));assert(rows.every(r=>r.length===rows[0].length));assert.equal(rows.filter(r=>r[0]==='record').length,2);assert.equal(rows.filter(r=>r[0]==='pair').length,1);const evidence=JSON.parse(rows.find(r=>r[0]==='evidence').at(-1));assert.equal(evidence.input.hashes.events,'sha-event');assert.equal(evidence.input.geography.index_sha256,'sha-geo');assert.equal(evidence.rule.earth_radius_km,6371.0088);assert.deepEqual(evidence.filters,result.filters);
});
const actual=[];
for(const id of ['usgs-na-2020-2025','usgs-mx-historical','nrcan-ca-historical','ssn-mx-historical'])test('real '+id+' Top10 and proximity agree with independent row and pair selection',()=>{
 const data=input(id),filters=H.defaults(data,'top');filters.scope='footprint';const result=H.computeTop(data,filters);
 const expected=data.events.filter(e=>typeof e.mag==='number'&&Number.isFinite(e.mag)&&(e.magType||H.MISSING)===filters.magType&&Number(String(e.time).slice(0,4))>=filters.yearFrom&&Number(String(e.time).slice(0,4))<=filters.yearTo).sort((a,b)=>b.mag-a.mag||String(a.time).localeCompare(String(b.time))||String(a.id).localeCompare(String(b.id))).slice(0,10);
 assert.deepEqual(result.ranked_records.map(e=>e.record_key),expected.map(e=>e.id));assert.equal(result.input.hashes.events,data.catalog.sha256);
 const recurrence=H.computeRecurrence(data,{...H.defaults(data,'recurrence'),scope:'footprint'}),matching=data.events.filter(e=>e.mag>=7&&(e.magType||H.MISSING)===recurrence.filters.magType);
 let pairs=0;for(let i=0;i<matching.length;i++)for(let j=i+1;j<matching.length;j++){const a=matching[i],b=matching[j],phi1=a.latitude*Math.PI/180,phi2=b.latitude*Math.PI/180,dlambda=(b.longitude-a.longitude)*Math.PI/180;const angle=Math.acos(Math.min(1,Math.max(-1,Math.sin(phi1)*Math.sin(phi2)+Math.cos(phi1)*Math.cos(phi2)*Math.cos(dlambda))));if(angle*6371.0088<=100)pairs++;}
 assert.equal(recurrence.pair_count,pairs);assert.equal(recurrence.records.length,matching.length);assert(recurrence.pairs.every(p=>p.record_a!==p.record_b));actual.push({catalogue:id,top_type:filters.magType,largest:result.ranked_records[0]?.reported_magnitude,recurrence_type:recurrence.filters.magType,large_records:recurrence.records.length,pairs:recurrence.pair_count});
});
function combinedFixture(id,provider,events){return {...basic,catalog:{id,provider,years:[1900,2026],...(provider==='usgs'?{}:{identifier_kind:'derived_row_key'})},hashes:{events:'sha-'+id,manifest:'manifest-'+id},geographyEvidence:{index_sha256:'country-sha',admin1:{index_sha256:'admin-sha'}},events};}
test('combined overview preserves all agencies and exact types but groups only original identical USGS IDs',()=>{
 const na=combinedFixture('usgs-na-2020-2025','usgs',[event('same',7,0,{updated:'2025-01-01T00:00:00Z'})]);
 const mx=combinedFixture('usgs-mx-historical','usgs',[event('same',9,0,{updated:'2024-01-01T00:00:00Z',magType:'mw'})]);
 const ssn=combinedFixture('ssn-mx-historical','ssn',[event('same',8,0,{magType:null})]),can=combinedFixture('nrcan-ca-historical','nrcan',[event('same',7.5,0,{magType:'ML',depth:100})]);
 const data=[na,mx,ssn,can],before=JSON.stringify(data),result=H.computeCombinedTop(data);
 assert.equal(result.filters.scope,'footprint');assert.equal(result.filters.magType,H.ALL_TYPES);assert.equal(result.source_catalogue_count,4);assert.equal(result.source_records,4);assert.equal(result.grouped_candidate_records,3);assert.equal(result.identical_usgs_ids_grouped,1);assert.equal(result.eligible_records,3);
 assert.deepEqual(result.ranked_records.map(e=>e.catalogue_id),['ssn-mx-historical','nrcan-ca-historical','usgs-na-2020-2025']);
 assert.equal(result.ranked_records[0].magnitude_type,null);assert.equal(result.ranked_records[1].depth_km,null);const grouped=result.ranked_records[2];assert.equal(grouped.reported_magnitude,7);assert.equal(grouped.provenance.length,2);assert.deepEqual(grouped.provenance.map(p=>p.reported_magnitude),[7,9]);assert.equal(grouped.provenance[1].hashes.events,'sha-usgs-mx-historical');assert.equal(JSON.stringify(data),before);
});
test('USGS representative never selects the largest magnitude; missing/invalid/tied UTC updates use fixed NA priority before filtering',()=>{
 const make=(updatedA,updatedB)=>[combinedFixture('usgs-na-2020-2025','usgs',[event('x',7,0,{updated:updatedA,country_id:'USA',admin1_id:'USA-X'})]),combinedFixture('usgs-mx-historical','usgs',[event('x',9,0,{updated:updatedB})])];
 for(const [a,b] of [[null,'2026-01-01T00:00:00Z'],['2020-02-30T00:00:00Z','2026-01-01T00:00:00Z'],['2025-01-01T00:00:00Z','2025-01-01T00:00:00Z']]){
  const data=make(a,b),result=H.computeCombinedTop(data);assert.equal(result.ranked_records[0].catalogue_id,'usgs-na-2020-2025');assert.equal(result.ranked_records[0].reported_magnitude,7);assert.equal(H.computeCombinedTop(data,{scope:'MEX'}).eligible_records,0);
 }
 const newerMexico=H.computeCombinedTop(make('2024-01-01T00:00:00Z','2025-01-01T00:00:00Z'));assert.equal(newerMexico.ranked_records[0].catalogue_id,'usgs-mx-historical');
});
test('combined Top10 exports every representative and grouped alternative with source/type/hash evidence in 17 columns',()=>{
 const data=[combinedFixture('usgs-na-2020-2025','usgs',[event('id,quote',7,0,{updated:'2025-01-01T00:00:00Z',place:'A "place"'})]),combinedFixture('usgs-mx-historical','usgs',[event('id,quote',8,0,{updated:null,magType:null})])];
 const result=H.computeCombinedTop(data),rows=parseCSV(H.csv(result));assert(rows.every(r=>r.length===17));assert.equal(rows.filter(r=>r[0]==='record').length,1);assert.equal(rows.filter(r=>r[0]==='provenance').length,2);const evidence=JSON.parse(rows.find(r=>r[0]==='evidence').at(-1));assert.equal(evidence.input.catalogues.length,2);assert(evidence.rule.representative.includes('Magnitude never'));assert.equal(result.ranked_records[0].reported_magnitude,7);assert.equal(result.ranked_records[0].provenance[1].magnitude_type,null);
});
test('real four-catalogue overview starts with all preserved rows and preserves the advanced single-catalogue query',()=>{
 const data=registry.catalogs.map(c=>input(c.id)),result=H.computeCombinedTop(data);assert.equal(result.source_records,287936);assert.equal(result.collapsed_usgs_source_rows,2163);assert.equal(result.grouped_candidate_records,285773);assert.equal(result.ranked_records.length,10);assert.equal(result.input.catalogues.length,4);assert(result.limits.some(v=>v.includes('not a magnitude-homogeneous')));assert(result.ranked_records.every(e=>e.catalogue_id&&e.provider&&e.provenance.length));
 const ssn=data.find(d=>d.catalog.id==='ssn-mx-historical'),filters={scope:'MEX',admin1:'MEX-2729',magType:H.MISSING,yearFrom:1900,yearTo:2026},single=H.computeTop(ssn,filters),combined=H.computeCombinedTop(data,{...filters,catalogueId:ssn.catalog.id});assert.equal(combined.eligible_records,single.eligible_records);assert.deepEqual(combined.ranked_records.map(e=>e.source_record_key),single.ranked_records.map(e=>e.record_key));
 actual.push({combined:'four preserved archives',source_rows:result.source_records,grouped_candidates:result.grouped_candidate_records,eligible_records:result.eligible_records,collapsed_identical_usgs_rows:result.collapsed_usgs_source_rows,top:result.ranked_records.map(e=>({rank:e.rank,source:e.catalogue_id,id:e.source_record_key,M:e.reported_magnitude,type:e.magnitude_type,time:e.time}))});
});
test('UTC ordering is chronological across whole-second and fractional source formats',()=>{
 const ssn=combinedFixture('ssn-mx-historical','ssn',[event('whole',7,0,{time:'2020-01-01T00:00:00Z',magType:null})]),usgs=combinedFixture('usgs-na-2020-2025','usgs',[event('fraction',7,0,{time:'2020-01-01T00:00:00.100Z'})]);
 assert.deepEqual(H.computeCombinedTop([usgs,ssn]).ranked_records.map(e=>e.source_record_key),['whole','fraction']);
 const single=combinedFixture('usgs-na-2020-2025','usgs',[event('fraction',7,0,{time:'2020-01-01T00:00:00.100Z'}),event('whole',7,0,{time:'2020-01-01T00:00:00Z'})]);
 assert.deepEqual(H.computeTop(single,{magType:'mww'}).ranked_records.map(e=>e.record_key),['whole','fraction']);
});
test('representative UTC update comparison preserves arbitrary decimal fractions beyond milliseconds',()=>{
 const na=combinedFixture('usgs-na-2020-2025','usgs',[event('same',9,0,{updated:'2025-01-01T00:00:00.0001Z'})]),mx=combinedFixture('usgs-mx-historical','usgs',[event('same',7,0,{updated:'2025-01-01T00:00:00.0009Z'})]);
 const result=H.computeCombinedTop([na,mx]);assert.equal(result.ranked_records[0].catalogue_id,'usgs-mx-historical');assert.equal(result.ranked_records[0].reported_magnitude,7);assert.deepEqual(result.ranked_records[0].provenance.map(p=>p.reported_update_utc),['2025-01-01T00:00:00.0001Z','2025-01-01T00:00:00.0009Z']);
 mx.events[0].updated='2025-01-01T00:00:00.000100000Z';assert.equal(H.computeCombinedTop([na,mx]).ranked_records[0].catalogue_id,'usgs-na-2020-2025');
});
/* The five large catalogues. The panels receive them from the real text of app.js, and the files come from the site through the real loader, which checks them. */
const folder='system/dist/large-catalogues/',G=require('../system/dist/large-catalogues/selection.js'),S=require('../system/dist/large-catalogues/store.js'),F=require('../system/dist/large-catalogues/files.js'),V=require('../system/dist/view-state.js');
const manifest=JSON.parse(fs.readFileSync(folder+'data/manifest.json','utf8')),source=file=>fs.readFileSync('system/dist/'+file,'utf8').replace(/\r/g,''),app=source('app.js'),cut=(text,from,to)=>text.slice(text.indexOf(from),text.indexOf(to,text.indexOf(from))+to.length);
const stopped=()=>new DOMException('Stopped','AbortError'),pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function later(name,fn){await fn();passed++;console.log('PASS '+name);}
// The few things of a document that a panel uses: its markup becomes elements that can be asked for, changed and read.
class Part{
 constructor(tag,attributes={},parent=null){Object.assign(this,{tag,attributes,parent,children:[],events:{},hidden:'hidden' in attributes,disabled:'disabled' in attributes,classList:{add(){}}});}
 set innerHTML(html){this.children=[];let at=this;for(const [,end,tag,rest,text] of html.matchAll(/<(\/?)(\w+)([^>]*)>|([^<]+)/g)){if(text)at.children.push(text);else if(end)at=at.parent;else{const made=new Part(tag,Object.fromEntries([...rest.matchAll(/([\w-]+)(?:="([^"]*)")?/g)].map(([,name,value=''])=>[name,value])),at);at.children.push(made);if(!['input','br'].includes(tag))at=made;}}}
 get textContent(){return this.children.map(child=>child.textContent??child).join('');}
 set textContent(text){this.children=[String(text)];}
 get value(){return this.chosen??(this.tag==='select'?this.querySelector('option[selected]')||this.querySelector('option'):this)?.attributes.value??'';}
 set value(value){this.chosen=String(value);}
 get tagName(){return this.tag.toUpperCase();}
 get dataset(){return {history:this.attributes['data-history'],openTop:this.attributes['data-open-top'],openRecord:this.attributes['data-open-record']};}
 get inside(){return this.children.flatMap(child=>child.tag?[child,...child.inside]:[]);}
 is(one){return [...one.matchAll(/^\w+|\.([\w-]+)|\[([\w-]+)(?:="([^"]*)")?\]/g)].every(([tag,name,key,value])=>name?this.attributes.class?.split(' ').includes(name):key?key in this.attributes&&(value??this.attributes[key])===this.attributes[key]:tag===this.tag);}
 matches(list){return list.split(',').some(path=>{const [own,...above]=path.split(/[ >]/).reverse();let up=this;return this.is(own)&&above.every(one=>{do up=up.parent;while(up&&!up.is(one));return up;});});}
 querySelectorAll(list){return this.inside.filter(node=>node.matches(list));}
 querySelector(list){return this.querySelectorAll(list)[0]||null;}
 contains(node){return node===this||this.inside.includes(node);}
 append(node){this.children.push(node);}
 setAttribute(name,value){this.attributes[name]=value;}
 focus(){document.activeElement=this;}
 addEventListener(type,run){(this.events[type]||=[]).push(run);}
 dispatchEvent({type}){for(const run of this.events[type]||[])run({currentTarget:this});}
}
// The parts of the page that the function uses. `wait` is the time of each file, and `agreed` the answer to the question before a download.
function page({wait=0,agreed=true,broken=0}={}){
 const seen={asked:[],files:[],menus:0,offers:0,kept:[]},downloads=new Map(),large=F.create({manifest,folder:'http://site/',onProgress:event=>downloads.set(event.url,event),fetch:(address,{signal}={})=>new Promise((resolve,reject)=>{
  const file=new URL(address).pathname.slice(1);seen.files.push(file);signal?.addEventListener('abort',()=>reject(stopped()),{once:true});setTimeout(()=>resolve(new Response(fs.readFileSync(folder+file))),wait);})});
 const state={registry,large,cache:new Map(),geography:countries,admin1:admin,registryHash:'registry-sha',basemap:'outlines',admin1Hash:'admin-sha',admin1Geometry:'state outlines'};
 const parts={state,G,V,t:key=>key,window:{LargeCatalogueStore:S},catalogues:()=>[...registry.catalogs,...large.catalogues],agreedDownload:catalog=>{seen.asked.push(catalog.id);return agreed;},downloadJobs:downloads,releaseLarge:id=>seen.kept.push(id),populateCatalogControls:()=>seen.menus++,renderWorldOffer:()=>seen.offers++,
  ensureAdmin1:async()=>{},loadPackage:async catalog=>({catalog,events:[],hashes:{events:'events-sha'}}),geographyEvidence:()=>({index_sha256:'countries-sha'}),fetchAsset:async url=>{if(broken-->0)throw Error('offline');return {data:url,hash:'sha of '+url};}};
 return {seen,state,load:new Function(...Object.keys(parts),'let tectonicLoading=null;'+cut(app,'async function loadRegionalData(','\n}\n')+'return loadRegionalData;')(...Object.values(parts))};
}
// The same question, row by row over the columns.
function plain(pack,f){
 const {entry,magnitude,time,texts}=pack,off=entry.fields.map(field=>field.values.map(value=>!!value.off)),before=(a,b)=>b[0]-a[0]||a[1]-b[1]||(a[2]<b[2]?-1:1),best=[],answer={eligible:0,other_event_types:0,without_magnitude:0};
 for(let i=0;i<pack.size;i++){
  const year=new Date(time[i]).getUTCFullYear(),last=best[9];
  if(year<f.yearFrom||year>f.yearTo||f.scope!=='footprint'&&pack.countryIds[pack.country[i]]!==f.scope||f.admin1&&pack.stateIds[pack.state[i]]!==f.admin1||f.magType!==H.ALL_TYPES&&(texts.magType.list[texts.magType.codes[i]]||H.MISSING)!==f.magType)continue;
  if(off.some((list,k)=>list[pack.codes[k][i]])){answer.other_event_types++;continue;}
  if(magnitude[i]===S.NONE){answer.without_magnitude++;continue;}
  answer.eligible++;if(last&&(magnitude[i]<last[0]||magnitude[i]===last[0]&&time[i]>last[1]))continue;
  best.push([magnitude[i],time[i],pack.events[i].source_event_id]);best.sort(before);best.length=Math.min(best.length,10);
 }
 return {...answer,ids:best.map(row=>row[2]),magnitudes:best.map(row=>row[0]/entry.magnitude_scale)};
}
// Distances with vectors in place of angles.
function nearPairs(rows,km){const points=rows.map(e=>{const p=e.latitude*Math.PI/180,l=e.longitude*Math.PI/180;return [Math.cos(p)*Math.cos(l),Math.cos(p)*Math.sin(l),Math.sin(p)];}),chord=2*Math.sin(km/6371.0088/2),pairs=[];for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++)if(Math.hypot(...points[i].map((x,k)=>x-points[j][k]))<=chord)pairs.push([rows[i].source_event_id,rows[j].source_event_id].sort().join());return pairs.sort();}
// Counted in the files of the providers with another programme: eligible records, those of other types, those without magnitude, the ten largest, with M ≥ 7 the records and the pairs within 25, 50, 100 and 200 km, and the records of some places. Of the questions, those of 1988 and 1991 have records without magnitude and fewer than ten with one.
const given={
 'comcat-global':{counts:[488813,0,0],ids:'official20041226005853450_30 official20110311054624120_30 official20100227063411530_30 us6000qw60 official20050328160936530_30 official20120411083836720_20 official20010623203314130_33 official20070912111026830_34 usp0006kdp usp000exfn',near:[651,81,221,613,1533],places:{MEX:5299,CHL:10005,JPN:4773,outside:362088},
  questions:[{scope:'CHL'},{scope:'MEX',admin1:'MEX-2723'},{scope:'outside'},{yearFrom:2010,yearTo:2012},{magType:'mb'},{scope:'JPN',yearFrom:2000,yearTo:2025,magType:'mww'}]},
 'scsn-hs2011':{counts:[500679,0,2283],ids:'3031111 14607652 9108652 3144585 628016 9966449 3031425 134894 3019681 3105173',near:[3,0,1,1,1],places:{MEX:29432,outside:11195},questions:[{scope:'MEX'},{scope:'USA',admin1:'USA-3521'},{yearFrom:1995,yearTo:2000},{scope:'USA',admin1:'USA-3520',yearFrom:1988,yearTo:1988}]},
 'scsn-gc2025':{counts:[806005,0,2512],ids:'3031111 14607652 9108652 38457511 3144585 628016 38443183 3031425 134894 3019681',near:[4,0,1,1,2],places:{MEX:38266,outside:13652},questions:[{scope:'MEX',admin1:'MEX-2706'},{scope:'USA'},{yearFrom:2019,yearTo:2020},{magType:'w'},{scope:'USA',admin1:'USA-3520',yearFrom:1991,yearTo:1991}]},
 'scedc-qtm':{counts:[1811362,0,0],ids:'14607652 14565620 14745580 31957759 14383980 14607836 10736069 15200401 14607924 15199681',near:[1,0,0,0,0],places:{MEX:63440,outside:7661},questions:[{scope:'MEX'},{scope:'USA',admin1:'USA-3521'},{yearFrom:2012,yearTo:2017}]},
 'geonet-nz':{counts:[698141,9148,6789],ids:'2016p858000 3124785 2020p458203 2021p169083 3366146 731516 1121473 1780673 1133833 2103645',near:[13,0,2,6,15],places:{NZL:470608,outside:243470},questions:[{scope:'NZL'},{scope:'NZL',admin1:'NZL-3334'},{scope:'outside'},{yearFrom:1987,yearTo:1995}]}
};
(async()=>{
 const site=page(),opened={};
 for(const [id,expected] of Object.entries(given))await later('large '+id+': the ten largest, the counts and what is left out are those of its columns and of the files of its provider',async()=>{
  const data=await site.load(id),{pack,catalog}=data;opened[id]=data;
  assert.equal(data.large,true);assert.equal(catalog.id,id);assert(site.state.cache.get(id)===pack);assert(!('events' in data));assert.equal(data.hashes.events,catalog.sha256);assert.equal(data.tectonics,'data/tectonic-plates.geojson');
  // The menus: every record has a country or none, a state or none, and a type or none.
  const size=pack.size,sum=list=>list.reduce((n,item)=>n+item.n,0);assert.equal(sum(data.countries),size);for(const [place,n] of Object.entries(expected.places))assert.equal(data.countries.find(c=>c.id===place).n,n,id+' '+place);assert(sum(data.admin1.regions)<=size);assert(data.admin1.regions.every(r=>r.n>0&&r.label.en&&r.label.es&&data.countries.some(c=>c.id===r.country_id)));
  assert(data.countries.every(c=>c.n>0&&c.label.en&&c.label.es));if(!catalog.magnitude_type_status)assert.equal(sum(data.magTypes),size);
  const whole=H.computeLargeTop(data);assert.equal(whole.filters.scope,'footprint');assert.equal(whole.filters.magType,H.ALL_TYPES);assert.equal(whole.source_records,size);
  assert.deepEqual([whole.eligible_records,whole.left_out.other_event_types,whole.left_out.without_magnitude],expected.counts);assert.equal(expected.counts.reduce((a,b)=>a+b),size);assert.deepEqual(whole.ranked_records.map(e=>e.source_record_key),expected.ids.split(' '));
  for(const question of [{},...expected.questions]){
   const result=H.computeLargeTop(data,question),own=plain(pack,result.filters),name=id+' '+JSON.stringify(question);
   assert.deepEqual({eligible:result.eligible_records,...result.left_out,ids:result.ranked_records.map(e=>e.source_record_key),magnitudes:result.ranked_records.map(e=>e.reported_magnitude)},own,name);
   assert.deepEqual(result.ranked_records.map(e=>[e.rank,e.record_key]),own.ids.map((key,i)=>[i+1,id+'~'+key]),name);assert(result.ranked_records.every(e=>e.catalogue_id===id&&(e.depth_km===null||Number.isFinite(e.depth_km))&&(e.place===null)===!pack.fields.includes('place')),name);
  }
  // The rows of a period, in order of time, are as many as its count.
  const query={yearFrom:catalog.years[1]-1,magMin:5},rows=Array.from(data.rows(query));assert.equal(rows.length,data.counts(query));assert(rows.every((e,i)=>e.mag>=5&&(!i||rows[i-1].time<=e.time)));
  assert.throws(()=>H.computeLargeTop(data,{scope:'NA'}),/HISTORY_SCOPE/);assert.throws(()=>H.computeLargeTop(data,{yearFrom:catalog.years[0]-1}),/HISTORY_YEARS/);assert.throws(()=>H.computeLargeTop(data,{magType:'no such type'}),/HISTORY_TYPE/);assert.throws(()=>H.computeLargeTop(data,{admin1:data.admin1.regions[0].id}),/HISTORY_ADMIN1/);
  assert.throws(()=>H.computeCombinedTop([data]),/HISTORY_SOURCE/);
 });
 for(const [id,{near}] of Object.entries(given))await later('large '+id+': pairs of M >= 7 by distance only',async()=>{
  // The panel takes the few large records out of the package before it looks for pairs.
  const data=await site.load(id),rows=Array.from(data.rows({magMin:7}));data.events=rows;assert.equal(rows.length,near[0]);assert(rows.every(e=>e.mag>=7));
  const f=H.defaults(data,'recurrence');assert.equal(f.scope,'footprint');assert.equal(f.magType,H.ALL_TYPES);
  for(const [i,radiusKm] of [25,50,100,200].entries()){const result=H.computeRecurrence(data,{radiusKm});assert.deepEqual([result.located_records,result.pair_count],[near[0],near[i+1]],id+' '+radiusKm);assert.deepEqual(result.pairs.map(p=>[p.record_a,p.record_b].sort().join()).sort(),nearPairs(rows,radiusKm));assert.equal(result.records.filter(e=>e.in_proximity_pair).length,result.paired_records);}
  const {counts}=given[id],result=H.computeRecurrence(data);assert.deepEqual(result.left_out,{other_event_types:counts[1],without_magnitude:counts[2]});
  if(id==='comcat-global'){const mww=H.computeRecurrence(data,{magType:'mww'});assert.deepEqual([mww.located_records,mww.pair_count],[218,98]);assert.equal(H.computeRecurrence(data,{scope:'DEU'}).located_records,0);}
  actual.push({catalogue:id,eligible_records:counts[0],largest:opened[id].top({},1)[0].mag,large_records:near[0],pairs:near[3]});
 });
 await later('the files of a large catalogue name it with its version, filters, citation and what was left out, and give no invented place',async()=>{
  for(const [id,filters] of [['comcat-global',{scope:'MEX',yearFrom:2000,yearTo:2020}],['geonet-nz',{scope:'NZL'}]]){
   const data=await site.load(id),{entry}=data.catalog,top=H.computeLargeTop(data,filters);data.events=Array.from(data.rows({magMin:7}));const near=H.computeRecurrence(data,{scope:'footprint'});
   for(const result of [top,near]){
    const rows=parseCSV(H.csv(result)),evidence=JSON.parse(rows.find(r=>r[0]==='evidence').at(-1)),json=JSON.parse(JSON.stringify(result));assert(rows.every(r=>r.length===17));
    const records=rows.filter(r=>r[0]==='record'),place=rows[0].indexOf('place');assert.equal(records.length,(result.ranked_records||result.records).length);assert(records.every(r=>entry.files.places?r[place]:!r[place]));assert.equal(rows.filter(r=>r[0]==='pair').length,result.pairs?.length||0);
    for(const own of [evidence,json]){const input=own.input.catalogues?.[0]||own.input;assert.equal(input.catalogue_id,id);assert.equal(input.version,'sha256:'+entry.files.columns.sha256);assert.deepEqual(input.citation,entry.citation);assert.equal(input.terms,entry.terms.en);assert.equal(input.records,entry.events);assert.deepEqual(own.filters,result.filters);assert.deepEqual(own.left_out,result.left_out);assert(own.limits.length&&own.rule);}
   }
  }
  // Only GeoNet has types of event that are hidden at first: the explosions that the catalogue of 2025 labels are counted. And GeoNet gives more decimals than the site keeps.
  const {pack}=opened['scsn-gc2025'],k=pack.entry.fields.findIndex(field=>field.name==='event_type'),{values}=pack.entry.fields[k];assert(values.every(value=>!value.off));assert.deepEqual(['ex','ts'].map(code=>pack.codes[k].filter(i=>values[i].code===code).length),[7,1]);
  const {left_out,limits,rule,ranked_records:[largest]}=H.computeLargeTop(opened['geonet-nz']);assert.equal(left_out.other_event_types,9148);assert(limits.some(text=>text.includes('only GeoNet has them')));assert.equal(largest.reported_magnitude,7.8204);assert(rule.magnitude.includes('four decimals at most'));
 });
 await later('near the coast: the quick distance is the whole one, and the longitudes of a map stay together across 180 degrees',async()=>{
  const {regions}=opened['comcat-global'],world=await site.state.large.world(),rows=Array.from(opened['comcat-global'].rows({magMin:7,country:'outside'}));assert.equal(rows.length,468);
  for(const id of ['NZL','FJI','CHL']){const features=[{geometry:{type:'Polygon',coordinates:world[regions.countries.find(c=>c.id===id).outline].rings}}];let near=0;for(const e of rows){const quick=H.boundaryDistance(e,features,100),full=H.boundaryDistance(e,features);if(full<=100){near++;assert.equal(quick,full);}else assert(quick===null||quick>100);}assert(near>0,id);}
  const data=await site.load('comcat-global');data.events=rows.concat(Array.from(opened['comcat-global'].rows({magMin:7,country:'NZL'})));data.geometry={features:[{properties:{ISO_A3:'NZL'},geometry:{type:'Polygon',coordinates:world[regions.countries.find(c=>c.id==='NZL').outline].rings}}]};
  const land=H.computeRecurrence(data,{scope:'NZL'}),coast=H.computeRecurrence(data,{scope:'NZL',includeOffshore:true});assert.equal(coast.located_records,land.located_records+coast.nearby_unassigned_records);assert(coast.nearby_unassigned_records>0);assert.throws(()=>H.computeRecurrence({...data,geometry:null},{scope:'NZL',includeOffshore:true}),/HISTORY_GEOMETRY/);
  assert.equal(H.firstLongitude([170,-175,179,-179]),170);assert.equal(H.firstLongitude([-120,-100]),-120);assert.equal(H.firstLongitude([]),-180);
 });
 await later('a large catalogue is only downloaded when it is accepted, can be stopped and asked for again at once, and stays in memory',async()=>{
  const refused=page({agreed:false});await assert.rejects(refused.load('scsn-hs2011'),{name:'AbortError'});assert.deepEqual([refused.seen.files.length,refused.state.cache.size,refused.seen.menus],[0,0,0]);
  const slow=page({wait:200}),first=new AbortController(),amounts=[],one=slow.load('scsn-hs2011',{signal:first.signal,onProgress:(loaded,total)=>amounts.push([loaded,total])});one.catch(()=>{});await pause(10);first.abort();
  const again=slow.load('scsn-hs2011',{signal:new AbortController().signal,onProgress:(loaded,total)=>amounts.push([loaded,total])});await assert.rejects(one,{name:'AbortError'});assert.equal(slow.state.cache.size,0);
  const data=await again;assert.equal(data.pack.size,502962);assert(amounts.length);assert(amounts.every(([loaded,total])=>loaded<=total&&total===data.catalog.bytes));assert.deepEqual([slow.seen.menus,slow.seen.offers],[1,1]);
  const files=slow.seen.files.length;assert((await slow.load('scsn-hs2011')).pack===data.pack);assert.equal(slow.seen.files.length,files);assert.equal(slow.seen.asked.length,2);
  // The outlines of the plates are asked for again after a failure, also with one of the first four.
  const broken=page({broken:1});await assert.rejects(broken.load(registry.catalogs[0].id),/offline/);const older=await broken.load(registry.catalogs[0].id);
  assert.deepEqual(Object.keys(older),['catalog','events','hashes','tectonics','tectonicHash','geography','admin1','geometry','admin1Geometry','geographyEvidence']);assert.deepEqual(older.hashes,{events:'events-sha',registry:'registry-sha'});assert.equal(broken.seen.asked.length,0);await assert.rejects(broken.load('unknown'),/invalidPackage/);
 });
 for(const mode of ['top','recurrence'])await later('the panel «'+mode+'» is written before the question about a download, the last choice wins, and a stopped download returns to the view before',async()=>{
  globalThis.document={activeElement:null,createElement:tag=>new Part(tag)};
  const element=new Part('section'),asked=[],q=list=>element.querySelector(list),control=name=>q('[data-history="'+name+'"]'),use=(node,type)=>{node.focus();node.dispatchEvent({type});return pause(1);},choose=(name,value)=>{control(name).value=value;return use(control(name),'change');};
  // The large ones have to be waited for. What the panel shows when it asks for one is noted.
  let deaf=false;const loadData=(id,{signal})=>opened[id]?new Promise((resolve,reject)=>{signal.addEventListener('abort',()=>deaf||reject(stopped()));asked.push({id,signal,ready:control('yearFrom').disabled&&document.activeElement===control('catalogueId'),answer(){resolve({...opened[id]});return pause(1);}});}):combinedFixture(id,'usgs',[event(id,7)]);
  const panel=H.mount(element,{mode,loadData,getLanguage:()=>'es',getCatalogs:()=>registry.catalogs,getLarge:()=>site.state.large.catalogues}),shown=()=>[panel.getResult()?.filters.catalogueId,q('.history-status').textContent],message='Descarga cancelada. Sigues en la vista anterior.';
  const stop=async first=>{await choose('catalogueId','scedc-qtm');q('.history-download button').onclick();await pause(1);assert.deepEqual(shown(),[first,message]);assert.equal(control('catalogueId').value,first);};
  await panel.activate();await stop(mode==='top'?'all':'ssn-mx-historical');
  await choose('catalogueId','scsn-hs2011');await choose('catalogueId','geonet-nz');assert(asked.every(one=>one.ready));assert.deepEqual(asked.map(one=>one.signal.aborted),[true,true,false]);assert(!panel.getResult());
  await asked[2].answer();assert.deepEqual(shown(),['geonet-nz','']);assert(!control('yearFrom').disabled);await stop('geonet-nz');
  // Also when the file has come and only the outlines of the plates are missing: what arrives later changes nothing.
  deaf=true;await choose('catalogueId','scsn-gc2025');q('.history-download button').onclick();await pause(1);assert.deepEqual(shown(),['geonet-nz',message]);await asked.at(-1).answer();assert.deepEqual(shown(),['geonet-nz',message]);deaf=false;
  if(mode==='top'){
   // A figure of the article finds the list as it opens, also after a stopped download. For the page, the button of ComCat is a change, with which it leaves the figure.
   panel.restore();await pause(1);assert.deepEqual(shown(),['all','']);await stop('all');panel.restore();await pause(1);assert.deepEqual(shown(),['all','']);
   await choose('scope','MEX');let changes=0;const offer=q('[data-open-world]');offer.addEventListener('change',()=>changes++);await use(offer,'click');assert.equal(changes,1);await asked.at(-1).answer();assert.deepEqual([...shown(),panel.getResult().eligible_records],['comcat-global','',488813]);
   await choose('scope','NGA');assert.equal(q('.history-metric').textContent,'1registro clasificado1 registro cumple estos criterios');
  }
  delete globalThis.document;
 });
 test('the words of the large catalogues are the same in both languages, with the same blanks, and say why there is no list of the nine',()=>{
  const words=new Function(cut(source('history-explorer.js'),'const largeText={','\n  };')+'return largeText;')(),blanks=text=>(text.match(/\{\w+\}/g)||[]).sort();
  assert.deepEqual(Object.keys(words.en),Object.keys(words.es));for(const key of Object.keys(words.en)){assert(words.en[key]&&words.es[key],key);assert.deepEqual(blanks(words.en[key]),blanks(words.es[key]),key);}
  assert.equal(words.es.nine,'No hay lista conjunta de los nueve: repetiría el mismo sismo con varias magnitudes. Los diez mayores de los nueve son los de ComCat mundial.');assert.equal(words.en.nine,'There is no joint list of the nine: it would repeat the same earthquake with several magnitudes. The ten largest of the nine are those of world ComCat.');
  // And it is true: no other catalogue reaches the tenth magnitude of ComCat.
  const tenth=opened['comcat-global'].top({},10)[9].mag,largest=Object.keys(given).slice(1).map(id=>opened[id].top({},1)[0].mag).concat(registry.catalogs.flatMap(c=>H.computeCombinedTop([input(c.id)]).ranked_records[0].reported_magnitude));assert.equal(largest.length,8);assert(Math.max(...largest)<tenth);
 });
 console.log(JSON.stringify({passed,actual}));
})().catch(error=>{console.error(error);process.exitCode=1;});
