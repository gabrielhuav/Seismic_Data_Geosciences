'use strict';
const assert=require('node:assert/strict');
const Q=require('../system/dist/quick-start.js');
const catalog={id:'synthetic-a',years:[1985,2026],minimum_magnitude:3.5};
const valid={catalog:'synthetic-a',country:'MEX',admin1:'MEX-X',yearFrom:1985,yearTo:2026,magMin:3.5,magType:'__missing__',action:'statistics'};
assert.deepEqual(Q.validateSelection(valid,catalog),valid);
for(const patch of [{catalog:'other'},{country:'outside'},{country:'',admin1:'MEX-X'},{yearFrom:1984},{yearTo:2027},{yearFrom:2026,yearTo:1985},{magMin:NaN},{magMin:3.4},{magMin:11},{magType:null},{action:'prediction'}])assert.throws(()=>Q.validateSelection({...valid,...patch},catalog));
assert.equal(Q.validateSelection({...valid,country:'',admin1:'',action:'report'},catalog).country,'');
const data={events:[{country_id:'MEX',admin1_id:'MEX-A'},{country_id:'MEX',admin1_id:'MEX-A'},{country_id:'MEX',admin1_id:'admin1-outside'},{country_id:'USA',admin1_id:'USA-A'}],admin1:{regions:[{id:'MEX-A',country_id:'MEX'},{id:'MEX-Z',country_id:'MEX'},{id:'USA-A',country_id:'USA'}]}};
assert.deepEqual(Q.regionOptions(data,'MEX').map(v=>[v.id,v.record_count]),[['MEX-A',2]]);
assert.deepEqual(Q.regionOptions(data,'CAN'),[]);
assert.equal(data.events.length,4,'Subdivision menu must not change the source records');
assert.deepEqual(Object.keys(Q.words.en).sort(),Object.keys(Q.words.es).sort());
assert.equal(Q.faqs.en.length,Q.faqs.es.length);
assert.equal(Q.faqs.en.length,15);
const exactInclusive={coverage_period:{start_utc:'1900-01-20T06:33:30Z',end_inclusive_utc:'2026-11-06T20:31:07Z'}};
assert.equal(Q.coverageBoundaryText(exactInclusive,'en'),'Recorded origin times UTC: 1900-01-20T06:33:30Z (inclusive) → 2026-11-06T20:31:07Z (inclusive)');
const exactExclusive={coverage_period:{start_utc:'2020-01-01T00:00:00Z',end_exclusive_utc:'2026-01-01T00:00:00Z'}};
assert.equal(Q.coverageBoundaryText(exactExclusive,'es'),'Horas de origen registradas UTC: 2020-01-01T00:00:00Z (incluido) → 2026-01-01T00:00:00Z (excluido)');
assert.equal(Q.coverageBoundaryText({years:[1900,2026]},'en'),'','Do not invent exact source times when absent');
console.log('Quick view: valid source-bound criteria, rejection of invalid scopes/periods, nonempty subdivision menus and bilingual help pass.');

/* The countries are those that the catalogue has: the sea can be chosen, and a country without records cannot. */
const offered=['NZL','outside'];
for(const country of ['','NZL','outside'])assert.equal(Q.validateSelection({...valid,country,admin1:''},catalog,offered).country,country);
assert.throws(()=>Q.validateSelection({...valid,country:'MEX',admin1:''},catalog,offered),/QUICK_COUNTRY/);

/* The Help is true for the nine catalogues: their names and the limits of the page. */
const fs=require('node:fs'),app=fs.readFileSync('system/dist/app.js','utf8'),large='../system/dist/large-catalogues/',folder='system/dist/large-catalogues/data/',manifest=JSON.parse(fs.readFileSync(folder+'manifest.json','utf8'));
const older=JSON.parse(fs.readFileSync('system/dist/data/catalogs.json','utf8')).catalogs,megabytes=manifest.catalogues.reduce((sum,c)=>sum+Object.values(c.files).reduce((n,file)=>n+file.bytes,0),0)/1e6;
assert.equal(older.length+manifest.catalogues.length,9);
assert.equal(Q.faqs.es[2][1],'Nueve, y todos se eligen en los mismos menús: dos paquetes del USGS (Norteamérica y la región de México), el histórico canadiense de NRCan, el mexicano del SSN/UNAM, ComCat mundial (USGS), tres del sur de California (SCEDC) y Nueva Zelanda (GeoNet). También pueden verse varios juntos. Varios contienen los mismos sismos, así que no son validaciones independientes entre sí.');
for(const name of ['Nine','USGS','NRCan','SSN/UNAM','ComCat','SCEDC','GeoNet'])assert(Q.faqs.en[2][1].includes(name),name);
for(const [lang,zip,rows,phone] of [['en','500,000','2,000,000','500,000'],['es','500,000','2,000,000','500,000']]){
  const answers=Q.faqs[lang].map(([,answer])=>answer);
  assert(answers.some(a=>a.includes('ZIP')&&a.includes(zip))&&/PACKAGE_ROWS *= *500000\b/.test(app));assert(answers.some(a=>a.includes('SQL')&&a.includes(rows)&&a.includes(phone)));
  assert(answers.some(a=>a.includes(Math.round(megabytes)+' MB')));assert(answers.some(a=>a.includes('2020–2025')&&a.includes('ComCat')&&a.includes('1980–2025')));
  assert(!answers.some(a=>/\b(four|cuatro) (catalogues|catálogos)\b(?! of North America| de Norteamérica)/.test(a)),'Nothing speaks any more of only four catalogues');
}
console.log('Help: nine catalogues, and the sizes and limits of the page.');

/* The menus of a large catalogue, as the main program counts them, against a loop over its rows. New Zealand hides quarry blasts and has records without magnitude. */
const zlib=require('node:zlib'),store=require(large+'store.js'),R=require(large+'rows.js'),G=require(large+'selection.js'),V=require('../system/dist/view-state.js');
const unpack=file=>new Uint8Array(zlib.gunzipSync(fs.readFileSync(folder+file.path))),entry=manifest.catalogues.find(c=>c.key==='geonet-nz'),regions=JSON.parse(Buffer.from(unpack(manifest.regions)).toString());
const pack=R.open(entry,manifest,Object.fromEntries(Object.entries(entry.files).map(([name,file])=>[name,unpack(file)])),regions);
const quickTally=new Function('G','V','window',app.match(/function quickTally\([\s\S]*?\n}/)[0]+';return quickTally;')(G,V,{SeismicLargeRows:R,LargeCatalogueStore:store}),tally=filters=>quickTally({pack,catalog:pack.catalog},filters);
const plain={total:0,without:0,countries:new Map(),types:new Map(),states:new Map()},more=(counts,id)=>counts.set(id,(counts.get(id)||0)+1);
for(const row of pack.events)if(!row.event_type||row.event_type==='earthquake'){plain.total++;if(row.mag===null)plain.without++;more(plain.countries,row.country_id);more(plain.types,row.magType||'__missing__');if(row.country_id==='NZL')more(plain.states,row.admin1_id);}
const all=tally({}),sorted=counts=>[...counts].sort(([a],[b])=>a<b?-1:1);
assert.deepEqual([all.total,all.without],[plain.total,plain.without]);assert.equal(all.total,704930);assert.equal(all.countries.get('NZL'),464643);
assert.deepEqual(sorted(all.countries),sorted(plain.countries));assert.deepEqual(sorted(all.types),sorted(plain.types));assert.deepEqual(sorted(tally({country:'NZL'}).states),sorted(plain.states));
console.log('Menus of a large catalogue: '+all.countries.size+' countries, '+all.types.size+' types and '+plain.states.size+' states as counted row by row.');

/* The panel itself, in a small stand-in for the page: quick changes, cancelled and failed downloads. */
const {container,settle}=require('./small_page.cjs');
// `is` can be changed by a test: the language, the words of the main program for its selection, whether the small catalogue waits as the others do, and whether the program is deaf to a stop.
function open(){
  const page=container(),q=selector=>page.querySelector(selector),jobs=[],asked=[],is={language:'en',label:'Selection',held:false,deaf:false};
  const small={id:'small',years:[2000,2020],minimum_magnitude:3.5,label:{en:'Small',es:'Pequeño'}},wide={id:'wide',large:true,event_count:30,years:[1980,2025],minimum_magnitude:4,label:{en:'Wide',es:'Amplio'}},zealand={...pack.catalog,large:true};
  const data={small:{catalog:small,events:[{country_id:'MEX',admin1_id:'MEX-A',magType:'mw'},{country_id:'outside',admin1_id:'admin1-outside',magType:null}],admin1:{regions:[{id:'MEX-A',country_id:'MEX',label:{en:'A',es:'A'}}]}},
    wide:{large:true,catalog:wide,countries:[{id:'CHL',label:{en:'Chile',es:'Chile'}}],admin1:{regions:[]},tally:()=>({total:30,without:2,countries:new Map([['CHL',12],['outside',18]]),types:new Map([['mb',28],['__missing__',2]]),states:new Map()})},
    [zealand.id]:{large:true,catalog:zealand,countries:[{id:'NZL',label:{en:'New Zealand',es:'Nueva Zelanda'}}],admin1:{regions:regions.states.map(({id,country,en,es})=>({id,country_id:country,label:{en:en||id,es:es||id}}))},tally}};
  const view=Q.mount(page,{getLanguage:()=>is.language,getCatalogs:()=>[small,wide,zealand],sizeNote:c=>c.large?' · 9.9 MB':'',failureText:error=>error.message,magnitudes:()=>'M -0.9 to 7.8',
    loadData:(id,{signal,onProgress})=>id==='small'&&!is.held?Promise.resolve(data.small):new Promise((resolve,reject)=>{jobs.push({id,resolve:()=>resolve(data[id]),reject,onProgress});signal.addEventListener('abort',()=>is.deaf||reject(Object.assign(Error('stopped'),{name:'AbortError'})));}),
    onExport:()=>new Promise(resolve=>{is.saved=resolve;}),applySelection:async selection=>{asked.push(selection);return {count:7,selectionLabel:is.label,relabel:()=>is.label,distributions:[],summary:{groups:[],annual_counts:[]}};}});
  const status=()=>q('.quick-status').textContent,names=id=>q(id).options.map(option=>option.textContent),choose=async id=>{q('#quickCatalog').value=id;const answer=q('#quickCatalog').dispatch('change');await settle();return answer;},write=(id,value)=>{q(id).value=value;q(id).dispatch('change');},press=async selector=>{q(selector).dispatch('click');await settle();},submit=async()=>{q('.quick-form').dispatch('submit');await new Promise(resolve=>setTimeout(resolve,80));};
  return {page,q,jobs,asked,is,zealand,view,status,names,choose,write,press,submit};
}
async function panel(){
  const {page,q,jobs,asked,is,zealand,view,status,names,choose,write}=open();
  q('[data-quick-action="statistics"]').dispatch('click');await settle();
  assert.deepEqual(names('#quickCatalog'),['Small','Wide · 9.9 MB',pack.catalog.label.en+' · 9.9 MB']);assert.deepEqual(names('#quickRegion'),[Q.words.en.all,'Mexico · 1',Q.words.en.outside+' · 1']);
  write('#quickRegion','MEX');assert.deepEqual(names('#quickAdmin1'),[Q.words.en.allStates,'A · 1']);write('#quickFrom','2010');
  // On its way: the rest of the form waits, and Cancel gives back the catalogue with what was written.
  choose('wide');await settle();assert.equal(q('#quickRegion').disabled,true);assert.equal(q('.quick-form [type="submit"]').disabled,true);
  jobs[0].onProgress(4950000,9900000);assert(q('.quick-download').textContent.startsWith('5 of 9.9 MB'));
  q('[data-quick-cancel]').dispatch('click');await settle();assert.deepEqual([q('#quickCatalog').value,q('#quickRegion').value,q('#quickFrom').value],['small','MEX','2010']);assert.equal(status(),'Download cancelled. You are still with Small.');
  choose('wide');await settle();choose('small');await settle();assert.deepEqual([q('#quickCatalog').value,q('#quickFrom').value],['small','2010'],'Going back is the same as Cancel');
  // Quick changes: the last choice wins, and an answer that arrives late changes nothing.
  choose('wide');await settle();choose(zealand.id);await settle();jobs[2].resolve();await settle();assert.equal(q('#quickCatalog').value,zealand.id);assert.equal(q('.quick-form [type="submit"]').disabled,true);
  jobs[3].resolve();await settle();assert.equal(q('.quick-form [type="submit"]').disabled,false);
  assert.deepEqual(names('#quickRegion'),[Q.words.en.all,Q.words.en.outside+' · 240,287','New Zealand · 464,643']);
  assert(q('#quickNote').textContent.startsWith('9,148 records of other types, such as quarry blasts, are hidden and left out of these counts.'));
  write('#quickMagMin','4');assert(q('#quickNote').textContent.includes(plain.without.toLocaleString('en')+' records have no magnitude and stay out'));
  write('#quickRegion','NZL');assert.equal(q('#quickAdmin1').options.length,1+regions.states.filter(({id,country})=>country==='NZL'&&plain.states.has(id)).length);
  // Wrong years are said here, before anything is asked of the main program.
  write('#quickFrom','2020');write('#quickTo','2010');q('.quick-form').dispatch('submit');await settle();assert.equal(status(),`Write years between ${zealand.years[0]} and ${zealand.years[1]}, the first not after the last.`);assert.equal(asked.length,0);
  // A download that fails says so, leaves the form that there was, and can be repeated.
  write('#quickTo','2021');choose('wide');await settle();jobs[4].reject(Error('No connection.'));await settle();assert.equal(status(),'Wide could not be loaded: No connection.');assert.deepEqual([q('#quickCatalog').value,q('#quickFrom').value],[zealand.id,'2020']);
  q('[data-quick-retry]').dispatch('click');await settle();jobs[5].resolve();await settle();assert.equal(q('#quickCatalog').value,'wide');assert.equal(q('[data-quick-retry]').hidden,true);
  write('#quickRegion','CHL');q('.quick-form').dispatch('submit');await new Promise(resolve=>setTimeout(resolve,80));
  assert.deepEqual(asked,[{catalog:'wide',country:'CHL',admin1:'',yearFrom:1980,yearTo:2025,magMin:4,magType:'',action:'statistics'}]);assert.equal(status(),'Your selection is ready: 7 selected source records');assert.equal(q('.quick-answer').hidden,false);
  // In another language the answer stays. When the main program shows something else, it is applied again, at once or on coming back.
  is.language='es';view.refreshLanguage();await settle();assert.equal(status(),'Tu selección está lista: 7 registros de origen seleccionados');assert.equal(asked.length,1);
  is.label='';view.refreshLanguage();await new Promise(resolve=>setTimeout(resolve,80));assert.equal(asked.length,2);
  page.hidden=true;view.refreshLanguage();await new Promise(resolve=>setTimeout(resolve,80));assert.equal(asked.length,2);page.hidden=false;await view.activate();assert.equal(asked.length,3);
  view.dispose();assert.equal(page.textContent,'');
  console.log('Panel: the last choice wins, and a cancelled or failed download goes back to the previous catalogue.');
}
async function moments(){
  // Stopped before there was any view to go back to: the first catalogue opens, and the page can be used.
  const {page,q,jobs,asked,is,view,status,choose,write,press,submit}=open(),ready=()=>[q('#quickCatalog').value,!q('.quick-form [type="submit"]').disabled];
  is.held=true;await press('[data-quick-action="map"]');choose('wide');await settle();jobs[1].onProgress(1,2);await press('[data-quick-cancel]');
  assert.deepEqual([jobs.map(job=>job.id),ready()],[['small','wide','small'],['small',false]]);jobs[2].resolve();await settle();assert.deepEqual(ready(),['small',true]);is.held=false;
  // The file is here and the program prepares it, deaf to the stop: the stop counts all the same.
  is.deaf=true;choose('wide');await settle();jobs[3].onProgress(1,1);await press('[data-quick-cancel]');assert.deepEqual([...ready(),status()],['small',true,'Download cancelled. You are still with Small.']);
  jobs[3].resolve();await settle();assert.deepEqual(ready(),['small',true]);is.deaf=false;
  // What is told of a download is still there after going to the tasks and back, also when it fails meanwhile.
  choose('wide');await settle();jobs[4].onProgress(1,2);await press('[data-quick-back]');await press('[data-quick-action="map"]');assert.equal(status(),'Downloading Wide…');
  await press('[data-quick-back]');jobs[4].reject(Error('No connection.'));await settle();await press('[data-quick-action="map"]');assert.deepEqual([status(),q('[data-quick-retry]').hidden],['Wide could not be loaded: No connection.',false]);
  // After a stop the answer of the same task comes back, and is applied again if the main program has another selection. That of another task does not.
  await submit();choose('wide');await settle();jobs[5].onProgress(1,2);await press('[data-quick-cancel]');assert.deepEqual([asked.length,q('.quick-answer').hidden],[1,false]);
  is.label='';choose('wide');await settle();jobs[6].onProgress(1,2);await press('[data-quick-cancel]');await settle();assert.deepEqual([asked.length,q('.quick-answer').hidden],[2,false]);is.label='Selection';
  choose('wide');await settle();jobs[7].onProgress(1,2);await press('[data-quick-back]');await press('[data-quick-action="statistics"]');await press('[data-quick-cancel]');assert.equal(q('.quick-answer').hidden,true);
  // The browser takes the keyboard away from a button that is disabled while it works: it goes back to it.
  choose('wide');await settle();jobs[8].resolve();await settle();q('.quick-form [type="submit"]').focus();const answered=submit();page.ownerDocument.activeElement=null;await answered;
  assert.equal(page.ownerDocument.activeElement,q('.quick-form [type="submit"]'));
  // A form that changes while a file is written waits for it, and says why.
  await press('[data-quick-back]');await press('[data-quick-action="report"]');await submit();await press('[data-quick-export]');write('#quickRegion','CHL');
  assert.deepEqual([status(),ready()],['Preparing your file…',['wide',false]]);is.saved('Saved.');await settle();assert.deepEqual([status(),ready()],['',['wide',true]]);view.dispose();
  console.log('Panel: a stop, a failure or an answer at a bad moment leaves a view that is true and can be used.');
}
panel().then(moments).catch(error=>{console.error(error);process.exitCode=1;});
