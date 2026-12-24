'use strict';
/* The map of the large catalogues, without a browser: what it says that is in view against a plain count, the change from symbols to density, the record under the pointer, its texts and the world on both sides of the antimeridian. */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), zlib = require('node:zlib');
const site = path.join(__dirname, '../system/dist'), folder = site + '/large-catalogues', manifest = JSON.parse(fs.readFileSync(folder + '/data/manifest.json', 'utf8')), pass = text => console.log('PASS ' + text);
const unpack = file => new Uint8Array(zlib.gunzipSync(fs.readFileSync(folder + '/data/' + file.path))), json = file => JSON.parse(Buffer.from(unpack(file)).toString());

/* ---------- a page with only what the map asks of it ---------- */
const drawn = [], filled = new Set();
globalThis.window = globalThis;
const pen = () => new Proxy({}, {get: (own, name) => name in own ? own[name] : name === 'measureText' ? text => ({width: 6 * text.length}) : (...values) => { if (name === 'fillText') drawn.push(values[0]); if (name === 'fill') filled.add(own.fillStyle); }, set: (own, name, value) => { own[name] = value; return true; }});
globalThis.document = {createElement() { const context = pen(); return {style: {}, setAttribute() {}, getContext: () => context, width: 0, height: 0}; }};
globalThis.ImageData = class { constructor(a, b, c) { [this.data, this.width, this.height] = typeof a === 'number' ? [new Uint8ClampedArray(4 * a * b), a, b] : [a, b, c]; } };
globalThis.devicePixelRatio = 1;
globalThis.requestAnimationFrame = () => 0;
globalThis.L = {DomUtil: {setPosition() {}, setTransform() {}}, latLngBounds: (a, b) => ({a, b})};
const S = globalThis.LargeCatalogueStore = require(folder + '/store.js'), G = globalThis.SeismicGlobe = require(folder + '/globe.js'), R = require(folder + '/rows.js');
const page = {window: {}};
vm.runInNewContext(fs.readFileSync(site + '/map.js', 'utf8'), page);
globalThis.SeismicMapHeat = page.window.SeismicMapHeat;
require(folder + '/world-map.js');
const W = globalThis.SeismicWorldMap, size = {x: 900, y: 540}, at = {zoom: 2, left: 0, top: 0}, words = {language: 'en'};
const latitude = y => 90 - 360 / Math.PI * Math.atan(Math.exp((y / 256 - .5) * 2 * Math.PI));
const map = {on() { return map; }, getSize: () => size, getZoom: () => at.zoom, getPixelBounds: () => ({min: {x: at.left, y: at.top}}), containerPointToLayerPoint: point => point, getCenter: () => ({lat: latitude((at.top + size.y / 2) / 2 ** at.zoom), lng: 0}),
  unproject: ([x, y], zoom) => ({lat: latitude(y / 2 ** zoom), lng: x / 2 ** zoom * 360 / 256 - 180}), containerPointToLatLng: ([x, y]) => ({x, y}), getBounds: () => ({getSouth: () => latitude((at.top + size.y) / 2 ** at.zoom), getNorth: () => latitude(at.top / 2 ** at.zoom)})};
const colours = {'--map-density': '#63af9e,#168a77,#036152,#003a30,#001914', '--map-depth': '#e38f23,#db6400,#cc3b26,#ac1948,#790f5b,#3d0f59'}, shapes = {square: [[-1, -1], [1, -1], [1, 1], [-1, 1]]}, own = {'comcat-global': '#0d7faf', 'geonet-nz': '#db2430', 'usgs-na-2020-2025': '#2563eb'};
const outlines = {regions: async () => json(manifest.regions), world: async () => json(manifest.world).countries, states: async id => json((json(manifest.regions)).countries.find(item => item.id === id).states)};
let answer = null, key = '';   // the key of the map comes only when it changes
const world = W.create({map, files: outlines, panes: {ground: {append() {}}, events: {append() {}}, top: {append() {}}}, styleOf: id => ({color: own[id], shape: id.startsWith('usgs') ? 'square' : 'circle', id}), shapes, tone: colour => colour, colour: name => colours[name] || '#123456', getLanguage: () => words.language, onDraw: value => { answer = value; key = value.key ?? key; }});

/* Records whose centre is in the window, or at most `margin` pixels outside it, one by one. The map repeats the world. */
function visible(layers, margin = 0) {
  const scale = 2 ** at.zoom, turn = 256 * scale;
  let inside = 0;
  for (const {rows, x, y} of layers) for (const i of rows) {
    const py = y[i] * scale - at.top;
    if (!(py >= -margin && py < size.y + margin)) continue;
    let px = x[i] * scale - at.left + margin; px -= Math.floor(px / turn) * turn;
    if (px < size.x + 2 * margin) inside++;
  }
  return inside;
}
let seed = 11;
const random = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;

(async () => {
  const regions = json(manifest.regions), open = key => { const entry = manifest.catalogues.find(item => item.key === key); return R.open(entry, manifest, Object.fromEntries(Object.entries(entry.files).map(([name, file]) => [name, unpack(file)])), regions); };
  const comcat = open('comcat-global'), zealand = open('geonet-nz'), catalog = JSON.parse(fs.readFileSync(site + '/data/catalogs.json', 'utf8')).catalogs.find(item => item.id === 'usgs-na-2020-2025'), older = JSON.parse(fs.readFileSync(site + '/' + catalog.events_url, 'utf8')), rows = older.rows.map(row => Object.fromEntries(older.fields.map((name, k) => [name, row[k]])));
  const all = pack => ({pack, index: new Uint32Array(pack.entry.events).map((_, i) => i)}), few = (pack, wanted) => ({pack, index: all(pack).index.filter(wanted)});
  const strong = few(comcat, i => comcat.magnitude[i] >= 6 * comcat.entry.magnitude_scale), parts = [strong, few(zealand, i => zealand.magnitude[i] >= 5 * zealand.entry.magnitude_scale), {catalog, rows}];
  world.show(parts); await world.ready();
  const layers = W.layersOf(parts), total = layers.reduce((sum, layer) => sum + layer.rows.length, 0);
  assert.equal(total, strong.index.length + parts[1].index.length + rows.length);
  const windows = [[1, 0, 0], [2, 300, 200], ...Array.from({length: 18}, () => { const zoom = 2 + Math.floor(random() * 7), full = 256 * 2 ** zoom; return [zoom, Math.round(random() * 2 * full - full / 2), Math.round(random() * Math.max(1, full - size.y))]; })];
  for (const display of ['auto', 'points', 'density', 'heat']) {
    world.setDisplay(display);
    for (const [zoom, left, top] of windows) {
      Object.assign(at, {zoom, left, top}); world.draw();
      const expected = visible(layers), {evidence} = answer, name = [display, zoom, left, top].join(' ');
      assert.ok(Math.abs(evidence.visible_rows - expected) <= Math.max(1, expected * .002), `${name}: ${evidence.visible_rows} and ${expected}`);
      assert.equal(evidence.selected_rows, total, name);
      assert.equal(evidence.mode, display === 'auto' ? expected > 20000 ? 'density' : 'points' : display, name);
      if (evidence.mode === 'points') { const most = visible(layers, 27); assert.ok(evidence.drawn_symbols <= most && (most < 100 || evidence.drawn_symbols > .2 * most), `${name}: ${evidence.drawn_symbols} symbols of ${most}`); }
    }
  }
  pass('the records in view are those of a plain count, in every display, zoom and turn of the world');

  Object.assign(at, {zoom: 1, left: 0, top: 0}); world.setDisplay('auto'); world.show([all(comcat)]); world.draw();
  assert.deepEqual([answer.evidence.mode, answer.evidence.selected_rows, answer.evidence.color_encoding], ['density', 488813, 'records_per_screen_cell']); assert.ok(key.includes('world-map-ramp'));
  world.show(parts); world.setDisplay('points'); filled.clear(); world.draw(); for (const [id, colour] of Object.entries(own)) assert.ok(filled.has(colour), id); Object.assign(at, {zoom: 5, left: 256 * 32 * 141.5 / 360 + 256 * 16 - 450, top: 0}); at.top = S.worldY(38.3) * 32 - 270; world.draw();
  const tohoku = world.choose(comcat.events[strong.index[strong.index.findIndex(i => comcat.magnitude[i] === 91000)]].id), near = world.nearest({x: tohoku.latlng.x, y: tohoku.latlng.y});
  assert.equal(tohoku.event.mag, 9.1); assert.equal(near.event.mag, 9.1); assert.equal(world.nearest({x: 5, y: 5}, true)?.event.mag !== 9.1, true);
  /* After a movement of the map the pointer finds the symbols of the new drawing. */
  const places = [[5, 141.5, 38.3], [5, -178.5, -20], [5, 172.5, -41.5], [6, -72, -33]];
  let found = 0;
  const before = {...at};
  for (const [zoom, lng, lat] of places) {
    const scale = 2 ** zoom; Object.assign(at, {zoom, left: 256 * scale * (lng + 180) / 360 - 450, top: S.worldY(lat) * scale - 270}); world.draw();
    for (let k = 0; k < 40; k++) { const point = {x: 100 + 700 * random(), y: 100 + 340 * random()}, moving = world.nearest(point, true); if (!moving) continue; found++; assert.ok(Math.hypot(moving.latlng.x - point.x, moving.latlng.y - point.y) < 40, `${zoom} ${lng} ${lat}`); }
    const sure = layers.flatMap((layer, k) => [...layer.rows].slice(0, 4000).map(row => ({layer: k, row, x: layer.x[row] * scale - at.left, y: layer.y[row] * scale - at.top}))).filter(p => p.x > 20 && p.x < 880 && p.y > 20 && p.y < 520).slice(0, 30);
    assert.ok(sure.length > 3); for (const p of sure) assert.ok(world.nearest(p, true), `a symbol at ${Math.round(p.x)}, ${Math.round(p.y)} of ${lng}, ${lat}`);
  }
  assert.ok(found > 10); Object.assign(at, before); world.draw();
  pass('density above 20,000 records in view, a colour for each catalogue, and the record under the pointer, also after a movement');

  drawn.length = 0; world.draw(); assert.ok(drawn.includes('Japan')); words.language = 'es'; drawn.length = 0; world.draw(); assert.ok(drawn.includes('Japón')); assert.ok(key.includes('registros a la vista'));
  await world.setCountry('JPN'); assert.equal(world.placeAt({lat: 35.69, lng: 139.69}).country.id, 'JPN'); assert.equal(world.placeAt({lat: 35.69, lng: 139.69}).state.label_en, 'Tokyo'); assert.equal(world.placeAt({lat: 0, lng: -30}), null); assert.ok(world.countryBounds('JPN')); assert.equal(world.countryBounds('nowhere'), null);
  assert.deepEqual(Object.keys(W.COPY.en).sort(), Object.keys(W.COPY.es).sort()); for (const [name, value] of Object.entries(W.COPY.en)) assert.deepEqual(value.match(/\{\w+\}/g)?.sort(), W.COPY.es[name].match(/\{\w+\}/g)?.sort(), name);
  world.hide(); assert.equal(world.active, false); assert.equal(world.nearest({x: 400, y: 200}), null);
  pass('names of the countries in both languages, the place of a point and the texts');
})().catch(error => { console.error(error); process.exitCode = 1; });
