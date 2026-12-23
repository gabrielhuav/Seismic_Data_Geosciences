'use strict';
/* The map of several catalogues on a round world: every function against a plain search, with made-up layers and with two of the packaged catalogues. */
const fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib'), assert = require('node:assert/strict');
const dist = path.join(__dirname, '../system/dist'), folder = path.join(dist, 'large-catalogues');
const S = require(path.join(folder, 'store.js')), G = require(path.join(folder, 'globe.js'));
const read = name => zlib.gunzipSync(fs.readFileSync(path.join(folder, 'data', name)));
const manifest = JSON.parse(fs.readFileSync(path.join(folder, 'data/manifest.json'), 'utf8')), world = JSON.parse(read('world.json.gz')).countries, regions = JSON.parse(read('regions.json.gz')).countries;
const pass = text => console.log('PASS ' + text), range = n => Array.from({length: n}, (_, i) => i);
let seed = 11;
const random = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;

/* ---------- positions ---------- */
for (const [longitude, x] of [[-180, 0], [180, 0], [0, 128], [90, 192], [-90, 64], [270, 64], [-540, 0]]) assert.equal(G.worldX(longitude), x, 'longitude ' + longitude);
for (const x of [0, 1.5, 128, 255.9]) assert.ok(Math.abs(G.worldX(G.longitudeAt(x + 256)) - x) < 1e-9);
assert.equal(G.worldY(0), 128); assert.equal(G.worldY(85.06), -Infinity); assert.equal(G.worldY(-89), Infinity);
pass('longitudes on a round world, and nothing beyond the edge of the map');

/* ---------- counts, circles and clicks, against a search over all the turns ---------- */
/* The image nearest to the centre of the view. */
const image = (x, {scale, left, width}) => { let best = Infinity; for (let k = -9; k <= 9; k++) { const p = x * scale - left + k * 256 * scale; if (Math.abs(p - width / 2) < Math.abs(best - width / 2)) best = p; } return best; };
function compare(layers, frame, kinds, point) {
  const {left, top, width, height, scale} = frame, grid = G.density(layers, frame, 2), wanted = new Uint32Array(grid.counts.length), cells = new Map(), radius = (k, i) => layers[k].magnitude[i] === S.NONE ? 2 : Math.min(48, 3 * 1.5 ** (layers[k].magnitude[i] / layers[k].unit));
  let inView = 0;
  const near = [], circles = [];
  layers.forEach((layer, k) => { for (const i of layer.rows) {
    const px = image(layer.x[i], frame), py = layer.y[i] * scale - top, far = Math.hypot(px - point[0], py - point[1]);
    if (px >= 0 && py >= 0 && px < width && py < height) { inView++; wanted[Math.floor((py - grid.y0) / 2) * grid.columns + Math.floor((px - grid.x0) / 2)]++; }
    if (Math.abs(G.pixelX(layer.x[i], frame) - px) > 1e-6) assert.fail('pixelX');
    const size = layer.magnitude[i] === S.NONE ? -Infinity : layer.magnitude[i] / layer.unit;
    if (far < 14) near.push({k, i, far, size});
    if (far <= radius(k, i)) circles.push({k, i, far, size});
    const cx = Math.floor(2 * (px + 24)), cy = Math.floor(2 * (py + 24));
    if (cx < 0 || cy < 0 || cx >= 2 * width + 96 || cy >= 2 * height + 96) continue;
    const spot = cy + ' ' + cx, old = cells.get(spot);
    if (!old || layer.kindOf[i] > old[2]) cells.set(spot, [k, i, layer.kindOf[i]]);
  } });
  assert.equal(grid.inView, inView); assert.deepEqual(grid.counts, wanted); assert.equal(grid.most, wanted.reduce((a, b) => Math.max(a, b), 0));
  const order = G.drawingOrder(layers, frame, 24, kinds, room);
  assert.equal(order.inView, inView); assert.equal(order.starts[kinds], order.rows.length);
  assert.deepEqual(Array.from(order.rows, value => G.layerOf(value) + ':' + G.rowOf(value)).sort(), [...cells.values()].map(([k, i]) => k + ':' + i).sort());
  for (let kind = 0; kind < kinds; kind++) assert.ok(order.rows.subarray(order.starts[kind], order.starts[kind + 1]).every(value => layers[G.layerOf(value)].kindOf[G.rowOf(value)] === kind));
  const found = G.pick(layers, frame, ...point, 14, radius);
  if (circles.length) { const top = Math.max(...circles.map(item => item.size)); assert.ok(circles.some(item => item.k === found.layer && item.i === found.row && item.size === top), 'the largest circle'); }
  else if (near.length) { const least = Math.min(...near.map(item => item.far)), best = near.find(item => item.k === found.layer && item.i === found.row); assert.ok(best && best.far - least < 1e-6, 'the nearest event'); }
  else assert.equal(found, null);
}
const room = {}, made = range(3).map(() => {
  const n = 600, x = new Float32Array(n).map(() => random() * 256), y = new Float32Array(n).map((_, i) => i % 97 ? random() * 256 : Infinity);
  return {x, y, rows: Uint32Array.from(range(n).filter(() => random() > .2)), kindOf: new Uint16Array(n).map(() => random() * 50 | 0), magnitude: new Int32Array(n).map((_, i) => i % 31 ? random() * 60 | 0 : S.NONE), unit: 10};
});
for (let n = 0; n < 300; n++) {
  const width = 200 + (random() * 900 | 0), height = 200 + (random() * 500 | 0), scale = 2 ** (random() * 6), left = Math.round((random() - .5) * 6 * 256 * scale), top = Math.round(random() * 256 * scale - height / 2);
  compare(made, {scale, left, top, width, height}, 50, [width * random(), height * random()]);
}
const files = ['scsn-hs2011', 'geonet-nz'].map(key => { const catalogue = manifest.catalogues.find(item => item.key === key); return {catalogue, data: S.decode(read(catalogue.files.columns.path), catalogue)}; });
const layers = files.map(({catalogue, data}) => ({rows: Uint32Array.from(range(catalogue.events)), x: G.turned(data.x), y: data.y, magnitude: data.magnitude, unit: catalogue.magnitude_scale,
  kindOf: Uint16Array.from(data.magnitude, m => m === S.NONE ? 0 : 1 + Math.max(0, Math.min(98, Math.floor(m / catalogue.magnitude_scale * 10 + 10))))}));
for (const {data, catalogue} of files) for (const i of range(200)) assert.ok(Math.abs(G.turned(data.x)[i] - G.worldX(data.longitude[i] / catalogue.position_scale)) < 1e-4);
for (const [longitude, latitude, zoom] of [[-117, 34, 6], [174, -41, 5.3], [-150, 0, 1.7]]) {
  const scale = 2 ** zoom, frame = {scale, left: Math.round((longitude + 180) * 256 / 360 * scale) - 400, top: Math.round(S.worldY(latitude) * scale) - 250, width: 800, height: 500};
  compare(layers, frame, 100, [410, 260]);
}
/* With one catalogue the functions agree with those of its own page. */
{
  const {data} = files[0], scale = 2 ** 7.1, frame = {scale, left: Math.round(S.worldX(-117, -360) * scale - 500), top: Math.round(S.worldY(34) * scale - 300), width: 1000, height: 600};
  assert.deepEqual(G.density([layers[0]], frame, 2), S.density(layers[0].rows, data, frame, 2));
  const [one, other] = [G.drawingOrder([layers[0]], frame, 26, 100), S.drawingOrder(layers[0].rows, data, frame, 26, layers[0].kindOf, 100)];
  assert.deepEqual([one.rows, one.starts, one.inView], [other.rows, other.starts, other.inView]);
}
pass('density, order of the circles and event under the pointer equal to a plain search in 303 views, with the world narrower and wider than the view');

/* ---------- symbols ---------- */
{
  const {inner, outer} = G.stamp(null, 6, 2), all = [...inner, ...outer];
  assert.equal(all.length, range(13).flatMap(y => range(13).filter(x => (x - 6) ** 2 + (y - 6) ** 2 <= 36)).length); assert.ok(inner.every(([x, y]) => x * x + y * y <= 16) && outer.every(([x, y]) => x * x + y * y > 16));
  const square = G.stamp([[-1, -1], [1, -1], [1, 1], [-1, 1]], 4.5, 0);
  assert.equal(square.inner.length, 81); assert.equal(square.outer.length, 0);
  assert.deepEqual(G.stamp([[0, -1], [1, 0], [0, 1], [-1, 0]], .4, 0).inner.length, 1, 'no symbol disappears');
}
pass('the pixels of a circle and of other shapes');

/* ---------- the smallest box ---------- */
const degrees = ([a, , b]) => [a, b].map(x => x * 360 / 256 - 180);
const boxed = list => G.limits([{rows: Uint32Array.from(range(list.length)), x: Float32Array.from(list, ([longitude]) => G.worldX(longitude)), y: Float32Array.from(list, ([, latitude]) => G.worldY(latitude))}]);
assert.deepEqual(degrees(boxed([[170, 0], [-170, 10]])).map(Math.round), [170, 190], 'across the antimeridian');
assert.deepEqual(degrees(boxed([[-120, 0], [-60, 10], [10, 5]])).map(Math.round), [-120, 10]);
assert.deepEqual(degrees(boxed([[12, 40], [12, 41]])).map(Math.round), [12, 12]);
assert.equal(boxed([[12, 86], [12, -88]]), null); assert.equal(boxed([]), null);
for (let n = 0; n < 200; n++) {
  const list = range(1 + (random() * 12 | 0)).map(() => [random() * 360 - 180, random() * 160 - 80]), [left, top, right, bottom] = boxed(list), xs = list.map(([longitude]) => G.worldX(longitude)).sort((a, b) => a - b);
  const gap = Math.max(...xs.map((x, k) => (k + 1 < xs.length ? xs[k + 1] : xs[0] + 256) - x));
  assert.ok(right - left <= 256 - gap + 1, 'no box is narrower by more than one unit');
  for (const [longitude, latitude] of list) { const x = G.worldX(longitude), y = G.worldY(latitude); assert.ok([0, 256, 512].some(shift => x + shift >= left - 1e-3 && x + shift <= right + 1e-3)); assert.ok(y >= top - 1e-3 && y <= bottom + 1e-3); }
}
assert.deepEqual(degrees(G.limits([layers[1]])).map(value => Number(value.toFixed(1))), [163.8, 183]);
pass('the smallest box of a selection, also across the antimeridian');

/* ---------- outlines ---------- */
const shapes = regions.map(country => world[country.outline].rings.map(G.shape));
/* The published outlines never cross 180°, so that a flat test in degrees is exact. */
const inside = (rings, longitude, latitude) => { let odd = false; for (const ring of rings) for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const [ax, ay] = ring[i], [bx, by] = ring[j]; if (ay > latitude !== by > latitude && longitude < (bx - ax) * (latitude - ay) / (by - ay) + ax) odd = !odd; } return odd; };
let compared = 0;
for (let latitude = -83; latitude < 84; latitude += 4.1) for (let longitude = -179.2; longitude < 180; longitude += 4.3) {
  const expected = regions.findIndex(country => inside(world[country.outline].rings, longitude, latitude)), found = G.areaAt(shapes, G.worldX(longitude) + 256 * (compared % 3 - 1), G.worldY(latitude));
  compared++;
  if (expected !== found) assert.fail([longitude, latitude, regions[expected]?.en, regions[found]?.en].join(' '));
}
const named = (longitude, latitude) => regions[G.areaAt(shapes, G.worldX(longitude), G.worldY(latitude))]?.id;
assert.deepEqual([named(-100, 60), named(-102, 23), named(-98, 39), named(172, -43), named(178, 68), named(-172, 66), named(-130, 40)], ['CAN', 'MEX', 'USA', 'NZL', 'RUS', 'RUS', undefined]);
pass(`the country under ${compared} points equal to a plain test of its polygons`);

const box = id => { const k = regions.findIndex(country => country.id === id), [left, top, right, bottom] = G.boxOf(shapes[k]); return [left * 360 / 256 - 180, right * 360 / 256 - 180, top, bottom]; };
const wide = id => { const [left, right] = box(id); return Math.round(right - left); };
assert.ok(wide('USA') < 130 && wide('USA') > 100, 'the United States with Alaska and Hawaii'); assert.ok(wide('NE_france') < 20, 'France in Europe'); assert.ok(wide('RUS') < 190, 'Russia in one piece');
assert.ok(box('NZL')[0] > 150 && box('NZL')[1] < 200, 'New Zealand across the antimeridian'); assert.ok(wide('MEX') < 35);
for (const [k, country] of regions.entries()) { const [left, top, right, bottom] = G.boxOf(shapes[k]); assert.ok(right > left && bottom > top && right - left <= 256, country.en); }
pass('the view of each of the ' + regions.length + ' countries');

/* Every turn of the world in view is drawn, and the straight closing lines of the source are not. */
const drawn = [], canvas = {moveTo(x, y) { drawn.push([x, y]); }, lineTo(x, y) { drawn.push([x, y]); }};
G.trace(canvas, [G.shape([[0, 0], [10, 0], [10, 10]])], {scale: 1, left: -256, top: 0, width: 700, height: 256});
assert.equal(drawn.length, 9); assert.deepEqual([...new Set(drawn.map(([x]) => Math.round(x)))].sort((a, b) => a - b), [128, 135, 384, 391, 640, 647]);
drawn.length = 0;
G.trace(canvas, [G.shape([[0, 0], [10, 0], [10, 10]])], {scale: 4, left: 0, top: 0, width: 400, height: 300});
assert.equal(drawn.length, 0, 'nothing out of view');
const cut = G.linesOf([[[170, 10], [180, 10], [180, 20], [170, 20], [170, 10]]]);
assert.deepEqual(cut.map(line => line.xy.length / 2), [2, 3]);
pass('outlines in every turn of the world in view');
