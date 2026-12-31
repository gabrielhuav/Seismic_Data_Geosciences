'use strict';

// Cartographic services are independent of the earthquake catalogue providers.
window.SeismicBasemaps = Object.freeze({
  local: {labelKey:'baseLocal',statusKey:'baseLocalNote'},
  osm: {labelKey:'baseOsm',statusKey:'baseOsmNote',url:'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'},
  'osm-hot': {labelKey:'baseOsmHot',statusKey:'baseOsmHotNote',url:'https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png',subdomains:'abc',
    attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> / ODbL · <a href="https://www.hotosm.org/">Humanitarian OpenStreetMap Team</a> · <a href="https://www.openstreetmap.fr/usage/">OpenStreetMap France</a>'},
  'usgs-topo': {labelKey:'baseUsgs',statusKey:'baseUsgsNote',url:'https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{z}/{y}/{x}',
    attribution:'<a href="https://www.usgs.gov/programs/national-geospatial-program/national-map">U.S. Geological Survey, National Geospatial Program</a> · USGS The National Map; USGS Global Ecosystems; U.S. Census Bureau; USFS; Natural Earth; U.S. Department of State HIU; NOAA NCEI'},
  'nasa-blue-marble': {labelKey:'baseNasa',statusKey:'baseNasaNote',maxNativeZoom:8,
    url:'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/wmts.cgi?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=BlueMarble_ShadedRelief_Bathymetry&STYLE=default&TILEMATRIXSET=GoogleMapsCompatible_Level8&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&FORMAT=image%2Fjpeg',
    attribution:'Imagery provided by <a href="https://nasa-gibs.github.io/gibs-api-docs/">NASA Global Imagery Browse Services (GIBS), NASA ESDIS</a> · Blue Marble, August 2004'}
});

// Pure display transforms never replace the source coordinates used by exports.
window.SeismicMapGeometry = (function () {
  const displayLongitude = longitude => longitude > 0 ? longitude - 360 : longitude;
  // Rebuild each ring continuously, then shift the entire polygon. Raw GeoJSON and
  // event coordinates remain unchanged; shifting isolated vertices would tear Russia.
  function displayPolygon(rings) {
    let shellCenter;
    return rings.map((ring, index) => {
      // A ring around a pole reaches it along 180°. Here it goes on without that detour, from its point nearest to the pole, and closes there.
      const pole = ring.find(p => Math.abs(p[1]) === 90)?.[1];
      let continuous = ring.map(point => [...point]);
      if (pole) {
        continuous = continuous.slice(0, -1).filter(p => p[1] !== pole);
        const first = continuous.reduce((best, p, i) => Math.abs(p[1] - pole) < Math.abs(continuous[best][1] - pole) ? i : best, 0);
        continuous = [...continuous.slice(first), ...continuous.slice(0, first), [...continuous[first]]];
      }
      for (let i = 1; i < continuous.length; i++) continuous[i][0] += 360 * Math.round((continuous[i - 1][0] - continuous[i][0]) / 360);
      if (pole) {
        const [start, end] = [continuous[0], continuous[continuous.length - 1]];
        continuous.push([end[0], pole], [(start[0] + end[0]) / 2, pole], [start[0], pole], [...start]);
      }
      const center = continuous.reduce((sum, p) => sum + p[0], 0) / Math.max(1, continuous.length);
      if (!index) shellCenter = center > 0 ? center - 360 : center;
      const shift = 360 * Math.round((shellCenter - center) / 360);
      return continuous.map(p => [p[0] + shift, ...p.slice(1)]);
    });
  }
  return {displayLongitude, displayPolygon};
})();

// A screen-space count display, not a geographic rate or magnitude-weighted
// estimate. Raw grid counts conserve every visible source row before smoothing.
window.SeismicMapHeat = (function () {
  const spec=Object.freeze({grid_css_pixels:8,radius_css_pixels:32,sigma_css_pixels:12,
    weight_per_source_row:1,normalization:'log1p_relative_to_viewport_max'});
  const palette=Object.freeze([{at:0,color:'#24658b'},{at:.35,color:'#28b7a6'},
    {at:.7,color:'#f0cf58'},{at:1,color:'#d84a35'}].map(Object.freeze));
  const support=spec.radius_css_pixels/spec.grid_css_pixels,sigma=spec.sigma_css_pixels/spec.grid_css_pixels;
  const weights=Array.from({length:2*support+1},(_,i)=>Math.exp(-.5*((i-support)/sigma)**2));
  const total=weights.reduce((n,v)=>n+v,0),kernel=weights.map(v=>v/total);
  function create(width,height){
    const columns=Math.ceil(width/spec.grid_css_pixels),rows=Math.ceil(height/spec.grid_css_pixels);
    return {width,height,columns,rows,counts:new Uint32Array(columns*rows),visible_rows:0,occupied_cells:0};
  }
  function add(grid,x,y){
    if(!Number.isFinite(x)||!Number.isFinite(y)||x<0||y<0||x>=grid.width||y>=grid.height)return false;
    const at=Math.floor(y/spec.grid_css_pixels)*grid.columns+Math.floor(x/spec.grid_css_pixels);
    if(!grid.counts[at])grid.occupied_cells++;grid.counts[at]++;grid.visible_rows++;return true;
  }
  function smooth(grid){
    const {columns,rows,counts}=grid,horizontal=new Float64Array(counts.length),values=new Float64Array(counts.length);
    for(let y=0;y<rows;y++)for(let x=0;x<columns;x++){
      let v=0;for(let k=-support;k<=support;k++){const xx=x+k;if(xx>=0&&xx<columns)v+=counts[y*columns+xx]*kernel[k+support];}
      horizontal[y*columns+x]=v;
    }
    let max=0;
    for(let y=0;y<rows;y++)for(let x=0;x<columns;x++){
      let v=0;for(let k=-support;k<=support;k++){const yy=y+k;if(yy>=0&&yy<rows)v+=horizontal[yy*columns+x]*kernel[k+support];}
      values[y*columns+x]=v;if(v>max)max=v;
    }
    return {values,max};
  }
  const rgb=hex=>[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));
  const colors=Array.from({length:256},(_,i)=>{
    const t=i/255,upper=palette.findIndex(p=>p.at>=t),b=palette[Math.max(1,upper)],a=palette[Math.max(1,upper)-1],fraction=(t-a.at)/(b.at-a.at),from=rgb(a.color),to=rgb(b.color);
    return [...from.map((v,n)=>Math.round(v+(to[n]-v)*fraction)),Math.round(220*Math.sqrt(t))];
  });
  function rgba(smoothed){
    const bytes=new Uint8ClampedArray(smoothed.values.length*4),denominator=Math.log1p(smoothed.max);
    if(!denominator)return bytes;
    for(let i=0;i<smoothed.values.length;i++){
      if(!smoothed.values[i])continue;
      const value=Math.max(1,Math.min(255,Math.round(255*Math.log1p(smoothed.values[i])/denominator)));
      bytes.set(colors[value],i*4);
    }
    return bytes;
  }
  return Object.freeze({spec,palette,create,add,smooth,rgba});
})();

// Local cartography and one canvas keep geographic context independent of tile APIs.
window.createSeismicMap = function ({element, basemap, onSelect, onHighlight = () => {}, onViewChange = () => {}, onBaseChange = () => {}, onBaseStatus = () => {}, onCountrySelect = () => {}, onAdmin1Select = () => {}, onDisplayChange = () => {}, sourceStyle = () => null, translate = key => key, formatNumber = String, getLanguage = () => window.SeismicI18n?.language || document.documentElement.lang || 'es', largeFiles = () => null}) {
  let region = L.latLngBounds([[14, -190], [84, -50]]), activeBase = 'local', tiles = null, tileErrors = 0, selectedId = '', baseSelect = null, baseLabel = null;
  let selectedCountry = '', admin1Layer = null, admin1Data = null, admin1Country = '', admin1Context = false, selectedAdmin1 = '', tectonicLayer = null, tectonicData = null, tectonicDetails = null, tectonicKey = null, overlayHover = null;
  // The world map draws the selections with events of the large catalogues. Its view goes around the globe and closer; the others keep their limits.
  let world=null,worldOn=false,records=[],worldPlace=null;
  const REGION={bounds:[[-5,-210],[85,-40]],least:1.5,most:12};
  let displayMode='points',colorMode='depth',displayEvidence={mode:'points',color_encoding:'depth',selected_rows:0,visible_rows:0};
  const heat=window.SeismicMapHeat;
  const baseSpecs=window.SeismicBasemaps;
  const color = (name, fallback) => window.getComputedStyle?.(document.documentElement).getPropertyValue(name).trim() || fallback;
  const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const {displayLongitude, displayPolygon} = window.SeismicMapGeometry;
  const eventLatLng = event => [event.latitude, displayLongitude(event.longitude)];
  const countryId = properties => /^[A-Z]{3}$/.test(properties.ISO_A3 || '') ? properties.ISO_A3 : 'NE_' + String(properties.ADMIN || '').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
  function visualFeature(feature) {
    const g = feature.geometry;
    return {...feature, geometry: !g ? g : g.type === 'Polygon' ? {...g, coordinates: displayPolygon(g.coordinates)}
      : g.type === 'MultiPolygon' ? {...g, coordinates: g.coordinates.map(displayPolygon)}
      : g.type === 'LineString' ? {...g, coordinates: displayPolygon([g.coordinates])[0]}
      : g.type === 'MultiLineString' ? {...g, coordinates: g.coordinates.map(line=>displayPolygon([line])[0])} : g};
  }
  const visualBasemap = {...basemap, features: basemap.features.map(visualFeature)};
  const map = L.map(element, {
    preferCanvas: true, trackResize:false, minZoom: 1.5, maxZoom: 12, zoomSnap: .25,
    maxBounds: REGION.bounds, maxBoundsViscosity: .8,
    attributionControl: true, keyboard: true, zoomAnimation: !reducedMotion?.matches,
    fadeAnimation: !reducedMotion?.matches, markerZoomAnimation: !reducedMotion?.matches
  });
  reducedMotion?.addEventListener?.('change', event => {map.options.zoomAnimation = !event.matches;map.options.fadeAnimation = !event.matches;map.options.markerZoomAnimation = !event.matches;});
  map.attributionControl.setPrefix('<a href="https://leafletjs.com/">Leaflet</a>');
  const naturalAttribution = '<a href="https://www.naturalearthdata.com/about/terms-of-use/">Made with Natural Earth</a>';
  map.attributionControl.addAttribution(naturalAttribution);
  L.control.scale({imperial: false, maxWidth: 120}).addTo(map);
  const tectonicPane = map.createPane('seismicTectonics');tectonicPane.style.zIndex = 350;tectonicPane.style.pointerEvents = 'none';
  const admin1Pane = map.createPane('seismicAdmin1');admin1Pane.style.zIndex = 410;
  const tectonicDetailPane=map.createPane('seismicTectonicDetails');tectonicDetailPane.style.zIndex=445;tectonicDetailPane.style.pointerEvents='none';
  const contextLabelPane = map.createPane('seismicContextLabels');contextLabelPane.style.zIndex = 460;contextLabelPane.style.pointerEvents = 'none';
  const heatPane = map.createPane('seismicHeat');heatPane.style.zIndex = 405;heatPane.style.pointerEvents = 'none';
  const eventPane = map.createPane('seismicEvents');eventPane.style.zIndex = 450;eventPane.style.pointerEvents = 'none';
  const contextLabels = L.layerGroup().addTo(map);
  const countryRenderer = L.canvas({padding: .25});
  const countryStyle = f => ({color: countryId(f.properties) === selectedCountry ? color('--green','#126a5b') : color('--map-boundary', '#889e97'), weight: countryId(f.properties) === selectedCountry ? 1.8 : activeBase === 'local' ? .9 : .55,
    fillColor: countryId(f.properties) === selectedCountry || f.properties.ADMIN === 'Mexico' ? color('--map-focus-land', '#f1e8ce') : color('--map-land', '#f0f2e8'), fillOpacity: activeBase !== 'local' ? .002 : tectonicData ? .38 : 1});
  const countries = L.geoJSON(visualBasemap, {
    renderer: countryRenderer, interactive: true,
    style: countryStyle,
    onEachFeature(feature, layer) {
      layer.on('click',event=>{if(nearestRecord(event.containerPoint))return;onCountrySelect(countryId(feature.properties),feature.properties);});
      layer.on('mouseover',()=>{overlayHover={kind:'country',feature};layer.setStyle({weight:2,fillOpacity:activeBase==='local'?.6:.12});});
      layer.on('mouseout',()=>{overlayHover=null;layer.setStyle(countryStyle(feature));});
    }
  }).addTo(map);
  const labelPane = map.createPane('countryLabels');
  labelPane.style.zIndex = 420; labelPane.style.pointerEvents = 'none';
  const labelLayer = L.layerGroup().addTo(map);
  const safe = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // A text and the name of a place in the language of the page.
  const spanish = () => String(getLanguage()).startsWith('es'), say = (en, es) => window.SeismicI18n?.words?.({en, es}, getLanguage()) ?? (spanish() ? es : en);
  const placeLabel = text => window.SeismicI18n?.placeLabel?.(text, getLanguage()) ?? text;
  const nameOf = (id, en, es) => window.SeismicI18n?.nameOf?.(id, en, es, getLanguage()) ?? (spanish() ? es : en);
  function countryIcon(properties) {
    const key = 'country.' + properties.ADMIN, translated = translate(key);
    return L.divIcon({className: 'country-label', iconSize: [130, 22], iconAnchor: [65, 11],
      html: safe(translated === key ? nameOf(properties.ISO_A3, properties.NAME_EN, properties.NAME_EN) || properties.ADMIN : translated)});
  }
  const labelSpecs = basemap.features.filter(f => Number.isFinite(f.properties.LABEL_X) && Number.isFinite(f.properties.LABEL_Y)).map(f => {
    const p = f.properties, major = ['Mexico', 'United States of America', 'Canada', 'Cuba'].includes(p.ADMIN);
    return {properties: p, minZoom: major ? 1.5 : 5, marker: L.marker([p.LABEL_Y, displayLongitude(p.LABEL_X)], {pane: 'countryLabels', interactive: false, keyboard: false, icon: countryIcon(p)})};
  });
  function labels() {labelLayer.clearLayers();if(worldOn){contextLabels.clearLayers();return;}if (activeBase === 'local')for (const spec of labelSpecs) if (map.getZoom() >= spec.minZoom) {spec.marker.setIcon(countryIcon(spec.properties));labelLayer.addLayer(spec.marker);}contextualLabels();}
  function featureName(feature) {
    const p=feature.properties||{};
    if(p.admin1_id)return nameOf(p.admin1_id,p.label_en,p.label_es)||p.source_name||p.admin1_id;
    const key='country.'+p.ADMIN,value=translate(key);return value===key?nameOf(p.ISO_A3,p.NAME_EN,p.NAME_EN)||p.ADMIN:value;
  }
  // These positions are presentation anchors for regional plate names, not event
  // membership or model geometry. All outlines come from the supplied PB2002 data.
  const plateLabels = {
    PA:{point:[35,-157],es:'Pacífica',en:'Pacific'},NA:{point:[51,-105],es:'Norteamericana',en:'North America'},
    CO:{point:[10,-98],es:'Cocos',en:'Cocos'},RI:{point:[20,-108],es:'Rivera',en:'Rivera'},
    CA:{point:[17,-75],es:'Caribe',en:'Caribbean'},JF:{point:[44,-129],es:'Juan de Fuca',en:'Juan de Fuca'},NZ:{point:[-3,-85],es:'Nazca',en:'Nazca'}
  };
  function labelIcon(text,accent=false) {
    return L.divIcon({className:'seismic-context-label',iconSize:[150,24],iconAnchor:[75,12],html:`<span style="display:inline-block;padding:3px 7px;border:1px solid ${safe(color('--map-boundary','#889e97'))};border-radius:5px;background:${safe(color('--paper','#fff'))};color:${accent?'#183451':safe(color('--ink','#183c39'))};font:700 ${accent?'13':'10'}px/1.4 Arial,sans-serif;white-space:nowrap;box-shadow:0 1px 4px #0002">${safe(text)}</span>`});
  }
  function coordinatePoints(geometry, onlyDisplayed=false) {
    const points=[];
    function walk(value){if(!Array.isArray(value))return;if(typeof value[0]==='number'&&typeof value[1]==='number'){const [lon,lat]=value;if(Number.isFinite(lon)&&Number.isFinite(lat)&&(!onlyDisplayed||(lon>=-210&&lon<=-40&&lat>=-5&&lat<=85)))points.push([lat,lon]);}else for(const child of value)walk(child);}
    walk(geometry?.coordinates);return points;
  }
  function contextualLabels() {
    contextLabels.clearLayers();
    if(tectonicData){const codes=new Set(tectonicData.features.filter(f=>f.properties?.kind==='plate').map(f=>f.properties.plate_code));for(const [code,label] of Object.entries(plateLabels))if(codes.has(code)&&(map.getZoom()>=3||['PA','NA','CA'].includes(code)))contextLabels.addLayer(L.marker(label.point,{pane:'seismicContextLabels',interactive:false,keyboard:false,icon:labelIcon(code+' · '+say(label.en,label.es),true)}));}
    if(admin1Data&&selectedAdmin1){const f=admin1Data.features.find(f=>f.properties.admin1_id===selectedAdmin1);if(f){const points=coordinatePoints(f.geometry,true);if(points.length){let south=Infinity,north=-Infinity,west=Infinity,east=-Infinity;for(const [lat,lon] of points){south=Math.min(south,lat);north=Math.max(north,lat);west=Math.min(west,lon);east=Math.max(east,lon);}contextLabels.addLayer(L.marker([(south+north)/2,(west+east)/2],{pane:'seismicContextLabels',interactive:false,keyboard:false,icon:labelIcon(featureName(f))}));}}}
  }
  const admin1Style = f => ({pane:'seismicAdmin1',color:color('--green','#126a5b'),weight:f.properties.admin1_id===selectedAdmin1?2.5:1.1,fillColor:color('--green','#126a5b'),fillOpacity:f.properties.admin1_id===selectedAdmin1?.11:.002});
  function clearAdmin1() {
    if(admin1Layer)map.removeLayer(admin1Layer);admin1Layer=null;admin1Data=null;admin1Country='';admin1Context=false;selectedAdmin1='';overlayHover=null;contextualLabels();
  }
  function setAdmin1({geometry,countryId:country,selectedId:selection='',contextOnly=false}={}) {
    if(!geometry||!country||worldOn){clearAdmin1();return;}
    if(geometry.type!=='FeatureCollection'||!Array.isArray(geometry.features))throw new Error('Invalid administrative geometry');
    const features=geometry.features.filter(f=>f.properties?.country_id===country&&f.properties?.admin1_id).map(visualFeature);
    if(admin1Layer)map.removeLayer(admin1Layer);
    admin1Data={type:'FeatureCollection',features};admin1Country=country;admin1Context=!!contextOnly;selectedAdmin1=!admin1Context&&features.some(f=>f.properties.admin1_id===selection)?selection:'';overlayHover=null;
    // One interactive renderer lets clicks outside the selected country's
    // administrative polygons reach the country shapes beneath them. A second
    // full-map canvas would otherwise intercept those pointer events.
    admin1Layer=L.geoJSON(admin1Data,{pane:'seismicAdmin1',renderer:countryRenderer,interactive:!admin1Context,style:admin1Style,onEachFeature(feature,layer){
      if(admin1Context)return;
      layer.on('click',event=>{if(nearestRecord(event.containerPoint))return;onAdmin1Select(feature.properties.admin1_id,feature.properties);});
      layer.on('mouseover',()=>{overlayHover={kind:'admin1',feature};layer.setStyle({weight:2.5,fillOpacity:.15});});
      layer.on('mouseout',()=>{overlayHover=null;layer.setStyle(admin1Style(feature));});
    }}).addTo(map);contextualLabels();
  }
  const platePalette={PA:'#7651c8',NA:'#d18a24',CO:'#cc4778',RI:'#9d3b2e',CA:'#5d739e',JF:'#477da6',NZ:'#8a7052'};
  function tectonicStyle(feature) {
    const p=feature.properties||{};
    if(p.kind==='boundary')return {pane:'seismicTectonics',interactive:false,color:color('--chart-alt','#b57132'),weight:1.6,opacity:.9,dashArray:'5 5',fill:false};
    // Without a stroke: the boundaries are drawn apart, and a plate also ends where its data were cut at 180°.
    return {pane:'seismicTectonics',interactive:false,stroke:false,fillColor:platePalette[p.plate_code]||'#7e919e',fillOpacity:.24};
  }
  function tectonicLegendHTML(){return '<strong>PB2002 · '+say('Tectonic plates','Placas tectónicas')+'</strong><div>'+Object.entries(plateLabels).filter(([code])=>new Set(tectonicData.features.map(f=>f.properties.plate_code)).has(code)).map(([code,p])=>'<span><i style="--plate:'+platePalette[code]+'"></i>'+code+' · '+say(p.en,p.es)+'</span>').join('')+'</div><small>'+say('Dark boundaries + white halo. Heat shows records, not hazard.','Límites oscuros con halo blanco. El calor muestra registros; no riesgo.')+'</small>';}
  const tectonicAttribution='PB2002: <a href="https://doi.org/10.1029/2001GC000252">Bird (2003)</a> · GeoJSON: Hugo Ahlenius / Nordpil / csterling · ODC-BY 1.0';
  let plateGeometry=null;
  function setTectonics(geometry) {
    plateGeometry=geometry||null;world?.setPlates(worldOn?plateGeometry:null);if(worldOn)geometry=null;
    if(geometry&&(geometry.type!=='FeatureCollection'||!Array.isArray(geometry.features)))throw new Error('Invalid tectonic geometry');
    if(tectonicDetails)map.removeLayer(tectonicDetails);tectonicDetails=null;if(tectonicKey)map.removeControl(tectonicKey);tectonicKey=null;
    if(tectonicLayer)map.removeLayer(tectonicLayer);tectonicLayer=null;tectonicData=null;map.attributionControl.removeAttribution(tectonicAttribution);
    if(geometry){tectonicData={...geometry,features:geometry.features.map(visualFeature)};tectonicLayer=L.geoJSON(tectonicData,{pane:'seismicTectonics',interactive:false,renderer:L.canvas({pane:'seismicTectonics',padding:.25}),style:tectonicStyle}).addTo(map);map.attributionControl.addAttribution(tectonicAttribution);}
    if(tectonicData){
      const boundaries={...tectonicData,features:tectonicData.features.filter(f=>f.properties.kind==='boundary')};
      const layer= (data,style)=>L.geoJSON(data,{pane:'seismicTectonicDetails',interactive:false,renderer:L.canvas({pane:'seismicTectonicDetails',padding:.25}),style});
      tectonicDetails=L.layerGroup([
        layer(boundaries,{color:'#ffffff',weight:6,opacity:.97,fill:false}),
        layer(boundaries,{color:'#203854',weight:2.4,opacity:1,fill:false})
      ]).addTo(map);
      tectonicKey=L.control({position:'bottomright'});tectonicKey.onAdd=()=>{const box=L.DomUtil.create('div','tectonic-key');box.setAttribute('aria-label',say('PB2002 tectonic plate legend','Leyenda de placas tectónicas PB2002'));const codes=new Set(tectonicData.features.map(f=>f.properties.plate_code));box.innerHTML=tectonicLegendHTML();L.DomEvent.disableClickPropagation(box);return box;};tectonicKey.addTo(map);
    }
    countries.setStyle(countryStyle);contextualLabels();
  }
  /* What the page itself chose to show (all the records, a country…) is shown again when the box of the map changes, until the reader moves the map. */
  let framing=null,ours=0,raised=null;
  const quietly=work=>{ours++;try{return work();}finally{ours--;}};
  // Leaflet goes back inside the limits with an animation, which would end after the next frame has been chosen and undo it: here it is immediate.
  function settle(){
    const inside=map.panInsideBounds;if(inside)map.panInsideBounds=(limits,options)=>inside.call(map,limits,{animate:false,...options});
    quietly(()=>map.invalidateSize({pan:true,animate:false}));if(inside)map.panInsideBounds=inside;
  }
  function show(bounds,inset,maxZoom){
    // A fixed inset on a very low map gives Leaflet a negative height, whose zoom is not a number.
    const {x,y}=map.getSize(),room=Math.min(inset,Math.max(0,(Math.min(x,y)-1)/2));
    // A low map may go further out than the others, to show the whole region. The figures of the article keep their zoom.
    if(!worldOn&&map.getBoundsZoom&&L.point&&!document.body?.classList?.contains('article-figure')){map.options.minZoom=.5;map.options.minZoom=Math.min(REGION.least,map.getBoundsZoom(bounds,false,L.point(2*room,2*room)));map.fire?.('zoomlevelschange');}
    quietly(()=>map.fitBounds(bounds,{padding:[room,room],...(maxZoom?{maxZoom}:{}),animate:false}));framing=[bounds,inset,maxZoom];raised=null;
  }
  function fitGeometry(feature) {
    if(!feature)return false;const points=coordinatePoints(feature.geometry,true);if(!points.length)return false;
    map.closePopup();show(L.latLngBounds(points),35,8);return true;
  }
  function basePickerLabels() {
    if(!baseSelect)return;
    baseLabel.textContent=translate('mapBase');baseSelect.setAttribute('aria-label',translate('mapBase'));
    for(const option of baseSelect.options)option.textContent=translate(baseSpecs[option.value].labelKey);
    baseSelect.value=activeBase;
  }
  function setBase(id, persist = true) {
    if (!Object.hasOwn(baseSpecs,id)) id = 'local';
    // Preserve Leaflet's remove observer, which clears the retired attribution.
    if (tiles) {tiles.off('tileerror');map.removeLayer(tiles);tiles = null;}
    activeBase = id;tileErrors = 0;
    if (id === 'local') {
      if (!worldOn && !map.hasLayer(countries)) countries.addTo(map);
      map.attributionControl.addAttribution(naturalAttribution);onBaseStatus('baseLocalNote');
    } else {
      // Transparent Natural Earth hit areas retain country selection above remote
      // backgrounds; their original attribution therefore remains applicable.
      if (!worldOn && !map.hasLayer(countries)) countries.addTo(map);
      const source=baseSpecs[id];
      // Only tiles in the user's current viewport are requested. No probes,
      // prefetch, offline downloads or periodic retries are performed.
      tiles = L.tileLayer(source.url, {attribution: source.attribution, maxZoom: 14,
        maxNativeZoom: source.maxNativeZoom ?? 12, ...(source.subdomains ? {subdomains:source.subdomains} : {}), updateWhenIdle: true, keepBuffer: 0}).addTo(map);
      tiles.on('tileerror', () => {
        tileErrors++;
        if (tileErrors >= 3 && activeBase === id) {setBase('local', false);onBaseStatus('baseFallback');onBaseChange('local');}
      });
      onBaseStatus(source.statusKey);
    }
    countries.setStyle(countryStyle);world?.setBase(id);labels();basePickerLabels();if (persist) onBaseChange(id);
  }
  const baseControl=L.control({position:'topright'});
  baseControl.onAdd=()=>{
    const container=L.DomUtil.create('div','map-base-control'),label=document.createElement('label');
    baseLabel=document.createElement('span');baseSelect=document.createElement('select');baseSelect.id='mapBaseExpanded';
    for(const id of Object.keys(baseSpecs)){const option=document.createElement('option');option.value=id;baseSelect.append(option);}
    label.append(baseLabel,baseSelect);container.append(label);basePickerLabels();
    baseSelect.addEventListener('change',()=>setBase(baseSelect.value));
    baseSelect.addEventListener('keydown',event=>{if(!['Escape','Tab'].includes(event.key))event.stopPropagation();});
    L.DomEvent.disableClickPropagation(container);L.DomEvent.disableScrollPropagation(container);
    return container;
  };
  baseControl.addTo(map);
  const mapTools=window.SeismicMapTools?.install(map,{picker:false,getLanguage,geometry:basemap,getAdmin1:()=>admin1Data,placeAt:latlng=>worldOn?world.placeAt(latlng)||{}:null});

  const EventsLayer = L.Layer.extend({
    onAdd(m) {
      this._map = m; this._canvas = L.DomUtil.create('canvas', 'epicenter-canvas leaflet-zoom-hide');
      this._canvas.setAttribute('aria-hidden', 'true');eventPane.appendChild(this._canvas);this._overlay=L.DomUtil.create('canvas','heat-epicenter-overlay leaflet-zoom-hide');this._overlay.setAttribute('aria-hidden','true');eventPane.appendChild(this._overlay);
      m.on('moveend zoomend resize viewreset', this.redraw, this);this.redraw();
    },
    onRemove(m) {m.off('moveend zoomend resize viewreset', this.redraw, this);this._canvas.remove();this._overlay.remove();},
    redraw() {
      if (!this._map || !this._canvas || worldOn) return;
      const started=window.performance?.now?.();
      const size = this._map.getSize();if (!size.x || !size.y) return;
      const ratio = Math.min(window.devicePixelRatio || 1, 2), c = this._canvas;
      const colors={unknown:color('--point-unknown','#526f7a'),deep:color('--point-deep','#bc5b1e'),shallow:color('--point-shallow','#087568')};
      const origin=this._map.getPixelBounds?.().min,center=origin?null:this._map.getCenter();
      const pointKey=[this._map.getZoom(),size.x,size.y,ratio,origin?.x??center.lat,origin?.y??center.lng,selectedId,colorMode,colors.unknown,colors.deep,colors.shallow,color('--selection-halo','#fff'),color('--point-selected','#9b4b00')].join('|');
      // Leaflet can announce one unchanged view through resize, moveend and
      // zoomend. Retain the identical point raster; every source row and hit
      // target remains present. No aggregation or sample is introduced.
      if(displayMode==='points'&&this._pointCache&&this._pointCache.records===this.records&&this._pointCache.key===pointKey){
        document.getElementById('mapStatus').textContent=translate('visible',{visible:formatNumber(displayEvidence.visible_rows),filtered:formatNumber((this.records||[]).length)});
        if(this.records)onDisplayChange(JSON.parse(JSON.stringify(displayEvidence)));return;
      }
      if(displayMode==='heat')this._pointCache=null;
      // Keep the density below administrative outlines and geographic labels.
      const pane=displayMode==='heat'?heatPane:eventPane;if(c.parentElement!==pane)pane.appendChild(c);
      c.width = Math.round(size.x * ratio);c.height = Math.round(size.y * ratio);
      c.style.width = size.x + 'px';c.style.height = size.y + 'px';
      L.DomUtil.setPosition(c, this._map.containerPointToLayerPoint([0, 0]));
      const drawingPane=displayMode==='heat'?heatPane:eventPane;if(c.parentElement!==drawingPane)drawingPane.appendChild(c);
      const ctx = c.getContext('2d');ctx.setTransform(ratio, 0, 0, ratio, 0, 0);this.points = [];
      const overlay=this._overlay;overlay.width=c.width;overlay.height=c.height;overlay.style.width=c.style.width;overlay.style.height=c.style.height;L.DomUtil.setPosition(overlay,this._map.containerPointToLayerPoint([0,0]));overlay.hidden=displayMode!=='heat';
      let selectedPoint,visible;
      if(displayMode==='heat'){
        // A zoom can emit viewreset/zoomend/moveend for the same pixel bounds.
        // Reuse that grid instead of projecting a large selection three times.
        const topLeft=this._map.getPixelBounds?.().min,center=topLeft?null:this._map.getCenter();
        const key=[this._map.getZoom(),size.x,size.y,topLeft?.x??center.lat,topLeft?.y??center.lng].join('|');
        if(!this._heatCache||this._heatCache.records!==this.records||this._heatCache.key!==key){
          const grid=heat.create(size.x,size.y),projected=[];
          for(const e of this.records||[]){const p=this._map.latLngToContainerPoint(eventLatLng(e));heat.add(grid,p.x,p.y);if(p.x>=0&&p.y>=0&&p.x<size.x&&p.y<size.y)projected.push({event:e,point:p});}
          const smoothed=heat.smooth(grid);
          this._heatCanvas ||= document.createElement('canvas');this._heatCanvas.width=grid.columns;this._heatCanvas.height=grid.rows;
          const hc=this._heatCanvas.getContext('2d'),pixels=hc.createImageData(grid.columns,grid.rows);pixels.data.set(heat.rgba(smoothed));hc.putImageData(pixels,0,0);
          this._heatCache={key,records:this.records,projected,visible:grid.visible_rows,occupied:grid.occupied_cells,max:smoothed.max,columns:grid.columns,rows:grid.rows};
        }
        const cached=this._heatCache;ctx.imageSmoothingEnabled=true;ctx.drawImage(this._heatCanvas,0,0,cached.columns*heat.spec.grid_css_pixels,cached.rows*heat.spec.grid_css_pixels);
        if(selectedId){const selected=(this.records||[]).find(e=>e.id===selectedId);if(selected){const p=this._map.latLngToContainerPoint(eventLatLng(selected));if(p.x>=0&&p.y>=0&&p.x<size.x&&p.y<size.y)selectedPoint={x:p.x,y:p.y,radius:4};}}
        visible=cached.visible;
        const dots=overlay.getContext('2d');dots.setTransform(ratio,0,0,ratio,0,0);const paths=window.SeismicSourceWorkbench?.markerPath;let overlayRows=0;/* The heat surface has the same colours in every theme, and its points too. */for(const {event:e,point:p} of cached.projected){overlayRows++;const identity=sourceStyle(e),radius=Math.max(.8,(e.mag-2.5)*.65);dots.beginPath();dots.globalAlpha=.52;dots.fillStyle=window.SeismicMapTools?.magnitudeColor(window.SeismicMapTools?.heatSourceColor(identity)||identity?.color||'#334155',e.mag,false)||identity?.color||'#334155';if(paths&&identity)paths(dots,p.x,p.y,radius,identity.shape);else dots.arc(p.x,p.y,radius,0,Math.PI*2);dots.fill();if(e.mag>=6){dots.strokeStyle='#fff';dots.lineWidth=.8;dots.stroke();}}
        displayEvidence={mode:'heat',epicentre_overlay:{visible_rows:overlayRows,encoding:'Catalogue hue/shape and reported-magnitude shade; USGS Mexico uses warm orange in heat view. Every visible selected source row, no sampling.'},color_encoding:'relative_source_row_concentration',...heat.spec,selected_rows:(this.records||[]).length,visible_rows:visible,occupied_cells:cached.occupied,
          max_smoothed_cell_weight:cached.max,viewport_css_pixels:[size.x,size.y],palette:heat.palette.map(p=>({...p})),
          limits:['One equal weight per selected row whose epicentre center is inside the viewport; no sampling.',
            'Screen-space binned counts, Gaussian smoothing and log1p colors relative to the current viewport maximum; not a density per square kilometre.',
            'Radius and grid size are CSS pixels. Zoom, viewport size and panning change this visual density and its color scale; edge kernels are clipped.',
            'Reported magnitude is not a weight. This does not show magnitude energy, hazard, earthquake probability or completeness.',
            'Cells have no event identity. Country and active subdivision clicks remain geographic controls; inspect a source row in the table.']};
      }else{
      // Paint small symbols first so larger observations remain selectable and visible.
      this.paintOrder ||= [...(this.records||[])].sort((a,b)=>a.mag-b.mag);
      const visibleCatalogues=new Map(),dark=window.SeismicMapTools?.darkPage?.(),tones=window.SeismicMapTools?.magnitudeTones?.(dark)||[];
      this.sourceStyles ||= new Map();const marker=window.SeismicSourceWorkbench?.markerPath;
      for (const e of this.paintOrder) {
        const p = this._map.latLngToContainerPoint(eventLatLng(e));
        const dense = (this.records||[]).length > 3000;
        const radius = dense ? Math.max(1, (e.mag - 2.5) * .85) : Math.max(2.5, (e.mag - 2.5) * 1.5);
        if (p.x < -radius || p.x > size.x + radius || p.y < -radius || p.y > size.y + radius) continue;
        this.points.push({x: p.x, y: p.y, radius, event: e});
        const styleKey=colorMode+'|'+(e._catalog_id||'');
        if(colorMode!=='depth'&&!this.sourceStyles.has(styleKey))this.sourceStyles.set(styleKey,window.SeismicMapTools?.pointIdentity(sourceStyle(e),colorMode)||sourceStyle(e));
        const identity=colorMode!=='depth'?this.sourceStyles.get(styleKey):null;
        if(identity?.catalogue_id&&!visibleCatalogues.has(identity.catalogue_id))visibleCatalogues.set(identity.catalogue_id,{...identity});
        ctx.beginPath();ctx.globalAlpha = dense ? .65 : .9;
        ctx.fillStyle = (identity ? window.SeismicMapTools?.magnitudeColor(identity.color,e.mag,dark) || identity.color : null) || (e.depth === null ? colors.unknown : e.depth > 70 ? colors.deep : colors.shallow);
        if(identity&&marker)marker(ctx,p.x,p.y,radius,identity.shape);else ctx.arc(p.x,p.y,radius,0,Math.PI*2);
        ctx.fill();
        if(radius>=3.5){ctx.globalAlpha=.85;ctx.lineWidth=.7;ctx.strokeStyle=color('--selection-halo','#fff');ctx.stroke();}
        if (e.id === selectedId) selectedPoint = {x:p.x,y:p.y,radius};
      }
      visible=this.points.length;
      displayEvidence={mode:'points',magnitude_labels:{shown:0,rule:'No automatic text labels. Inspect a point or table row for its reported magnitude.'},color_encoding:colorMode,magnitude_tones:colorMode!=='depth'?['M < 3','3 ≤ M < 5','5 ≤ M < 7','M ≥ 7'].map((range,i)=>({range,lightness:tones[i]})):null,catalogue_palette:[...visibleCatalogues.values()],symbol_size:'Above 3000 selected rows: radius max(1, (reported M - 2.5) * 0.85), opacity 0.65. Otherwise radius max(2.5, (reported M - 2.5) * 1.5), opacity 0.9. CSS pixels; no sampling or coordinate displacement.',selected_rows:(this.records||[]).length,visible_rows:visible,viewport_css_pixels:[size.x,size.y]};
      }
      if (selectedPoint) {
        ctx.globalAlpha = 1;ctx.beginPath();ctx.arc(selectedPoint.x,selectedPoint.y,Math.max(8,selectedPoint.radius+4),0,Math.PI*2);
        ctx.lineWidth=5;ctx.strokeStyle=color('--selection-halo','#fff');ctx.stroke();
        ctx.lineWidth=2.5;ctx.strokeStyle=color('--point-selected','#9b4b00');ctx.stroke();
      }
      ctx.globalAlpha = 1;
      if(displayMode==='points')this._pointCache={records:this.records,key:pointKey};
      document.getElementById('mapStatus').textContent = translate('visible', {visible: formatNumber(visible), filtered: formatNumber((this.records || []).length)});
      if(this.records)onDisplayChange(JSON.parse(JSON.stringify(displayEvidence)));
      if(Number.isFinite(started)){
        const timing=document.getElementById('renderTiming');
        if(timing)timing.textContent=translate('canvasTiming',{ms:formatNumber(Math.round((window.performance.now()-started)*10)/10)});
      }
    },
    setRecords(records) {if(this.records!==records){this.records=records;this.paintOrder=null;this.sourceStyles=null;}this.redraw();},
    clear() {this.records=[];this.points=[];this.paintOrder=this.sourceStyles=this._pointCache=this._heatCache=null;for(const canvas of [this._canvas,this._overlay])if(canvas)canvas.width=canvas.height=0;}
  });
  const events = new EventsLayer().addTo(map);
  // One Leaflet map serves both extents: the regional one with its layers, and the world with its canvases.
  function createWorld() {
    const styleOf=(id,mode)=>{const identity=sourceStyle({_catalog_id:id});return window.SeismicMapTools?.pointIdentity(identity,mode)||identity;};
    world=window.SeismicWorldMap.create({map,files:largeFiles(),panes:{ground:map.getPane('overlayPane'),events:eventPane,top:contextLabelPane},styleOf,shapes:window.SeismicSourceWorkbench?.SHAPES,tone:window.SeismicMapTools.magnitudeColor,colour:name=>color(name,''),getLanguage,
      onDraw({evidence,key,milliseconds}){
        displayEvidence=evidence;
        document.getElementById('mapStatus').textContent=translate('visible',{visible:formatNumber(evidence.visible_rows),filtered:formatNumber(evidence.selected_rows)});
        const place=document.getElementById('worldLegend'),timing=document.getElementById('renderTiming');
        if(place&&key!==null)place.innerHTML=key;
        if(timing)timing.textContent=translate('canvasTiming',{ms:formatNumber(Math.round(milliseconds*10)/10)});
        onDisplayChange(JSON.parse(JSON.stringify(evidence)));
      }});
    world.setDisplay(displayMode);world.setColour(colorMode);world.setBase(activeBase);
  }
  const worldZoom=()=>{const size=map.getSize();return Math.log2(Math.max(size.x,size.y,256)/256);};
  function setExtent(extent) {
    const on=extent==='world';if(on===worldOn)return;
    map.closePopup();worldOn=on;framing=raised=null;element.classList?.toggle('map-is-world',on);
    if(on){
      if(!world)createWorld();
      for(const layer of [countries,tectonicLayer,tectonicDetails])if(layer)map.removeLayer(layer);
      if(tectonicKey)map.removeControl(tectonicKey);
      clearAdmin1();events.clear();
      map.setMaxBounds([[-85.05,-Infinity],[85.05,Infinity]]);map.options.maxZoom=14;map.options.minZoom=worldZoom();
      world.setPlates(plateGeometry);world.setCountry(selectedCountry).catch(()=>{});
    }else{
      world.hide();worldPlace=null;
      map.options.minZoom=REGION.least;map.options.maxZoom=REGION.most;map.setMaxBounds(REGION.bounds);
      countries.addTo(map);if(tiles)tiles.bringToFront?.();setTectonics(plateGeometry);
    }
    const box=document.getElementById('worldLegend');if(box){box.hidden=!on;if(!on)box.textContent='';}
    labels();
  }
  /* The record at a point of the map and its place on it. While the pointer moves, only the drawn symbols are looked at. */
  function locate(point,moving=false) {
    if(!point)return null;
    if(worldOn)return world.nearest(point,moving);
    const event=nearestRecord(point);return event&&{event,latlng:eventLatLng(event)};
  }
  function nearestRecord(point) {
    if(displayMode==='heat'||!point)return null;let nearest=null,best=Infinity;
    for(const candidate of events.points||[]){const distance=Math.hypot(candidate.x-point.x,candidate.y-point.y);if(distance<=Math.max(8,candidate.radius+3)&&distance<best){best=distance;nearest=candidate.event;}}
    return nearest;
  }
  const magnitudeText=e=>e.mag===null?safe(translate('withoutMagnitude')):`M ${safe(formatNumber(e.mag))} ${safe(e.magType || translate('unknownType'))}`;
  const placeName=({country,state})=>[state&&(nameOf(state.admin1_id,state.label_en,state.label_es)||state.source_name),country&&nameOf(country.id,country.en,country.es)].filter(Boolean).join(' · ');
  let hoverStamp=0,hoverTip=null;
  map.on('mousemove', ev=>{
    if(Date.now()-hoverStamp<50)return;hoverStamp=Date.now();
    const found=locate(ev.containerPoint,true),nearest=found?.event;
    if(worldOn){worldPlace=nearest||!ev.latlng?null:world.placeAt(ev.latlng);world.hover(worldPlace);}
    element.style.cursor=nearest||overlayHover||worldPlace ? 'pointer' : '';
    if(hoverTip){map.closeTooltip(hoverTip);hoverTip=null;}
    if(nearest){const identity=sourceStyle(nearest);hoverTip=L.tooltip({direction:'top',offset:[0,-10],className:'seismic-hover'})
      .setLatLng(found.latlng).setContent(`<strong>${magnitudeText(nearest)}</strong>${identity?'<br>'+safe(identity.code+' · '+identity.label):''}<br>${safe(placeLabel(nearest.place))}<br>${safe(nearest.time)}`).openOn(map);}
    else if(worldPlace&&ev.latlng)hoverTip=L.tooltip({direction:'top',offset:[0,-8],className:'seismic-hover'}).setLatLng(ev.latlng).setContent(safe(placeName(worldPlace))).openOn(map);
    else if(overlayHover&&ev.latlng)hoverTip=L.tooltip({direction:'top',offset:[0,-8],className:'seismic-hover'}).setLatLng(ev.latlng).setContent(safe(featureName(overlayHover.feature))).openOn(map);
  });
  map.on('mouseout',()=>{overlayHover=null;worldPlace=null;world?.hover(null);element.style.cursor='';if(hoverTip){map.closeTooltip(hoverTip);hoverTip=null;}});
  map.on('zoomend', labels);
  map.on('moveend',()=>uncover());
  /* The card of a record lies under what is drawn over the map, so what would cover it waits until it closes. */
  let card=null;
  function uncover() {
    const own=card?.getElement()?.querySelector('.leaflet-popup-content-wrapper')?.getBoundingClientRect();
    for(const box of element.parentElement?.querySelectorAll?.('.leaflet-control:not(.leaflet-control-attribution,.leaflet-control-scale),.north-arrow,.map-status')||[]) {
      const b=box.getBoundingClientRect();
      box.classList.toggle('is-over-card',!!own&&b.left<own.right&&b.right>own.left&&b.top<own.bottom&&b.bottom>own.top);
    }
  }
  map.on('popupclose',()=>{card=null;uncover();});
  map.on('popupopen', ({popup}) => {
    card=popup;uncover();
    const close = popup.getElement()?.querySelector('.leaflet-popup-close-button');
    if (close) {close.setAttribute('aria-label', translate('closePopup'));close.title = translate('closePopup');}
  });
  map.on('click', ev => {
    if (ev.originalEvent?.target?.closest('.leaflet-popup')) return;
    const found = locate(ev.containerPoint), nearest = found?.event, place = worldOn && ev.latlng ? world.placeAt(ev.latlng) : null;
    if (!nearest) {
      map.closePopup();
      if (place?.state) onAdmin1Select(place.state.admin1_id, place.state);
      else if (place?.country) onCountrySelect(place.country.id, {ADMIN: place.country.en, NAME_EN: place.country.en});
      return;
    }
    const e = nearest;
    select(e.id);
    const identity=sourceStyle(e);
    const content = `<strong>${safe(placeLabel(e.place))}</strong><p class="map-popup-meta">${worldOn?magnitudeText(e):`${safe(formatNumber(e.mag))} ${safe(e.magType || translate('unknownType'))}`} · ${safe(e.time)}${identity?'<br>'+safe(identity.code+' · '+identity.label):''}<br>${safe(e.id)}</p>${window.SeismicMapTools?.shakingLinks(e,getLanguage())||''}<button class="map-inspect" data-map-event="${safe(e.id)}">${safe(translate('inspectRecord'))}</button>${place?.country?` <button class="map-inspect" data-map-country="${safe(place.country.id)}">${safe(nameOf(place.country.id,place.country.en,place.country.es))}</button>`:''}`;
    L.popup({maxWidth: 290}).setLatLng(found.latlng).setContent(content).openOn(map);
  });
  element.addEventListener('click', event => {
    const place = event.target.closest('[data-map-country]');if (place) {event.stopPropagation();onCountrySelect(place.dataset.mapCountry,{NAME_EN:place.textContent});return;}
    const button = event.target.closest('[data-map-event]');if (button) {event.stopPropagation();onSelect(button.dataset.mapEvent);}
  });
  /* The outlines of the world arrive after its events, so that a country can be asked for before them. */
  function fitWorld(bounds) {
    const go=()=>{const box=bounds();if(box){map.closePopup();show(box,35,9);}return !!box;};
    if(go())return true;
    world.ready().then(()=>{if(worldOn)go();},()=>{});return false;
  }
  function reset() {map.closePopup();show(region,20);labels();}
  function fitRecords() {
    const rows = worldOn ? records : events.records || [],width=element.clientWidth,height=element.clientHeight;
    if (!rows.length || !(width>0 && height>0)) return false;
    // Fitting must use the current container after expansion/reparenting.
    settle();
    const bounds = worldOn ? world.limits() : L.latLngBounds(rows.map(eventLatLng));if(!bounds)return false;
    map.closePopup();show(bounds,30,worldOn?12:8);
    return true;
  }
  map.on('movestart zoomstart',()=>{if(!ours)framing=null;});
  reset();
  map.on('moveend', onViewChange);
  function languageChanged() {
    map.closePopup();labels();basePickerLabels();mapTools?.languageChanged();events.redraw();if(worldOn)world.paint();if(tectonicKey)tectonicKey.getContainer().innerHTML=tectonicLegendHTML();
    for (const [selector, key] of [['.leaflet-control-zoom-in', 'zoomIn'], ['.leaflet-control-zoom-out', 'zoomOut']]) {
      const button = element.querySelector(selector);if (button) {button.title = translate(key);button.setAttribute('aria-label', translate(key));}
    }
  }
  function select(id) {
    const next = worldOn ? world.choose(id) ? id : '' : (events.records || []).some(e => e.id === id) ? id : '';
    if (next !== selectedId) {selectedId = next;onHighlight(next);}
    events.redraw();
  }
  languageChanged();
  return {
    // Rows that come with the columns of a large catalogue belong to the world map. An empty selection keeps the extent.
    setRecords(rows) {
      map.closePopup();records=rows;
      if(rows.parts||worldOn&&!rows.length){setExtent('world');world.show(rows.parts||[]);}
      else {setExtent('region');events.setRecords(rows);}
      if (selectedId && !(worldOn ? world.choose(selectedId) : rows.some(e => e.id === selectedId))) select('');
    },
    highlight: select,
    focusRecord(id) {
      const event = worldOn ? world.choose(id) : (events.records || []).find(e => e.id === id);if (!event) return false;
      select(id);map.closePopup();map.setView(worldOn ? event.latlng : eventLatLng(event),Math.max(5.5,map.getZoom()),{animate:false});return true;
    },
    themeChanged() {countries.setStyle(countryStyle);admin1Layer?.setStyle(admin1Style);tectonicLayer?.setStyle(tectonicStyle);labels();events.redraw();world?.themeChanged();},
    reset, fitRecords, languageChanged, setBase, setAdmin1, clearAdmin1, setTectonics,
    setAdmin1Context({geometry,countryId}={}) {setAdmin1({geometry,countryId,contextOnly:true});},
    setDisplayMode(mode) {if(!['auto','points','density','heat'].includes(mode))throw new Error('Unknown seismic map display mode');world?.setDisplay(mode);if(!worldOn&&mode!=='heat')mode='points';if(mode!==displayMode){displayMode=mode;map.closePopup();if(hoverTip){map.closeTooltip(hoverTip);hoverTip=null;}events.redraw();}return displayMode;},
    getDisplayMode() {return displayMode;},
    setColorMode(mode) {if(!['catalogue','warm','depth'].includes(mode))throw new Error('Unknown seismic point color mode');if(mode!==colorMode){colorMode=mode;world?.setColour(mode);events.redraw();}return colorMode;},
    getColorMode() {return colorMode;},
    getDisplayEvidence() {return JSON.parse(JSON.stringify(displayEvidence));},
    setCountry(id) {selectedCountry=String(id||'');if(admin1Country&&admin1Country!==selectedCountry&&(!admin1Context||selectedCountry))clearAdmin1();countries.setStyle(countryStyle);if(worldOn&&world.country!==selectedCountry)world.setCountry(selectedCountry).catch(()=>{});},
    setState(id) {if(worldOn)world.setState(id);},
    fitCountry(id) {if(worldOn)return fitWorld(()=>world.countryBounds(id));return fitGeometry(visualBasemap.features.find(f=>countryId(f.properties)===id));},
    fitAdmin1(id) {if(worldOn)return fitWorld(()=>world.stateBounds(id));return fitGeometry(admin1Data?.features.find(f=>f.properties.admin1_id===id));},
    getOverlays() {if(worldOn)return {country:selectedCountry,admin1Country:world.country,admin1:world.state,admin1Context:false,tectonics:!!plateGeometry};return {country:selectedCountry,admin1Country,admin1:selectedAdmin1,admin1Context,tectonics:!!tectonicData};},
    getBase() {return activeBase;},
    setRegion(bounds,extent='region') {region = L.latLngBounds(bounds);setExtent(extent);},
    getExtent() {return worldOn?'world':'region';},
    getView() {const center = map.getCenter();return [center.lat, worldOn?((center.lng+180)%360+360)%360-180:center.lng, map.getZoom()];},
    setView(view) {map.closePopup();map.setView([view[0], view[1]], view[2], {animate: false});},
    resize() {
      if(!element.clientWidth || !element.clientHeight)return;
      // Leaflet must compensate the changed half-size to retain the geographic
      // center when this shared map is resized, reparented or expanded.
      const before=map.getSize(),changed=before.x!==element.clientWidth||before.y!==element.clientHeight;
      settle();
      if(worldOn){
        // The whole world has to fill a larger map. Back in the smaller one, the zoom is the one of before.
        const least=worldZoom(),zoom=map.getZoom(),go=to=>quietly(()=>map.setZoom(to,{animate:false}));map.options.minZoom=least;
        if(zoom<least){const from=raised?.to===zoom?raised.from:zoom;go(least);raised={from,to:map.getZoom()};}
        else if(raised?.to===zoom&&least<zoom){const {from}=raised;go(Math.max(least,from));raised=map.getZoom()>from?{from,to:map.getZoom()}:null;}
        map.fire?.('zoomlevelschange');
      }
      if(changed&&framing)show(...framing);
      events.redraw();if(worldOn)world.draw();
    }
  };
};
