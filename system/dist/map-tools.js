/* Shared map affordances. Coordinates and generalized containment are local.
 * Reverse lookup is an explicit, cached user action, never a mousemove request.
 * No wave propagation or felt radius is inferred from an epicentre/magnitude. */
(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicMapTools=api;})(typeof globalThis==='object'?globalThis:this,function(){
  'use strict';
  // A text in the language of the page. Languages other than Spanish show the English one when they do not have it.
  const page=()=>globalThis.SeismicI18n,saying=language=>(en,es)=>page()?.words?.({en,es},language)??(language==='es'?es:en);
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function pointIdentity(identity,mode){if(mode!=='warm'||!identity)return identity;const palette={'usgs-na-2020-2025':'#c04b12','usgs-mx-historical':'#8c244d','nrcan-ca-historical':'#a72885','ssn-mx-historical':'#08775b','comcat-global':'#a87c0a','scsn-hs2011':'#c22a2a','scsn-gc2025':'#7a2fa3','scedc-qtm':'#7a7d0c','geonet-nz':'#cf3f7c'};return {...identity,color:palette[identity.catalogue_id]||identity.color};}
  function heatSourceColor(identity){return identity?.catalogue_id==='usgs-mx-historical'?'#d45c16':identity?.color||'#334155';}
  // The strongest records stand out from the ground: the darkest tone on a light page, the lightest one on a dark page.
  const TONES={light:[78,59,42,27],dark:[40,55,70,86]},darkPage=()=>globalThis.document?.documentElement?.getAttribute?.('data-mode')==='dark';
  const magnitudeTones=(dark=darkPage())=>TONES[dark?'dark':'light'];
  function magnitudeColor(hex,magnitude,dark=darkPage()){
    const rgb=[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255),hi=Math.max(...rgb),lo=Math.min(...rgb),d=hi-lo;
    let hue=0;if(d)hue=hi===rgb[0]?((rgb[1]-rgb[2])/d)%6:hi===rgb[1]?(rgb[2]-rgb[0])/d+2:(rgb[0]-rgb[1])/d+4;
    const light=magnitudeTones(dark)[magnitude<3?0:magnitude<5?1:magnitude<7?2:3];
    return `hsl(${Math.round((hue*60+360)%360)} 58% ${light}%)`;
  }
  // The ring is followed vertex by vertex. An edge that jumps the antimeridian takes the short way, except along a pole,
  // and the point is tried in the three turns that the ring can reach. A ring that goes around a pole, once its copy for the map
  // has been made continuous, ends a whole turn away from its start: both ends are joined through that pole.
  function ringContains(ring,lon,lat){
    const own=((lon+180)%360+360)%360-180;let first=false,second=false,third=false,x=ring[0][0];
    const cross=(from,ay,to,by)=>{if((ay>lat)!==(by>lat)){const cut=(to-from)*(lat-ay)/(by-ay)+from;if(own-360<cut)first=!first;if(own<cut)second=!second;if(own+360<cut)third=!third;}};
    for(let i=1;i<=ring.length;i++){
      const p=ring[i-1][0],ay=ring[i-1][1],q=ring[i%ring.length][0],by=ring[i%ring.length][1],to=x+q-p-(Math.abs(ay)<90?360*Math.round((q-p)/360):0);
      cross(x,ay,to,by);x=to;
    }
    const [start,edge]=ring[0];
    if(Math.abs(x-start)>180){const pole=ring.reduce((top,p)=>Math.abs(p[1])>Math.abs(top)?p[1]:top,0)>0?90:-90;cross(x,edge,x,pole);cross(start,pole,start,edge);}
    return first||second||third;
  }
  function contains(feature,lon,lat){const g=feature?.geometry;if(!g)return false;const polygons=g.type==='Polygon'?[g.coordinates]:g.type==='MultiPolygon'?g.coordinates:[];return polygons.some(p=>ringContains(p[0],lon,lat)&&!p.slice(1).some(r=>ringContains(r,lon,lat)));}
  function coordinateText(lat,lon){lon=((lon+180)%360+360)%360-180;return Math.abs(lat).toFixed(4)+'° '+(lat<0?'S':'N')+' · '+Math.abs(lon).toFixed(4)+'° '+(lon<0?'W':'E');}
  function shakingLinks(e,language='en'){
    if(!(Number(e.mag??e.reported_magnitude)>=6))return '';
    const say=saying(language),id=String(e.source_event_id||e.source_id||e.id||'');
    if(!/^((us|ci|nc|nn|ak|uw|uu|pr|at|nm|hv|iscgem)[a-z0-9]+|official\d+_\d+)$/i.test(id)||String(e._catalog_id||'').startsWith('ssn')||String(e._catalog_id||'').startsWith('nrcan'))return '<p class="shaking-note">'+say('Felt extent is not supplied by this record. Magnitude alone cannot locate where shaking was felt.','Este registro no incluye extensión sentida. La magnitud no determina dónde se sintió.')+'</p>';
    return '<div class="shaking-links"><b>'+say('Official shaking information','Información oficial de sacudida')+'</b><a target="_blank" rel="noopener noreferrer" href="https://earthquake.usgs.gov/earthquakes/eventpage/'+encodeURIComponent(id)+'/shakemap/intensity">USGS ShakeMap ↗</a><a target="_blank" rel="noopener noreferrer" href="https://earthquake.usgs.gov/earthquakes/eventpage/'+encodeURIComponent(id)+'/dyfi/intensity">Did You Feel It? ↗</a><small>'+say('Available products only. ShakeMap estimates intensity; DYFI summarizes felt reports. Neither is an animation of measured wave travel.','Sólo productos disponibles. ShakeMap estima intensidad; DYFI resume reportes sentidos. No son animaciones de propagación medida.')+'</small></div>';
  }
  // `placeAt` gives the country and the state of a point when the map has its own outlines, and null when these have to be used.
  function install(map,{picker=true,getLanguage=()=>page()?.language||document.documentElement.lang,geometry,getAdmin1=()=>null,placeAt=()=>null}={}){
    const L=window.L,say=(en,es)=>saying(getLanguage())(en,es),nameOf=(id,en,es)=>page()?.nameOf?.(id,en,es,getLanguage())??(getLanguage()==='es'?es:en);let point=null,locked=false,busy=false,lastRequest=0,lookup=0;const cache=new Map();
    const control=L.control({position:'topleft'});let box,coords,place,button,source;
    control.onAdd=()=>{box=L.DomUtil.create('div','map-coordinate-control');coords=document.createElement('strong');place=document.createElement('span');button=document.createElement('button');source=document.createElement('small');
      button.type='button';button.disabled=true;write();box.append(coords,place,button,source);L.DomEvent.disableClickPropagation(box);L.DomEvent.disableScrollPropagation(box);
      box.addEventListener('mouseenter',()=>locked=true);box.addEventListener('mouseleave',()=>locked=false);
      button.addEventListener('click',async()=>{if(!point||busy)return;const contextText=place.textContent,p={...point},key=p.lat.toFixed(5)+','+p.lng.toFixed(5),own=++lookup;let value=cache.get(key);busy=true;button.disabled=true;
        try{if(!value){if(Date.now()-lastRequest<1100)throw Error('RATE');lastRequest=Date.now();const url=new URL('https://nominatim.openstreetmap.org/reverse');url.search=new URLSearchParams({format:'jsonv2',lat:String(p.lat),lon:String(((p.lng+180)%360+360)%360-180),zoom:'10','accept-language':page()?.packs?.[getLanguage()]?.tag||(getLanguage()==='es'?'es':'en')});const response=await fetch(url,{signal:AbortSignal.timeout(10000),referrerPolicy:'strict-origin-when-cross-origin'});if(!response.ok)throw Error('LOOKUP');value=await response.json();if(!value.address)throw Error('EMPTY');cache.set(key,value);}
          if(own===lookup){const a=value.address;place.textContent=[a.city||a.town||a.village||a.hamlet||a.municipality,a.state||a.region,a.country].filter(Boolean).join(' · ');source.textContent=say('Approximate OSM locality for {place}','Localidad OSM aproximada de {place}').replace('{place}',coordinateText(p.lat,p.lng))+' · © OpenStreetMap contributors';}
        }catch(_){if(own===lookup)place.textContent=contextText+' · '+say('Locality service unavailable.','Servicio de localidad no disponible.');}finally{busy=false;button.disabled=false;}
      });return box;};control.addTo(map);
    function update(event){if(locked||!event.latlng||event.originalEvent?.target?.closest('.leaflet-control'))return;point={lat:event.latlng.lat,lng:event.latlng.lng};button.disabled=busy;describe();}
    // What the box says, also when the language of the page changes. A locality that was on its way belongs to what it said before.
    // On small screens the box would hide a good part of the map: the style leaves it out until a point is touched, and it goes when the map moves.
    function waits(on){box.classList?.toggle('is-waiting',on);}
    function write(){
      button.textContent=say('Find locality at this point','Consultar localidad en este punto');if(point)return describe();lookup++;waits(true);
      coords.textContent=say('Move over the map','Mueve el puntero por el mapa');place.textContent=say('Coordinates · approximate land context','Coordenadas · contexto terrestre aproximado');source.textContent=say('Local polygons · locality on request (OSM)','Polígonos locales · localidad bajo consulta (OSM)');
    }
    function describe(){lookup++;waits(false);coords.textContent=coordinateText(point.lat,point.lng);
      const own=placeAt(point),admin=own?{properties:own.state}:getAdmin1()?.features?.find(f=>contains(f,point.lng,point.lat));
      const country=own?own.country&&nameOf(own.country.id,own.country.en,own.country.es):(({properties:p}={})=>p&&(nameOf(p.ISO_A3,p.NAME_EN,p.NAME_EN)||p.ADMIN))(geometry?.features?.find(f=>contains(f,point.lng,point.lat)));
      const area=admin?.properties;place.textContent=[area&&(nameOf(area.admin1_id,area.label_en,area.label_es)||area.source_name),country].filter(Boolean).join(' · ')||say('Offshore / no local land match','Mar / sin correspondencia terrestre local');source.textContent=say('Approximate Natural Earth context · locality on request','Contexto Natural Earth aproximado · localidad bajo consulta');
    }
    map.on('mousemove click',update);map.on('unload',()=>lookup++);
    const small=()=>{const size=map.getSize?.();return size?.x?size.x<=520:Boolean(window.matchMedia?.('(max-width:700px)').matches);},fit=()=>map.getContainer?.()?.classList?.toggle('map-is-small',small());map.on('resize',fit);fit();
    map.on('movestart',()=>{if(point&&small()){point=null;button.disabled=true;write();}});
    if(picker){let tile=null,active='local';const originals=new WeakMap(),base=L.control({position:'topright'});base.onAdd=()=>{const box=L.DomUtil.create('div','map-base-control'),label=document.createElement('label'),span=document.createElement('span'),select=document.createElement('select');span.textContent=say('Map background','Fondo del mapa');select.setAttribute('aria-label',span.textContent);
      const labels={local:say('Natural Earth · local','Natural Earth · local'),osm:'OpenStreetMap','osm-hot':say('OpenStreetMap · Humanitarian','OpenStreetMap · Humanitario'),'usgs-topo':'USGS Topo','nasa-blue-marble':'NASA Blue Marble'};
      for(const id of Object.keys(window.SeismicBasemaps)){const o=document.createElement('option');o.value=id;o.textContent=labels[id];select.append(o);}
      function choose(id){if(tile){map.removeLayer(tile);tile=null;}active=id;select.value=id;map.eachLayer(layer=>{if(layer.feature?.geometry&&['Polygon','MultiPolygon'].includes(layer.feature.geometry.type)&&layer.setStyle){if(!originals.has(layer))originals.set(layer,layer.options.fillOpacity??.9);layer.setStyle({fillOpacity:id==='local'?originals.get(layer):.015});}});
        if(id!=='local'){const s=window.SeismicBasemaps[id];let errors=0;tile=L.tileLayer(s.url,{attribution:s.attribution,maxZoom:12,maxNativeZoom:s.maxNativeZoom??12,...(s.subdomains?{subdomains:s.subdomains}:{}),updateWhenIdle:true,keepBuffer:0}).addTo(map);tile.on('tileerror',()=>{if(++errors>=3&&active===id)choose('local');});}}
      select.addEventListener('change',()=>choose(select.value));label.append(span,select);box.append(label);L.DomEvent.disableClickPropagation(box);L.DomEvent.disableScrollPropagation(box);return box;};base.addTo(map);
    }
    return {control,languageChanged:write};
  }
  // Displace only rank labels in screen pixels. Leader lines terminate at the
  // original epicentres; observations, filters and exported coordinates stay intact.
  function declutterRanks(map,entries){
    const L=window.L,leaders=L.layerGroup().addTo(map);
    function draw(){leaders.clearLayers();const placed=[],segments=[],size=map.getSize();
      const origin=map.getContainer().getBoundingClientRect(),blocked=[...map.getContainer().querySelectorAll('.leaflet-control,.history-country-label span')].map(el=>{const b=el.getBoundingClientRect();return {x:b.left-origin.left,y:b.top-origin.top,w:b.width,h:b.height};});
      const cross=(a,b,c,d)=>{const turn=(p,q,r)=>(q.x-p.x)*(r.y-p.y)-(q.y-p.y)*(r.x-p.x);return turn(a,b,c)*turn(a,b,d)<-1e-6&&turn(c,d,a)*turn(c,d,b)<-1e-6;};
      for(const {marker,point,html} of entries){const p=map.latLngToLayerPoint(point);let offset=[0,0];
        const screen=map.latLngToContainerPoint(point);if(screen.x<0||screen.y<0||screen.x>size.x||screen.y>size.y){if(map.hasLayer(marker))map.removeLayer(marker);continue;}
        if(!map.hasLayer(marker))marker.addTo(map);
        const free=(dx,dy)=>screen.x+dx>=26&&screen.x+dx<=size.x-26&&screen.y+dy>=26&&screen.y+dy<=size.y-26&&placed.every(q=>Math.hypot(q[0]-p.x-dx,q[1]-p.y-dy)>=46)&&blocked.every(b=>screen.x+dx+22<b.x||screen.x+dx-22>b.x+b.w||screen.y+dy+22<b.y||screen.y+dy-22>b.y+b.h);
        let best=null;
        for(let r=34;r<=178;r+=12)for(let i=0;i<32;i++){const angle=i*Math.PI/16,dx=Math.cos(angle)*r,dy=Math.sin(angle)*r;if(!free(dx,dy))continue;const end={x:p.x+dx,y:p.y+dy};const crossings=segments.filter(s=>cross(p,end,s.a,s.b)).length;const hits=entries.filter(e=>{const v=map.latLngToLayerPoint(e.point);return Math.hypot(v.x-end.x,v.y-end.y)<24;}).length;const score=r+crossings*10000+hits*500;if(!best||score<best.score)best={dx,dy,score};}
        if(best)offset=[best.dx,best.dy];
        const [dx,dy]=offset;placed.push([p.x+dx,p.y+dy]);marker.setIcon(L.divIcon({className:'history-top-rank-marker',html,iconSize:[34,34],iconAnchor:[17-dx,17-dy]}));
        segments.push({a:p,b:{x:p.x+dx,y:p.y+dy}});
        if(dx||dy){L.polyline([point,map.layerPointToLatLng([p.x+dx,p.y+dy])],{color:'#486675',weight:1.8,opacity:.95,interactive:false}).addTo(leaders);L.circleMarker(point,{radius:6,color:'#ffffff',weight:2,fillColor:'#a32232',fillOpacity:1,interactive:false}).addTo(leaders);}
      }
    }map.on('zoomend moveend resize',draw);draw();
    return {dispose(){map.off('zoomend moveend resize',draw);map.removeLayer(leaders);}};
  }

  const halfWidth=text=>12+[...text].reduce((width,letter)=>width+(letter>'\u2e80'?8.5:5),0);
  // Whether a name of that half width, with its middle at x, y, is inside the map, clear of its boxes and buttons and of the points `shown`. All in pixels of the map.
  function clearOf(map,shown=[]){
    const size=map.getSize(),frame=map.getContainer?.(),at=frame?.getBoundingClientRect?.();
    const boxes=at?[...frame.querySelectorAll?.('.leaflet-control')||[],...frame.parentElement?.querySelectorAll?.('.history-overview')||[]].map(box=>box.getBoundingClientRect()).filter(box=>box.width).map(box=>({left:box.left-at.left,right:box.right-at.left,top:box.top-at.top,bottom:box.bottom-at.top})):[];
    return (x,y,half)=>x-half>=0&&x+half<=size.x&&boxes.every(box=>x+half<box.left||x-half>box.right||y+17<box.top||y-17>box.bottom)&&!shown.some(p=>Math.abs(p.x-x)<half+6&&Math.abs(p.y-y)<21);
  }
  // Each name goes where Natural Earth puts it. If a box of the map covers it there, to the nearest clear place inside the country.
  function addCountryLabels(map,geometry,language='en'){
    if(!geometry)return null;const L=window.L,group=L.layerGroup().addTo(map),say=saying(language),names={Canada:say('Canada','Canadá'),Mexico:say('Mexico','México'),'United States of America':say('United States','Estados Unidos')};
    const countries=(geometry.features||[]).filter(({properties:p})=>names[p?.ADMIN]&&Number.isFinite(p.LABEL_Y)&&Number.isFinite(p.LABEL_X));
    function place(){group.clearLayers();const free=clearOf(map),size=map.getSize();
      for(const f of countries){const p=f.properties,name=names[p.ADMIN],half=halfWidth(name),own=map.latLngToContainerPoint([p.LABEL_Y,p.LABEL_X]);let best={at:[p.LABEL_Y,p.LABEL_X],far:Infinity};
        if(own.x>0&&own.y>0&&own.x<size.x&&own.y<size.y&&!free(own.x,own.y,half))for(let y=20;y<size.y;y+=20)for(let x=20;x<size.x;x+=20){const far=Math.hypot(x-own.x,y-own.y);if(far>=best.far||!free(x,y,half))continue;const at=map.containerPointToLatLng([x,y]);if(contains(f,at.lng,at.lat))best={at,far};}
        L.marker(best.at,{interactive:false,keyboard:false,icon:L.divIcon({className:'history-country-label',iconSize:[150,28],iconAnchor:[75,14],html:'<span>'+esc(name)+'</span>'})}).addTo(group);
      }
    }
    map.on('moveend zoomend resize',place);place();return group;
  }
  // `points` are the epicentres of the map, as [latitude, longitude]: the name of a plate is left out where it would cover them.
  function addTectonicContext(map,geometry,language='en',points=[]){
    if(!geometry)return null;const L=window.L,palette={PA:'#7651c8',NA:'#d18a24',CO:'#cc4778',RI:'#9d3b2e',CA:'#5d739e',JF:'#477da6',NZ:'#8a7052'};
    const plates={...geometry,features:geometry.features.filter(f=>f.properties?.kind==='plate')},boundaries={...geometry,features:geometry.features.filter(f=>f.properties?.kind==='boundary')};
    const group=L.layerGroup().addTo(map);L.geoJSON(plates,{interactive:false,style:f=>({stroke:false,fillColor:palette[f.properties.plate_code]||'#64748b',fillOpacity:.12})}).addTo(group);L.geoJSON(boundaries,{interactive:false,style:{color:'#fff',weight:6,opacity:.95}}).addTo(group);L.geoJSON(boundaries,{interactive:false,style:{color:'#203854',weight:2.4,opacity:1}}).addTo(group);
    const say=saying(language),names={PA:say('Pacific','Pacífica'),NA:say('North America','Norteamericana'),CO:say('Cocos','Cocos'),RI:say('Rivera','Rivera'),CA:say('Caribbean','Caribe'),JF:say('Juan de Fuca','Juan de Fuca'),NZ:say('Nazca','Nazca')},labels=L.layerGroup().addTo(map);
    // Find presentation anchors inside each visible model polygon. These labels
    // are cartographic context; no event membership or geometry is changed.
    function labelVisiblePlates(){labels.clearLayers();const size=map.getSize(),placed=[],free=clearOf(map,points.map(point=>map.latLngToContainerPoint(point)));
      for(const f of plates.features){const code=f.properties.plate_code;if(!names[code])continue;const bounds=L.geoJSON(f).getBounds(),half=halfWidth(code+' · '+names[code]);let best=null;
        for(let iy=1;iy<=8;iy++)for(let ix=1;ix<=10;ix++){const x=size.x*ix/11,y=size.y*iy/9,point=map.containerPointToLatLng([x,y]);if(!bounds.contains(point)||!contains(f,point.lng,point.lat)||placed.some(p=>Math.hypot(p.x-x,p.y-y)<150)||!free(x,y,half))continue;
          const target=code==='CO'?[.27,.80]:code==='NA'?[.70,.24]:[.22,.28],score=Math.hypot(x/size.x-target[0],y/size.y-target[1]);if(!best||score<best.score)best={x,y,point,score};}
        if(best){placed.push(best);labels.addLayer(L.marker(best.point,{interactive:false,keyboard:false,icon:L.divIcon({className:'history-plate-label',iconSize:[180,30],iconAnchor:[90,15],html:'<span>'+code+' · '+esc(names[code]||code)+'</span>'})}));}
      }
    }
    const key=L.control({position:'bottomright'});key.onAdd=()=>{const box=L.DomUtil.create('div','tectonic-key');box.innerHTML='<strong>PB2002 · '+say('Tectonic plates','Placas tectónicas')+'</strong><div>'+Object.entries(names).map(([code,name])=>'<span><i style="--plate:'+palette[code]+'"></i>'+code+' · '+name+'</span>').join('')+'</div><small>'+say('Static geological context; not risk.','Contexto geológico estático; no riesgo.')+'</small>';return box;};key.addTo(map);map.on('moveend zoomend resize',labelVisiblePlates);labelVisiblePlates();map.attributionControl.addAttribution('PB2002 · Bird (2003) · Ahlenius / Nordpil / csterling · ODC-BY 1.0');return {group,key,labels};
  }
  return Object.freeze({addCountryLabels,addTectonicContext,pointIdentity,heatSourceColor,darkPage,magnitudeTones,magnitudeColor,contains,coordinateText,shakingLinks,install,declutterRanks});
});
