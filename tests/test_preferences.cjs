'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const code=fs.readFileSync('system/dist/preferences.js','utf8'), css=fs.readFileSync('system/dist/style.css','utf8');
let checks=0;
function test(name,run){run();checks++;console.log('PASS '+name);}
function browser({dark=false,stored=null,blocked=false,href}={}) {
  const attributes={},events={},mediaEvents={},storage=new Map();
  if(stored!==null)storage.set('seismic-observatory:appearance:v1',stored);
  const media={matches:dark,addEventListener:(type,fn)=>{mediaEvents[type]=fn;}};
  const window={location:{href},document:{documentElement:{setAttribute:(key,value)=>{attributes[key]=value;}}},
    matchMedia:()=>media,addEventListener:(type,fn)=>{events[type]=fn;}};
  Object.defineProperty(window,'localStorage',{get(){if(blocked)throw Error('Storage blocked');return {getItem:key=>storage.get(key)||null,setItem:(key,value)=>storage.set(key,value)};}});
  vm.runInNewContext(code,{window,URL});
  return {P:window.SeismicPreferences,attributes,storage,events,changeSystem(dark){media.matches=dark;mediaEvents.change?.();}};
}
test('initial blue light appearance is independent of the OS and precedes the first paint',()=>{
  for(const dark of [false,true]) {
    const b=browser({dark});assert.equal(b.attributes['data-theme'],'blue');assert.equal(b.attributes['data-mode'],'light');assert.equal(b.P.get().mode,'light');
  }
  const html=fs.readFileSync('system/dist/index.html','utf8');
  const preferencesBeforeStyles = document => {
    const base='https://example.org/';
    const scripts=[...document.matchAll(/<script\b[^>]*>/g)].filter(match=>{
      const src=match[0].match(/\bsrc="([^"]+)"/);
      if(!src)return false;
      const url=new URL(src[1],base);
      return url.origin===new URL(base).origin && url.pathname==='/preferences.js';
    });
    const stylesheet=[...document.matchAll(/<link\b[^>]*>/g)].find(match=>{
      const href=match[0].match(/\bhref="([^"]+)"/);
      return href && new URL(href[1],'https://example.org/').pathname==='/style.css';
    });
    // Appearance must be applied by one blocking local script before CSS.
    // A version query does not alter execution order or permit duplicate loads.
    const script=scripts[0],attributes=script?.[0].replace(/\bsrc="[^"]*"/,'');
    return scripts.length===1 && !/\b(?:async|defer|type)\b/.test(attributes) &&
      !!stylesheet && script.index<stylesheet.index;
  };
  assert(preferencesBeforeStyles(html));
  for(const href of ['style.css','style.css?v=map-20261107'])for(const src of ['preferences.js','preferences.js?v=c82b36aca310']) {
    const script=`<script src="${src}"></script>`,link=`<link rel="stylesheet" href="${href}">`;
    assert(preferencesBeforeStyles(script+link));
    assert(!preferencesBeforeStyles(link+script));
    assert(!preferencesBeforeStyles(link));
    assert(!preferencesBeforeStyles(script+script+link));
    assert(!preferencesBeforeStyles(`<script src="${src}" defer></script>`+link));
    assert(!preferencesBeforeStyles(`<script src="${src}" async></script>`+link));
    assert(!preferencesBeforeStyles(`<script src="${src}" type="module"></script>`+link));
    assert(!preferencesBeforeStyles('<script src="https://unrelated.example/preferences.js"></script>'+link));
  }
});
test('all theme and mode choices persist under a project-specific key',()=>{
  const b=browser();
  for(const theme of ['green','blue','maroon'])for(const mode of ['system','light','dark']) {
    b.P.set({theme,mode});const saved=b.storage.get(b.P.key), reloaded=browser({stored:saved});
    assert.equal(reloaded.P.get().theme,theme);assert.equal(reloaded.P.get().mode,mode);
  }
  assert.equal(b.storage.size,1);assert(b.P.key.startsWith('seismic-observatory:'));
  b.P.set({theme:'unknown',mode:'unknown'});assert.equal(b.P.get().theme,'maroon');assert.equal(b.P.get().mode,'dark');
});
test('blocked or malformed browser storage cannot prevent changing appearance',()=>{
  const b=browser({blocked:true});let notified;
  b.P.subscribe(value=>{notified=value;});b.P.set({theme:'blue',mode:'dark'});
  assert.equal(b.attributes['data-theme'],'blue');assert.equal(b.attributes['data-mode'],'dark');assert.equal(notified.effectiveMode,'dark');
  const malformed=browser({stored:'{broken'});assert.equal(malformed.P.get().theme,'blue');assert.equal(malformed.P.get().mode,'light');
});
test('system changes affect automatic mode; explicit modes and unrelated projects are independent',()=>{
  const b=browser();b.P.set({mode:'system'});b.changeSystem(true);assert.equal(b.P.get().effectiveMode,'dark');
  b.P.set({mode:'light'});b.changeSystem(false);b.changeSystem(true);assert.equal(b.P.get().effectiveMode,'light');
  b.events.storage({key:'obraslago-tema',newValue:'azul'});assert.equal(b.P.get().theme,'blue');
  b.events.storage({key:b.P.key,newValue:JSON.stringify({theme:'maroon',mode:'system'})});assert.equal(b.P.get().theme,'maroon');assert.equal(b.P.get().effectiveMode,'dark');
});
test('the paper maps show their appearance even with a saved choice, without overwriting it',()=>{
  const stored=JSON.stringify({theme:'maroon',mode:'dark'});
  const site='https://example.org/project/index.html?', world='workspace=large&lang=en';
  const ridge='catalogue=scsn-gc2025&from=2019-07-04&to=2019-12-31&mmin=1.5&unknown=0&area=35.3,-118.1,36.3,-117.1';
  for (const addr of [world,world+'&'+ridge,'lang=en&'+ridge.replaceAll(',','%2C')+'&workspace=large',
    world+'&theme=blue&mode=light',world+'&'+ridge+'&mode=light&theme=blue']) {
    const b=browser({stored,href:site+addr,dark:true});
    assert.deepEqual(b.attributes,{'data-mode':'light','data-theme':'blue'});
    assert.equal(b.storage.get(b.P.key),stored);
    b.P.set({theme:'green'});assert.equal(b.P.get().theme,'green');
    assert.deepEqual(JSON.parse(b.storage.get(b.P.key)),{theme:'green',mode:'dark'});
  }
  for (const addr of [world+'&mmin=6',world+'&'+ridge.replace('1.5','1.6'),world+'&mode=bogus&theme=x',
    'workspace=sequences&mode=light&theme=blue','workspace=large&lang=es']) {
    const b=browser({stored,href:site+addr});
    assert.deepEqual(b.attributes,{'data-mode':'dark','data-theme':'maroon'});
  }
  const other=browser({href:site+world+'&theme=green&mode=system',dark:true,blocked:true});
  assert.equal(other.P.get().theme,'green');assert.equal(other.P.get().effectiveMode,'dark');
});
function palette(theme,mode) {
  const vars={};
  for(const match of css.matchAll(/([^{}]+)\{([^{}]+)\}/g)) {
    const selector=match[1].trim();if(!selector.startsWith(':root'))continue;
    const t=selector.match(/\[data-theme="([^"]+)"\]/),m=selector.match(/\[data-mode="([^"]+)"\]/);
    if(t&&t[1]!==theme || m&&m[1]!==mode)continue;
    for(const declaration of match[2].matchAll(/(--[\w-]+):([^;{}]+)/g))vars[declaration[1]]=declaration[2].trim();
  }
  const resolve=name=>vars[name]?.startsWith('var(') ? resolve(vars[name].slice(4,-1)) : vars[name];
  return resolve;
}
function luminance(hex) {
  assert(/^#[0-9a-f]{3}(?:[0-9a-f]{3})?$/i.test(hex),'Expected opaque hex, got '+hex);
  let h=hex.slice(1);if(h.length===3)h=[...h].map(c=>c+c).join('');
  const rgb=[0,2,4].map(i=>parseInt(h.slice(i,i+2),16)/255).map(v=>v<=.04045 ? v/12.92 : ((v+.055)/1.055)**2.4);
  return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
}
function ratio(a,b) {const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
test('six theme/mode combinations meet text and focus contrast thresholds',()=>{
  for(const theme of ['green','blue','maroon'])for(const mode of ['light','dark']) {
    const c=palette(theme,mode),context=theme+'/'+mode;
    for(const [fg,bg] of [['--ink','--paper'],['--muted','--paper'],['--green','--paper'],['--on-accent','--green'],['--on-accent','--accent-hover'],['--ink','--soft']])assert(ratio(c(fg),c(bg))>=4.5,context+' text '+fg+' '+bg);
    for(const [fg,bg] of [['--focus','--paper'],['--point-selected','--map-ocean'],['--point-shallow','--map-land'],['--point-deep','--map-land'],['--point-unknown','--map-land']])assert(ratio(c(fg),c(bg))>=3,context+' UI '+fg+' '+bg);
  }
});
test('numbers in Spanish are written as in Mexico, and the others stay as they were',()=>{
  const page=vm.createContext({window:{document:{documentElement:{setAttribute(){}}}}});vm.runInContext(code,page);
  const written=vm.runInContext("[(4613668.25).toLocaleString('es'),(7.25).toLocaleString('es',{maximumFractionDigits:1}),new Intl.NumberFormat('es').format(1234.5),Intl.NumberFormat('es',{minimumFractionDigits:2}).format(9),(1234.5).toLocaleString('en'),new Intl.NumberFormat('de').format(1234.5),new Intl.NumberFormat('es') instanceof Intl.NumberFormat].join(' ')",page);
  assert.equal(written,'4,613,668.25 7.3 1,234.5 9.00 1,234.5 1.234,5 true');
});
test('numbers in French have a thin space between thousands and the decimal point of the source data',()=>{
  const page=vm.createContext({window:{document:{documentElement:{setAttribute(){}}}}});vm.runInContext(code,page);
  const written=vm.runInContext("[(4613668.25).toLocaleString('fr'),(7.25).toLocaleString('fr',{maximumFractionDigits:1}),new Intl.NumberFormat('fr').format(1234.5)].join('|')",page);
  assert.equal(written,'4\u202f613\u202f668.25|7.3|1\u202f234.5');
});
console.log(JSON.stringify({passed:checks,appearance_combinations:6},null,2));
