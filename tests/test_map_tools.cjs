'use strict';
const assert=require('node:assert/strict'),M=require('../system/dist/map-tools.js');
const f={geometry:{type:'Polygon',coordinates:[[[-104,15],[-98,15],[-98,20],[-104,20],[-104,15]],[[-102,16],[-101,16],[-101,17],[-102,17],[-102,16]]]}};
assert(M.contains(f,-103,18));assert(!M.contains(f,-101.5,16.5));assert(!M.contains(f,-110,18));
const dateline={geometry:{type:'Polygon',coordinates:[[[170,50],[-170,50],[-170,60],[170,60],[170,50]]]}};
assert(M.contains(dateline,179,55));assert(M.contains(dateline,-179,55));assert(!M.contains(dateline,-150,55));
assert.equal(M.coordinateText(15.688,-99.212),'15.6880° N · 99.2120° W');assert.equal(M.coordinateText(-2,181),'2.0000° S · 179.0000° W');
const tones=[2.99,3,4.99,5,6.99,7].map(m=>M.magnitudeColor('#0d9471',m));assert(tones[0].endsWith('78%)'));assert.equal(tones[1],tones[2]);assert(tones[3].endsWith('42%)'));assert(tones[5].endsWith('27%)'));assert.notEqual(M.magnitudeColor('#2563eb',5),M.magnitudeColor('#0d9471',5));
// On a dark page the strongest records are the lightest, and the order of the four tones is kept.
{const dark=M.magnitudeTones(true),light=M.magnitudeTones(false);assert(dark.every((v,i)=>!i||v>dark[i-1]));assert(light.every((v,i)=>!i||v<light[i-1]));assert(M.magnitudeColor('#0d9471',7,true).endsWith(dark[3]+'%)'));assert.equal(M.magnitudeColor('#0d9471',7),M.magnitudeColor('#0d9471',7,false));}
assert.equal(M.shakingLinks({id:'us2000ahv0',mag:5.9}), '');assert(M.shakingLinks({id:'us2000ahv0',mag:8.2}).includes('/us2000ahv0/shakemap/intensity'));
assert(M.shakingLinks({id:'usgs-na~us2000ahv0',source_event_id:'us2000ahv0',mag:8.2}).includes('/us2000ahv0/dyfi/intensity'));
assert(M.shakingLinks({id:'comcat-global~official20110311054624120_30',source_event_id:'official20110311054624120_30',mag:9.1}).includes('/official20110311054624120_30/dyfi/intensity'));for(const id of ['2016p858000','3031111'])assert(!M.shakingLinks({id,mag:7.8}).includes('href='));
assert(!M.shakingLinks({id:'ssn-key',mag:7.8,_catalog_id:'ssn-mx-historical'}).includes('href='));assert(!M.shakingLinks({id:'<script>',mag:8}).includes('<script>'));
/* The plates of PB2002 cover the globe once, as they are and as the maps draw them, with rings made continuous around a pole. */
{
  const fs=require('node:fs'),path=require('node:path'),dist=path.join(__dirname,'../system/dist'),code=fs.readFileSync(path.join(dist,'map.js'),'utf8'),from=code.indexOf('window.SeismicMapGeometry'),shift={};
  new Function('window',code.slice(from,code.indexOf('})();',from)+5))(shift);const draw=shift.SeismicMapGeometry.displayPolygon;
  const plates=JSON.parse(fs.readFileSync(path.join(dist,'data/tectonic-plates.geojson'),'utf8')).features.filter(p=>p.properties.kind==='plate');let covered=0,all=0;
  const parts=plates.map(p=>p.geometry.type==='Polygon'?[p.geometry.coordinates]:p.geometry.coordinates),drawn=parts.map(polygons=>({geometry:{type:'MultiPolygon',coordinates:polygons.map(draw)}}));
  for(let lon=-177;lon<180;lon+=6)for(let lat=-87;lat<90;lat+=6){
    const weight=Math.cos(lat*Math.PI/180),own=plates.filter(p=>M.contains(p,lon,lat)).length;assert.equal(drawn.filter(p=>M.contains(p,lon,lat)).length,own);covered+=own*weight;all+=weight;
  }
  assert(Math.abs(covered/all-1)<.005,'the plates cover the globe '+covered/all+' times');
  const plateOf=(lon,lat)=>plates.filter(p=>M.contains(p,lon,lat)).map(p=>p.properties.plate_code).join();
  // As a flat map fills them: the plate of North America colours the continent and not the Pacific.
  const filled=(code,x,y)=>drawn[plates.findIndex(p=>p.properties.plate_code===code)].geometry.coordinates.some(([ring])=>ring.slice(1).filter((q,i)=>{const p=ring[i];return (p[1]>y)!==(q[1]>y)&&x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0];}).length%2===1);
  assert(filled('NA',-99,18));assert(filled('NA',-150,65));assert(filled('NA',-60,80));assert(!filled('NA',-156,20));assert(!filled('NA',-95,12));assert(filled('PA',-156,20));assert(filled('AN',0,-80)||filled('AN',-360,-80));
  assert.equal(plateOf(-99,18),'NA');assert.equal(plateOf(-156,20),'PA');assert.equal(plateOf(-95,12),'CO');assert.equal(plateOf(172,-40),'AU');assert.equal(plateOf(0,-89),'AN');
}
console.log('PASS coordinate wrap, polygon holes/dateline, plates that cover the globe once, magnitude boundaries and source-safe official intensity links');

// Pan outside and back: a displaced rank badge must travel with its epicentre.
const rankLayers=new Set(),rankHandlers={},rankLeaders={layers:[],addTo(){rankLayers.add(this);return this;},clearLayers(){this.layers=[];}};
let rankPan=0;
const rankMap={
  getSize:()=>({x:400,y:300}),getContainer:()=>({getBoundingClientRect:()=>({left:0,top:0}),querySelectorAll:()=>[]}),
  latLngToLayerPoint:p=>({x:p[1]+rankPan,y:p[0]}),latLngToContainerPoint:p=>({x:p[1]+rankPan,y:p[0]}),
  layerPointToLatLng:p=>[p[1],p[0]-rankPan],hasLayer:layer=>rankLayers.has(layer),removeLayer:layer=>rankLayers.delete(layer),
  on(events,fn){for(const event of events.split(' '))rankHandlers[event]=fn;},off(events,fn){for(const event of events.split(' '))if(rankHandlers[event]===fn)delete rankHandlers[event];}
};
const originalWindow=global.window;
global.window={L:{layerGroup:()=>rankLeaders,divIcon:options=>options,
  polyline:points=>({addTo(group){group.layers.push({kind:'leader',points});return this;}}),
  circleMarker:point=>({addTo(group){group.layers.push({kind:'epicentre',point});return this;}})}};
try{
  const point=[100,100],marker={addTo(){rankLayers.add(this);return this;},setIcon(icon){this.icon=icon;return this;}}.addTo(rankMap);
  const ranks=M.declutterRanks(rankMap,[{marker,point,html:'<b>1</b>'}]);
  assert(rankLayers.has(marker));assert.equal(rankLeaders.layers.length,2);assert.notDeepEqual(marker.icon.iconAnchor,[17,17]);
  rankPan=-110;rankHandlers.moveend();
  assert(!rankLayers.has(marker),'an off-screen epicentre must not leave its displaced badge visible');assert.equal(rankLeaders.layers.length,0);
  rankPan=0;rankHandlers.moveend();
  assert(rankLayers.has(marker),'panning back must restore the same rank marker');assert.equal(rankLeaders.layers.length,2);
  rankPan=350;rankHandlers.zoomend();assert(!rankLayers.has(marker));assert.equal(rankLeaders.layers.length,0);
  rankPan=0;rankHandlers.resize();assert(rankLayers.has(marker));assert.equal(rankLeaders.layers.length,2);assert.deepEqual(point,[100,100]);
  ranks.dispose();assert(!rankLayers.has(rankLeaders));assert.equal(Object.keys(rankHandlers).length,0);
}finally{if(originalWindow===undefined)delete global.window;else global.window=originalWindow;}
console.log('PASS rank badges leave and re-enter with their epicentres after pan, zoom and resize');

// The box of coordinates speaks the language of the page: before the pointer enters the map, with a point in it and when the language changes.
const originalDocument=global.document,node=()=>({style:{},children:[],listeners:{},classes:new Set(),classList:{toggle(name,on){this.of.classes[on?'add':'delete'](name);}},append(...nodes){this.children.push(...nodes);},addEventListener(name,work){this.listeners[name]=work;}});
const made=()=>{const own=node();own.classList.of=own;return own;};let small=false;global.document={createElement:made};
global.window={matchMedia:()=>({matches:small}),L:{control:()=>({addTo(){this.box=this.onAdd();return this;}}),DomUtil:{create:made},DomEvent:{disableClickPropagation(){},disableScrollPropagation(){}}}};
try{
  const handlers={},map={on(names,work){for(const name of names.split(' '))handlers[name]=work;return map;}};let language='en';
  const land={features:[{properties:{ADMIN:'Mexico',ISO_A3:'MEX',NAME_EN:'Mexico'},geometry:f.geometry}]},box=M.install(map,{picker:false,getLanguage:()=>language,geometry:land});
  const says=()=>box.control.box.children.map(child=>child.textContent),change=to=>{language=to;box.languageChanged();};
  assert.deepEqual(says(),['Move over the map','Coordinates · approximate land context','Find locality at this point','Local polygons · locality on request (OSM)']);assert.equal(box.control.box.children[2].disabled,true);
  const waits=()=>box.control.box.classes.has('is-waiting');assert(waits(),'nothing to say yet: small screens leave the box out');
  change('es');assert.deepEqual(says(),['Mueve el puntero por el mapa','Coordenadas · contexto terrestre aproximado','Consultar localidad en este punto','Polígonos locales · localidad bajo consulta (OSM)']);
  handlers.mousemove({latlng:{lat:18,lng:-103}});assert.deepEqual(says(),['18.0000° N · 103.0000° W','Mexico','Consultar localidad en este punto','Contexto Natural Earth aproximado · localidad bajo consulta']);assert.equal(box.control.box.children[2].disabled,false);assert(!waits());handlers.movestart();assert(!waits(),'on a computer the last point stays when the map moves');
  handlers.mousemove({latlng:{lat:18,lng:-120}});assert.equal(says()[1],'Mar / sin correspondencia terrestre local');
  change('en');assert.deepEqual(says(),['18.0000° N · 120.0000° W','Offshore / no local land match','Find locality at this point','Approximate Natural Earth context · locality on request']);
  small=true;handlers.movestart();assert(waits());assert.equal(says()[0],'Move over the map');assert.equal(box.control.box.children[2].disabled,true);handlers.click({latlng:{lat:18,lng:-103}});assert(!waits());assert.equal(says()[1],'Mexico');
}finally{for(const [name,value] of [['window',originalWindow],['document',originalDocument]])if(value===undefined)delete global[name];else global[name]=value;}
console.log('PASS the box of coordinates follows the language of the page');
