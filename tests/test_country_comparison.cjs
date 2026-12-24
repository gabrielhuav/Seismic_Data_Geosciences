'use strict';
// Numbers as the page writes them in each language.
new Function(require('node:fs').readFileSync(require('node:path').join(__dirname,'../system/dist/preferences.js'),'utf8').split('(function (root)')[0])();
const assert=require('node:assert/strict'),fs=require('node:fs'),C=require('../system/dist/country-comparison.js');
const registry=JSON.parse(fs.readFileSync('system/dist/data/catalogs.json','utf8')),catalog=registry.catalogs.find(c=>c.id==='usgs-na-2020-2025');
const pack=JSON.parse(fs.readFileSync('system/dist/'+catalog.events_url,'utf8')),geo=JSON.parse(fs.readFileSync('system/dist/data/country-index.json','utf8'));
const events=pack.rows.map((r,i)=>Object.assign(Object.fromEntries(pack.fields.map((k,j)=>[k,r[j]])),{country_id:geo.catalogs[catalog.id].country_ids[i]}));
const input={catalog,events,hashes:{events:catalog.sha256},geographyEvidence:{sha256:'fixture-country-sha'}};
const before=JSON.stringify(input);let checks=0;
function test(name,fn){fn();checks++;console.log('PASS '+name);}
test('same-source comparison preserves row identifiers, exact types and common time criteria',()=>{
 const result=C.compute(input);assert.equal(JSON.stringify(input),before);
 for(const c of result.countries){const rows=events.filter(e=>e.country_id===c.country_id&&Number(e.time.slice(0,4))>=2020&&Number(e.time.slice(0,4))<=2025&&e.mag>=4.5&&e.magType==='mww');assert.equal(c.record_count,rows.length);assert.deepEqual(c.ordered_record_ids,rows.map(e=>e.id));assert.equal(c.annual_counts.reduce((n,y)=>n+y.record_count,0),rows.length);}
 assert.equal(result.input.hashes.events,catalog.sha256);assert(result.limits.some(s=>s.includes('Completeness')));
});
test('changing countries uses the same single USGS catalogue and never imports SSN or NRCan as comparable populations',()=>{
 const r=C.compute(input,{countryA:'CAN',countryB:'USA'});assert.equal(r.input.catalogue_id,catalog.id);assert.deepEqual(r.countries.map(c=>c.country_id),['CAN','USA']);
 assert.throws(()=>C.compute({...input,catalog:{id:'ssn-mx-historical',provider:'ssn'}}));assert.throws(()=>C.compute(input,{countryA:'CAN',countryB:'CAN'}));assert.throws(()=>C.compute(input,{yearFrom:1900}));assert.throws(()=>C.compute(input,{magType:''}));
});
test('empty bins and unknown measurements stay explicit without fabricated means',()=>{
 const empty=C.compute(input,{minMag:10});assert(empty.countries.every(c=>c.record_count===0&&c.magnitude.mean===null&&c.depth_km.mean===null&&c.annual_counts.every(y=>y.record_count===0)));
 assert(C.chart(empty,'en').includes('zero means zero selected rows'));assert(C.chart(empty,'es').includes('<title>Conteos anuales'));
});
test('CSV and JSON preserve filters, source hashes and every selected record without silently truncating',()=>{
 const result=C.compute(input),csv=C.csv(result);assert(csv.includes(catalog.sha256));assert(csv.includes('fixture-country-sha'));assert(csv.includes('summary,'));assert(csv.includes('annual,'));
 const records=csv.split('\r\n').filter(s=>s.startsWith('record,'));assert.equal(records.length,result.countries.reduce((n,c)=>n+c.record_count,0));
 for(const c of result.countries)for(const id of c.ordered_record_ids)assert(csv.includes(id));assert.equal(JSON.parse(JSON.stringify(result)).filters.magType,'mww');
});
test('shared magnitude bins use exact quarter-unit edges and retain boundary rows once',()=>{
 const rows=[
  ['ca-a','CAN',4.5,null],['ca-b','CAN',4.75,null],['ca-c','CAN',5,null],['ca-d','CAN',5.25,null],
  ['mx-a','MEX',4.74,0],['mx-b','MEX',4.99,12],['mx-c','MEX',5.49,null],['mx-d','MEX',7.8,30],
 ].map(([id,country_id,mag,depth])=>({id,country_id,mag,depth,magType:'mww',time:'2022-05-01T00:00:00Z'}));
 rows.push({id:'outside','country_id':'outside',mag:9,depth:5,magType:'mww',time:'2022-05-01T00:00:00Z'});
 rows.push({id:'different-type','country_id':'CAN',mag:6,depth:5,magType:'mb',time:'2022-05-01T00:00:00Z'});
 rows.push({id:'unknown','country_id':'CAN',mag:null,depth:5,magType:'mww',time:'2022-05-01T00:00:00Z'});
 const fixture={catalog:{id:'usgs-na-2020-2025',provider:'usgs',years:[2020,2025]},events:rows},original=structuredClone(fixture),result=C.compute(fixture);
 assert.deepEqual(fixture,original);
 assert.deepEqual(result.distribution.edges,[4.5,4.75,5,5.25,5.5,5.75,6,6.25,6.5,6.75,7,7.25,7.5,7.75,8]);
 assert.equal(result.distribution.bin_width,.25);assert.equal(result.distribution.normalization,'none');
 assert.deepEqual(result.countries[0].magnitude_bins.map(x=>x.record_count),[1,1,1,1,0,0,0,0,0,0,0,0,0,0]);
 assert.deepEqual(result.countries[1].magnitude_bins.map(x=>x.record_count),[1,1,0,1,0,0,0,0,0,0,0,0,0,1]);
 for(const country of result.countries)assert.equal(country.magnitude_bins.reduce((n,b)=>n+b.record_count,0),country.record_count);
 assert.equal(result.countries[0].depth_km.mean,null);assert.equal(result.countries[0].depth_km.n,0);
 assert.equal(result.countries[1].depth_km.mean,14);assert.equal(result.countries[1].depth_km.n,3);
 const restricted=C.compute(fixture,{minMag:4.6});assert.equal(restricted.countries[0].record_count,3);assert.equal(restricted.countries[1].record_count,4);assert.equal(restricted.distribution.edges[0],4.5);
});
test('empty distributions and singleton uncertainty do not turn missing summaries into zero',()=>{
 const empty=C.compute(input,{minMag:10});assert.deepEqual(empty.distribution.edges,[10,10.25]);
 for(const country of empty.countries){assert.equal(country.magnitude.minimum,null);assert.equal(country.magnitude.maximum,null);assert.equal(country.magnitude.sample_sd,null);assert.deepEqual(country.magnitude_bins,[{lower:10,upper:10.25,record_count:0}]);}
 assert(C.distributionChart(empty,'en').includes('not no physical earthquakes'));
 const one={catalog:{id:'usgs-na-2020-2025',provider:'usgs',years:[2020,2025]},events:[{id:'one','country_id':'CAN',time:'2022-01-01T00:00:00Z',mag:5,magType:'mww',depth:null}]};
 const result=C.compute(one);assert.equal(result.countries[0].magnitude.mean,5);assert.equal(result.countries[0].magnitude.sample_sd,null);assert.equal(result.countries[0].depth_km.mean,null);assert.equal(result.countries[1].magnitude.mean,null);
 assert(result.countries.every(country=>country.magnitude_bins.length===result.distribution.edges.length-1));
});
test('real regional magnitude-bin counts independently match each retained row and both chart models',()=>{
 const result=C.compute(input);assert.deepEqual(result.countries.map(c=>c.record_count),[15,53]);
 for(const country of result.countries){
  const selected=events.filter(e=>e.country_id===country.country_id&&Number(e.time.slice(0,4))>=2020&&Number(e.time.slice(0,4))<=2025&&e.mag>=4.5&&e.magType==='mww');
  for(const bin of country.magnitude_bins)assert.equal(bin.record_count,selected.filter(e=>e.mag>=bin.lower&&e.mag<bin.upper).length);
  assert.equal(country.magnitude.minimum,Math.min(...selected.map(e=>e.mag)));assert.equal(country.magnitude.maximum,Math.max(...selected.map(e=>e.mag)));
 }
 for(const lang of ['en','es']){assert(C.chart(result,lang).includes('role="img"'));assert(C.distributionChart(result,lang).includes('role="img"'));}
});
test('Figure 7 of the article keeps the charts and the file that were published',()=>{
 const sha=text=>require('node:crypto').createHash('sha256').update(text).digest('hex'),result=C.compute(input);
 assert.equal(sha(['en','es'].map(lang=>C.chart(result,lang)+C.distributionChart(result,lang)).join('')+C.csv(result)),'743227a58300cdde2141b912e34bbdbf044bb48a319f658f51ad85ebf5cf4217');
});

/* The second source: world ComCat, with the fields that the main program gives of a large catalogue. */
const zlib=require('node:zlib'),large='../system/dist/large-catalogues/',{NONE}=require(large+'store.js'),R=require(large+'rows.js'),G=require(large+'selection.js'),V=require('../system/dist/view-state.js');
const world=(()=>{
 const read=file=>fs.readFileSync('system/dist/large-catalogues/data/'+file),unpack=file=>new Uint8Array(zlib.gunzipSync(read(file.path))),manifest=JSON.parse(read('manifest.json')),entry=manifest.catalogues.find(c=>c.key==='comcat-global');
 const regions=JSON.parse(Buffer.from(unpack(manifest.regions)).toString()),pack=R.open(entry,manifest,Object.fromEntries(Object.entries(entry.files).map(([name,file])=>[name,unpack(file)])),regions),names=new Map(regions.countries.map(c=>[c.id,{en:c.en,es:c.es}]));
 return {pack,large:true,catalog:pack.catalog,hashes:pack.hashes,geographyEvidence:{regions_sha256:manifest.regions.sha256},countries:[...G.countriesOf(pack.events.parts)].map(([id,n])=>({id,n,label:names.get(id)||{en:id,es:id}})),
  magTypes:[...G.choices([pack]).counts.magType].map(([id,n])=>({id,n})),rows:filters=>G.filter([pack],{...V.catalogDefaults(pack.catalog),...filters},'oldest')};
})();
test('world ComCat opens with Mexico and Chile, and any two countries have what a plain loop over the columns finds',()=>{
 assert.deepEqual(C.compute(world).countries.map(c=>[c.country_id,c.label.es,c.record_count]),[['MEX','México',118],['CHL','Chile',499]]);
 const {pack}=world,types=pack.texts.magType,scale=pack.entry.magnitude_scale;
 for(const [countryA,countryB,magType,minMag,yearFrom,yearTo] of [['MEX','CHL','mb',5,1980,2025],['JPN','IDN','mb',4,1980,2025],['USA','CAN','mww',5,2000,2025],['MEX','DEU','mww',4,2010,2025],['NZL','PNG','mb',5,2016,2020]]){
  const result=C.compute(world,{countryA,countryB,magType,minMag,yearFrom,yearTo});
  for(const country of result.countries){
   const found=[];for(let i=0;i<pack.size;i++){const year=new Date(pack.time[i]).getUTCFullYear();if(pack.countryIds[pack.country[i]]===country.country_id&&types.list[types.codes[i]]===magType&&year>=yearFrom&&year<=yearTo&&pack.magnitude[i]!==NONE&&pack.magnitude[i]>=minMag*scale)found.push({year,mag:pack.magnitude[i]/scale,depth:pack.depth[i]===NONE?null:pack.depth[i]/1000});}
   assert.equal(country.record_count,found.length);assert.deepEqual(country.records.map(e=>[e.year,e.mag,e.depth_km]),found.map(e=>[e.year,e.mag,e.depth]));
   assert.deepEqual(country.annual_counts.map(y=>y.record_count),Array.from({length:yearTo-yearFrom+1},(_,i)=>found.filter(e=>e.year===yearFrom+i).length));
   for(const bin of country.magnitude_bins)assert.equal(bin.record_count,found.filter(e=>e.mag>=bin.lower&&e.mag<bin.upper).length);
   if(found.length)assert(Math.abs(country.magnitude.mean-found.reduce((sum,e)=>sum+e.mag,0)/found.length)<1e-9);else assert.equal(country.magnitude.mean,null);
  }
 }
});
test('each source has its own countries, years, types and smallest magnitude, and no other catalogue is a source',()=>{
 for(const wrong of [{countryB:'outside'},{countryB:'boundary'},{countryB:'XXX'},{countryB:'MEX'},{yearFrom:1979},{yearTo:2026},{yearFrom:2010,yearTo:2009},{minMag:3.9},{magType:'__missing__'},{magType:'not-a-type'}])assert.throws(()=>C.compute(world,wrong),/COMPARISON_/,JSON.stringify(wrong));
 for(const wrong of [{countryB:'CHL'},{yearFrom:1980},{minMag:3.4}])assert.throws(()=>C.compute(input,wrong),/COMPARISON_/,JSON.stringify(wrong));
 assert.deepEqual(Object.keys(C.sources),['usgs-na-2020-2025','comcat-global']);
 for(const id of ['geonet-nz','scsn-gc2025','usgs-mx-historical','all-catalogs'])assert.throws(()=>C.compute({...world,catalog:{...world.catalog,id}}),/COMPARISON_SOURCE/);
});
test('46 years: some years on the axis, one tooltip with both counts for each year, and no number on every point',()=>{
 const result=C.compute(world);
 for(const [lang,mexico] of [['en','Mexico'],['es','México']]){
  const svg=C.chart(result,lang);assert.deepEqual([...svg.matchAll(/y="331" text-anchor="middle">(\d+)</g)].map(m=>Number(m[1])),[1980,1990,2000,2010,2020]);
  assert(!svg.includes('comparison-value'));assert.equal([...svg.matchAll(/fill="transparent"><title>/g)].length,46);
  const y=result.countries.map(c=>c.annual_counts.find(v=>v.year===2010).record_count);assert(svg.includes(`<title>2010 · ${mexico}: ${y[0]} · Chile: ${y[1]}</title>`));
 }
 assert(C.distributionChart(result,'es').includes('>5.25–5.5<'));assert(C.distributionChart(result,'fr').includes('>5.25–5.5<'));assert(C.distributionChart(result,'en').includes('>5.25–5.5<'));
});
test('the files of ComCat name their source and its terms, and keep every selected record',()=>{
 const result=C.compute(world),lines=C.csv(result).trimEnd().split('\r\n');
 assert.equal(lines.length,1+2+2*46+118+499);assert(lines.slice(1).every(line=>line.includes(',comcat-global,1980,2025,5,mb,')&&line.includes(world.hashes.events)));
 const {input:source,limits}=JSON.parse(JSON.stringify(result));assert.equal(source.catalogue_id,'comcat-global');assert(source.catalogue.citation[0].includes('F7MS3QZH'));assert(source.catalogue.terms.es&&source.catalogue.source_page);assert(limits[0].includes('world ComCat'));
});

/* The panel itself, in a small stand-in for the page. */
async function panel(){
 const {container,settle}=require('./small_page.cjs'),page=container(),q=selector=>page.querySelector(selector),jobs=[];let language='en',figure=false,deaf=false,held=false,loads=0,list=[catalog];
 const view=C.mount(page,{autoLoad:false,getLanguage:()=>language,getCatalogs:()=>list,sizeNote:c=>c.large?' · 10.7 MB':'',failureText:error=>error.message,startsOver:()=>figure,
  loadData:(id,{signal,onProgress})=>id===catalog.id&&!held?Promise.resolve(++loads&&input):new Promise((resolve,reject)=>{jobs.push({resolve:()=>resolve(id===catalog.id?input:world),reject,onProgress});signal.addEventListener('abort',()=>deaf||reject(Object.assign(Error('stopped'),{name:'AbortError'})));})});
 const source=()=>q('[data-compare-source]').value,counts=()=>page.querySelectorAll('.comparison-count strong').map(node=>node.textContent),status=()=>q('.comparison-status').textContent;
 const choose=async id=>{q('[data-compare-source]').value=id;q('[data-compare-source]').dispatch('change');await settle();},write=(name,value)=>{q(`[data-compare="${name}"]`).value=value;q(`[data-compare="${name}"]`).dispatch('input');};
 await view.activate();assert.deepEqual([source(),counts()],[catalog.id,['15','53']]);
 // The list of the large catalogues can arrive later than the panel.
 assert.equal(q('[data-compare-source]').options.length,1);list=[catalog,world.catalog];await view.activate();assert.deepEqual([loads,counts()],[1,['15','53']]);
 assert.deepEqual(q('[data-compare-source]').options.map(o=>o.textContent),['USGS North America · 2020–2025','USGS world ComCat · 1980–2025 · 10.7 MB']);
 assert(q('.comparison-catalogue p').textContent.startsWith('Each comparison uses one catalogue, so that networks and magnitudes are not mixed. Only epicentres on land have a country: 73%'));
 // While the other one is on its way nothing can be computed, and Cancel goes back to the comparison that there was.
 await choose('comcat-global');assert.equal(q('.comparison-run').disabled,true);assert.deepEqual(counts(),[]);
 jobs[0].onProgress(5350000,10700000);assert.equal(q('.comparison-download').hidden,false);assert(q('.comparison-download').textContent.startsWith('5.4 of 10.7 MB'));
 q('[data-compare-cancel]').dispatch('click');await settle();assert.deepEqual([source(),counts()],[catalog.id,['15','53']]);assert(status().startsWith('Download cancelled.'));
 // Quick changes: the last choice wins, and an answer that arrives late changes nothing.
 await choose('comcat-global');await choose(catalog.id);assert.deepEqual([source(),counts(),loads],[catalog.id,['15','53'],1]);
 deaf=true;await choose('comcat-global');figure=true;await view.activate();figure=deaf=false;jobs[2].resolve();await settle();assert.deepEqual([source(),view.getResult().input.catalogue_id,counts(),loads],[catalog.id,catalog.id,['15','53'],2]);
 // A download that fails says so, leaves the other comparison and can be repeated.
 await choose('comcat-global');jobs[3].reject(Error('No connection.'));await settle();assert.equal(status(),'USGS world ComCat · 1980–2025 could not be loaded: No connection.');assert.deepEqual(counts(),['15','53']);
 q('[data-compare-retry]').dispatch('click');await settle();jobs[4].resolve();await settle();assert.deepEqual([source(),counts()],['comcat-global',['118','499']]);assert.equal(q('[data-compare-retry]').hidden,true);
 assert(q('.comparison-catalogue p').textContent.includes('74%'));assert.equal(q('[data-compare="countryA"]').options.length,162);
 // Changes wait for the button, and the files with them.
 write('countryB','DEU');write('magType','mww');assert.equal(view.getResult(),null);assert.equal(q('[data-format="csv"]').disabled,true);
 q('form').dispatch('submit');assert.deepEqual(counts(),[String(plainCount('MEX','mww',5)),'0']);assert(page.textContent.includes('Try another magnitude type'));
 write('yearFrom','1970');q('form').dispatch('submit');assert.equal(status(),'Write years from 1980 to 2025.');
 language='es';await view.activate();assert.equal(q('[data-compare="countryB"]').options.find(o=>o.value==='DEU').textContent.startsWith('Alemania · '),true);
 // Figure 7 is the comparison of the start, whatever was compared before.
 figure=true;await view.activate();assert.deepEqual([source(),counts(),q('[data-compare="magType"]').value],[catalog.id,['15','53'],'mww']);
 // The file is here and the program prepares it, deaf to the stop: the stop counts all the same, and what arrives later changes nothing.
 const cancel=async()=>{q('[data-compare-cancel]').dispatch('click');await settle();};
 deaf=true;await choose('comcat-global');jobs[5].onProgress(1,1);await cancel();assert.deepEqual([source(),counts()],[catalog.id,['15','53']]);jobs[5].resolve();await settle();assert.deepEqual([source(),counts()],[catalog.id,['15','53']]);deaf=false;
 // Stopped while the comparison of the start was still on its way: that one opens, and not an empty page.
 write('minMag','5');held=true;view.activate();await settle();await choose('comcat-global');jobs[7].onProgress(1,2);await cancel();assert.deepEqual([jobs.length,source(),counts()],[9,catalog.id,[]]);
 jobs[8].resolve();await settle();assert.deepEqual([source(),counts(),q('.comparison-run').disabled],[catalog.id,['15','53'],false]);
 checks++;console.log('PASS the panel changes of source, cancels, repeats and goes back to Figure 7');
}
function plainCount(country,type,least){const {pack}=world;let n=0;for(let i=0;i<pack.size;i++)if(pack.countryIds[pack.country[i]]===country&&pack.texts.magType.list[pack.texts.magType.codes[i]]===type&&pack.magnitude[i]>=least*pack.entry.magnitude_scale)n++;return n;}
panel().then(()=>console.log(JSON.stringify({passed:checks,default_counts:C.compute(input).countries.map(c=>({country:c.country_id,n:c.record_count,mean:c.magnitude.mean,sd:c.magnitude.sample_sd}))})),error=>{console.error(error);process.exitCode=1;});
