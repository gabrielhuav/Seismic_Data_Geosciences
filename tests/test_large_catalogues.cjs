'use strict';
/* The workspace "Large catalogues" with its published data: every fast function is compared with a plain one written here. */
const assert = require('node:assert/strict'), crypto = require('node:crypto'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), zlib = require('node:zlib');
const dist = path.join(__dirname, '../system/dist'), folder = path.join(dist, 'large-catalogues');
const S = require('../system/dist/large-catalogues/store.js'), F = require('../system/dist/large-catalogues/files.js'), read = name => fs.readFileSync(path.join(folder, name));
const manifest = JSON.parse(read('data/manifest.json')), bases = ['local', 'osm'], DAY = 86400000;
const pass = text => console.log('PASS ' + text);

/* The same "random" numbers in every run. */
let seed = 20261222;
const random = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 2147483648 * n); };
const range = n => Array.from({length: n}, (_, k) => k);
const isoDay = ms => new Date(ms).toISOString().slice(0, 10);

/* ---------- decoding, on four events written by hand, the last two beyond the ends of the map ---------- */
{
  const planes = numbers => [0, 8, 16, 24].flatMap(shift => numbers.map(value => value >> shift & 255));
  const catalogue = {events: 4, first_ms: Date.UTC(2000, 0, 1), position_scale: 1e5, magnitude_scale: 100, wrap: 0, magnitude: [-0.5, -0.5], depth_km: [-1.25, 70], fields: [{}, {}]};
  const data = S.decode(Uint8Array.from([...planes([0, 86400001, 0, 5]), ...planes([-4150000, 3500000, 8505060, -8600000]), ...planes([17425000, -17950000, 0, 0]), ...planes([-1250, 70000, 0, 0]), ...planes([-50, S.NONE, -50, -50]), 1, 0, 0, 0, 0, 2, 0, 0]), catalogue);
  assert.deepEqual(Array.from(data.time, isoDay), ['2000-01-01', '2000-01-02', '2000-01-02', '2000-01-02']);
  assert.deepEqual([data.latitude, data.longitude, data.depth, data.magnitude, ...data.codes].map(list => Array.from(list)), [[-4150000, 3500000, 8505060, -8600000], [17425000, -17950000, 0, 0], [-1250, 70000, 0, 0], [-50, S.NONE, -50, -50], [1, 0, 0, 0], [0, 2, 0, 0]]);
  assert.ok(Math.abs(data.x[1] - (180.5 + 180) * 256 / 360) < 1e-4, 'a longitude below the wrap is drawn 360 degrees to the east');
  assert.deepEqual([Math.abs(data.y[1] - S.worldY(35)) < 1e-4, data.y[2], data.y[3]], [true, -Infinity, Infinity], 'the map ends at 85.05 degrees');
  assert.equal(data.codes[0].buffer.byteLength, 4, 'the rest of the file does not stay in memory');
  assert.equal(S.worldY(0), 128); assert.ok(Math.abs(S.worldY(85.0511287798)) < 1e-6);
  pass('decoding of times, negative numbers, codes and positions across the antimeridian');
}

/* ---------- the published catalogues ---------- */
assert.equal(manifest.schema, 'large-catalogues/2');
assert.deepEqual(manifest.catalogues.map(catalogue => catalogue.key), ['comcat-global', 'scsn-hs2011', 'scsn-gc2025', 'scedc-qtm', 'geonet-nz']);
const files = manifest.catalogues.map(catalogue => {
  const packed = read('data/' + catalogue.files.columns.path);
  assert.equal(crypto.createHash('sha256').update(packed).digest('hex'), catalogue.files.columns.sha256, catalogue.key);
  return {catalogue, data: S.decode(new Uint8Array(zlib.gunzipSync(packed)), catalogue), ids: zlib.gunzipSync(read('data/' + catalogue.files.ids.path)).toString().split('\n')};
});
const exampleView = (catalogue, example) => ({...S.initial(catalogue), from: example.from, to: example.to, area: example.box, mmin: example.magnitude, unknown: false});

for (const {catalogue, data, ids} of files) {
  const n = catalogue.events, all = {...S.initial(catalogue), shown: catalogue.fields.map(field => field.values.map(() => true))}, usual = S.select(data, catalogue, S.initial(catalogue));
  assert.equal(ids.length, n + 1); assert.equal(data.time[n - 1], catalogue.last_ms); assert.equal(S.select(data, catalogue, all).length, n);
  catalogue.fields.forEach((field, k) => field.values.forEach((value, i) => {
    const shown = all.shown.map((list, j) => list.map((_, at) => j !== k || at === i));
    assert.equal(S.select(data, catalogue, {...all, shown}).length, value.events, `${catalogue.key} ${field.name} ${value.code}`);
  }));
  assert.equal(n - S.select(data, catalogue, {...all, unknown: false}).length, catalogue.without_magnitude);
  assert.equal(data.whole.magnitude.reduce((a, b) => a + b) + catalogue.without_magnitude, n); assert.equal(data.whole.depth.reduce((a, b) => a + b), n);
  /* A limit includes its own value: an event that is alone in its area, and magnitudes that are not exact in binary. */
  for (const i of [0, 1234, n - 1]) { const [latitude, longitude] = [data.latitude[i], data.longitude[i]].map(value => value / catalogue.position_scale); assert.ok(S.select(data, catalogue, {...all, area: [latitude, longitude, latitude, longitude]}).includes(i)); }
  for (const mmin of [1.1, 2.3, 4.1, 4.4, 5.1, 8.2]) assert.equal(S.select(data, catalogue, {...all, mmin, unknown: false}).length, data.magnitude.reduce((count, m) => count + (m >= Math.round(mmin * catalogue.magnitude_scale)), 0), 'M ' + mmin);
  for (const example of catalogue.examples) {
    const rows = S.select(data, catalogue, exampleView(catalogue, example)), [top] = S.largest(rows, data.magnitude, 1);
    assert.equal(rows.length, example.events, `${catalogue.key} ${example.name.en}`);
    assert.equal(ids[top], example.id); assert.equal(data.magnitude[top] / catalogue.magnitude_scale, example.largest);
  }
  assert.deepEqual(S.largest(usual, data.magnitude, 10), Array.from(usual).sort((a, b) => data.magnitude[b] - data.magnitude[a] || a - b).slice(0, 10));
  const [x0, y0, x1, y1] = S.limits(usual, data), [south, west, north, east] = catalogue.box;
  assert.ok(x0 >= S.worldX(west, -360) - 1e-3 && x1 <= S.worldX(east, -360) + 1e-3 && y0 >= S.worldY(north) - 1e-3 && y1 <= S.worldY(south) + 1e-3, catalogue.key + ' box');
}
pass(`${files.length} catalogues: values of every field, events without magnitude, ${files.reduce((sum, {catalogue}) => sum + catalogue.examples.length, 0)} known sequences with their largest event, and the box`);

/* ---------- filters ---------- */
/* The meaning of each filter, event by event and in the units of the provider. */
function filtered(data, catalogue, view) {
  const {position_scale: p, magnitude_scale: s} = catalogue, inside = (value, low, high) => (low === null || value >= low) && (high === null || value <= high), rows = [];
  const [from, to] = [view.from, view.to].map(day => day ? Date.parse(day) / DAY : null), [south, west, north, east] = view.area || [-90, -180, 90, 180];
  for (let i = 0; i < catalogue.events; i++) {
    const longitude = data.longitude[i] / p;
    if (!inside(Math.floor(data.time[i] / DAY), from, to)) continue;
    if (data.magnitude[i] === S.NONE ? !view.unknown : !inside(data.magnitude[i] / s, view.mmin, view.mmax)) continue;
    if (!inside(data.depth[i] / 1000, view.dmin, view.dmax) || !inside(data.latitude[i] / p, south, north)) continue;
    if (west < east ? !inside(longitude, west, east) : longitude < west && longitude > east) continue;
    if (view.shown.every((list, k) => list[data.codes[k][i]])) rows.push(i);
  }
  return rows;
}
const views = [];
for (const {catalogue, data} of files) for (let k = 0; k < 4; k++) {
  /* The limits are values of events of the catalogue, so that the edges of the ranges are tried too. */
  const sorted = (list, scale) => range(2).map(() => { let i; do i = random(catalogue.events); while (list[i] === S.NONE); return list[i] / scale; }).sort((a, b) => a - b);
  const [mmin, mmax] = sorted(data.magnitude, catalogue.magnitude_scale), [dmin, dmax] = sorted(data.depth, 1000), [from, to] = sorted(data.time, 1).map(isoDay);
  const [south, north] = sorted(data.latitude, catalogue.position_scale), [west, east] = sorted(data.longitude, catalogue.position_scale);
  const view = {...S.initial(catalogue), from, to, mmin, mmax: k % 2 ? mmax : null, unknown: k > 1, dmin: k % 2 ? null : dmin, dmax, area: k ? [south, k === 3 ? east : west, north, k === 3 ? west : east] : null,
    shown: catalogue.fields.map(field => field.values.map(() => random(4) > 0))};
  if (S.problems(view).length) continue;
  assert.deepEqual(Array.from(S.select(data, catalogue, view)), filtered(data, catalogue, view), JSON.stringify(view));
  views.push([catalogue, view]);
}
assert.ok(views.length >= 15);
const pacific = {...S.initial(manifest.catalogues[0]), area: [-42.261, 161.571, 4.709, -155.571]};
assert.equal(S.select(files[0].data, files[0].catalogue, pacific).length, filtered(files[0].data, files[0].catalogue, pacific).length);
const none = {from: '', to: '', mmin: null, mmax: null, dmin: null, dmax: null, area: null}, zeros = [0, 0, 0, 0];
const midnight = {time: [DAY - 1, DAY, 2 * DAY - 1, 2 * DAY], latitude: zeros, longitude: zeros, depth: zeros, magnitude: zeros, codes: [zeros, zeros]};
assert.deepEqual(Array.from(S.select(midnight, {position_scale: 1, magnitude_scale: 1}, {...none, from: '1970-01-02', to: '1970-01-02', shown: [[true], [true]]})), [1, 2], 'a day goes from its first to its last millisecond');
assert.deepEqual(S.problems({...none, from: '2020-01-02', to: '2020-01-01', mmin: 3, mmax: 2, dmin: 9, dmax: 1, area: [10, 0, 5, 20]}), ['period', 'magnitude', 'depth', 'area']);
assert.deepEqual(S.problems({...none, from: '2020-01-01', to: '2020-01-01', mmin: 3, mmax: 3, dmin: 0, dmax: 0, area: [-90, 170, 90, -170]}), []);
for (const area of [[-91, 0, 0, 1], [0, 0, 91, 1], [0, -181, 1, 0], [0, 0, 1, 181], [0, 5, 1, 5], [5, 0, 5, 1]]) assert.deepEqual(S.problems({...none, area}), ['area']);
const world = manifest.catalogues[0], last = {from: '2025-12-31', to: '1980-01-01', mmin: 9.1, mmax: 3.38, dmin: 735.8, dmax: -3.29}, beyond = {from: '2026-01-01', to: '1979-12-31', mmin: 9.2, mmax: 3.3, dmin: 736, dmax: -3.3};
assert.deepEqual(S.outside(last, world), []); assert.deepEqual(S.outside(beyond, world), Object.keys(beyond)); assert.deepEqual(S.outside(none, world), []);
pass(`${views.length} random selections and one across the antimeridian equal to the filters applied event by event; impossible ranges and limits outside the catalogue named`);

/* ---------- charts ---------- */
const DIGIT = 6.5;   // width in pixels of a digit below a chart
for (const {catalogue, data} of files) {
  const rows = S.select(data, catalogue, S.initial(catalogue)), whole = S.period(S.initial(catalogue), catalogue), [day] = whole;
  assert.ok(day <= data.time[0] && data.time[0] < day + DAY && whole[1] - DAY <= catalogue.last_ms && catalogue.last_ms < whole[1]);
  assert.ok(S.timeTicks(whole, (262 - 66) / 72).length > 1, catalogue.key + ' has dates on the narrowest phone');
  for (const [from, end] of [whole, ...[1, 2, 10, 60, 250, 1500, 3000].map(days => [day + 100 * DAY, day + (100 + days) * DAY])]) {
    const {edges, full, step} = S.timeEdges([from, end]);
    assert.equal(edges[0], from); assert.equal(edges.at(-1), end); assert.ok(edges.length <= 262 && edges.every((edge, k) => !k || edge > edges[k - 1]), step);
    assert.deepEqual(full.slice(1, -1), edges.slice(1, -1)); assert.ok(full[0] <= from && end <= full.at(-1));
    for (const room of [2.7, 3.3, 5, 10, 16]) {
      const ticks = S.timeTicks([from, end], room);
      assert.ok(ticks.length > 1);
      ticks.forEach(([at, text], k) => {
        assert.ok(from <= at && at <= end && new Date(at).toISOString().replace('T', ' ').includes(text));
        if (k) assert.ok((at - ticks[k - 1][0]) / (end - from) * room * 72 > DIGIT * text.length, `${text} runs into the date before it`);
      });
    }
    if (['month', 'quarter', 'year'].includes(step)) assert.ok(edges.slice(1, -1).every(edge => isoDay(edge).endsWith(step === 'year' ? '-01-01' : '-01') && edge % DAY === 0));
    const counts = S.countAllTimes(data.time, edges);
    for (const k of [0, random(counts.length), counts.length - 1]) assert.equal(counts[k], data.time.reduce((n, time) => n + (time >= edges[k] && time < edges[k + 1]), 0));
    const some = rows.filter(i => data.time[i] >= from && data.time[i] < end), chosen = S.countTimes(some, data.time, edges);
    assert.equal(chosen.reduce((a, b) => a + b), some.length); assert.ok(chosen.every((count, k) => count <= counts[k]));
  }
  assert.deepEqual([S.magnitudeBins(catalogue).width / catalogue.magnitude_scale, S.depthBins(catalogue).width], [.1, ['comcat-global', 'geonet-nz'].includes(catalogue.key) ? 10000 : 1000]);
  for (const [name, low, high, bins, scale, unit] of [['magnitude', 'mmin', 'mmax', S.magnitudeBins(catalogue), catalogue.magnitude_scale, catalogue.magnitude_scale / 10], ['depth', 'dmin', 'dmax', S.depthBins(catalogue), 1000, 1000]]) {
    const counts = S.countValues(rows, data[name], bins), edges = range(bins.bars + 1).map(k => (bins.first + k * bins.width) / scale), step = bins.width / scale * 10, all = edges.filter(value => value % step === 0);
    assert.deepEqual(S.barLimits(bins, scale, 0, bins.bars - 1), [null, null], 'the whole chart is no filter');
    /* The bars take at least 115 pixels, in a window of 1001. */
    assert.deepEqual(S.valueTicks(edges, step, 1200), all);
    for (let width = 110; width < 1200; width += 5) {
      const ticks = S.valueTicks(edges, step, width);
      assert.ok(ticks.length > 1 && ticks.every(value => all.includes(value)));
      ticks.forEach((value, k) => { if (k) assert.ok((value - ticks[k - 1]) * width / (edges.at(-1) - edges[0]) > DIGIT * String(value).length + 4, `${catalogue.key}: ${value} runs into the number before it in ${width} pixels`); });
    }
    for (let k = 0; k < 6; k++) {
      const [a, b] = [random(bins.bars), k ? random(bins.bars) : bins.bars - 1].sort((p, q) => p - q), [from, to] = S.barLimits(bins, scale, a, b);
      const taken = S.select(data, catalogue, {...S.initial(catalogue), [low]: from, [high]: to, unknown: name === 'depth'});
      assert.equal(taken.length, counts.subarray(a, b + 1).reduce((sum, count) => sum + count, 0), `${catalogue.key} ${name} ${from} ${to}`);
      if (to !== null) assert.deepEqual(S.upTo(to, scale, unit), ['<', (bins.first + (b + 1) * bins.width) / scale]);
    }
  }
}
assert.deepEqual([S.upTo(5, 100, 10), S.upTo(6.25, 100, 10)], [['≤', 5], ['≤', 6.25]], 'a typed limit is written as it is');
assert.deepEqual([1, 10, 200, 2000].map(days => S.timeTicks([Date.UTC(2019, 6, 4), Date.UTC(2019, 6, 4) + days * DAY], 5)[1][1]), ['07-04 06:00', '2019-07-06', '2020-01', '2022'], 'a date as long as its step needs');
const start = Date.UTC(2010, 0, 1), length = (list, k) => (list.at(k) - list.at(k - 1)) / DAY, three = S.timeEdges([start, Date.UTC(2013, 0, 1)]);
assert.deepEqual([three.step, length(three.edges, -1), length(three.full, -1)], ['week', 4, 7]);
assert.deepEqual([1, 3, 30, 200, 1000, 3000, 10000, 40000].map(days => S.timeEdges([start, start + days * DAY]).step), ['minutes', 'hour', 'hours', 'day', 'week', 'month', 'quarter', 'year']);
assert.deepEqual(Array.from(S.countTimes([0, 1], [start, start + DAY], [start, start + DAY, start + 2 * DAY])), [1, 1], 'an event on an edge belongs to the bar that starts there');
const kilometres = {first: 0, width: 10000};
const deepest = (at, count) => S.depthLimits(Uint32Array.from(range(12), k => k === at ? count : k ? 0 : 100 - count), kilometres)[4];
assert.deepEqual([deepest(2, 90), deepest(3, 5), deepest(3, 6), deepest(9, 90), deepest(10, 5), deepest(10, 6), deepest(0, 100)], [20, 20, 60, 60, 20, 500, 20]);
pass('bars of time, magnitude and depth; a dragged range selects exactly the events of its bars; dates and numbers that never run together');

/* ---------- map ---------- */
for (const {catalogue, data} of files) {
  const example = catalogue.examples[catalogue.examples.length - 1], rows = S.select(data, catalogue, exampleView(catalogue, example)), top = S.largest(rows, data.magnitude, 1)[0];
  const scale = 2 ** 8.37, frame = {scale, left: Math.round(data.x[top] * scale) - 300, top: Math.round(data.y[top] * scale) - 200, width: 640, height: 420}, place = i => [data.x[i] * scale - frame.left, data.y[i] * scale - frame.top];
  const grid = S.density(rows, data, frame, 2), cells = new Map();
  for (const i of rows) { const [x, y] = place(i); if (x >= 0 && y >= 0 && x < 640 && y < 420) { const cell = Math.floor((x + frame.left) / 2) + ' ' + Math.floor((y + frame.top) / 2); cells.set(cell, (cells.get(cell) || 0) + 1); } }
  const drawn = new Map();
  grid.counts.forEach((count, at) => { if (count) drawn.set(((at % grid.columns) * 2 + grid.x0 + frame.left) / 2 + ' ' + (Math.floor(at / grid.columns) * 2 + grid.y0 + frame.top) / 2, count); });
  assert.deepEqual(drawn, new Map([...cells].sort((a, b) => { const [p, q] = [a, b].map(([cell]) => cell.split(' ').map(Number)); return p[1] - q[1] || p[0] - q[0]; })), 'cells fixed to the ground');
  assert.equal(grid.inView, [...cells.values()].reduce((a, b) => a + b)); assert.equal(grid.most, Math.max(...cells.values()));

  const kinds = 40, kindOf = Uint16Array.from(data.magnitude, m => Math.max(0, Math.min(kinds - 1, Math.floor((m / catalogue.magnitude_scale + 2) * 4)))), {rows: order, starts, inView} = S.drawingOrder(rows, data, frame, 26, kindOf, kinds), best = new Map();
  for (const i of rows) {
    const [x, y] = place(i).map(value => Math.floor(2 * (value + 26))), spot = x + ' ' + y;
    if (x >= 0 && y >= 0 && x < 2 * 692 && y < 2 * 472 && (!best.has(spot) || kindOf[i] > kindOf[best.get(spot)])) best.set(spot, i);
  }
  assert.deepEqual(Array.from(order).sort((a, b) => a - b), [...best.values()].sort((a, b) => a - b));
  assert.equal(inView, grid.inView); assert.equal(starts.length, kinds + 1); assert.equal(starts[kinds], order.length);
  for (let k = 0; k < kinds; k++) assert.ok(order.subarray(starts[k], starts[k + 1]).every(i => kindOf[i] === k));

  const radius = m => 4 * 1.6 ** (m / catalogue.magnitude_scale - 2);
  for (let k = 0; k < 40; k++) {
    /* Half of the points are next to an event, where the circles overlap. */
    const [x, y] = k % 2 ? [random(640), random(420)] : place(rows[random(rows.length)]).map(value => value + random(9) - 4), far = i => Math.hypot(...place(i).map((value, axis) => value - [x, y][axis])), circles = Array.from(rows).filter(i => far(i) <= Math.min(50, radius(data.magnitude[i])));
    const near = Array.from(rows).filter(i => far(i) <= 14), found = S.pick(rows, data, frame, x, y, 14, radius);
    if (circles.length) assert.equal(data.magnitude[found], Math.max(...circles.map(i => data.magnitude[i])));
    else if (near.length) assert.ok(Math.abs(far(found) - Math.min(...near.map(far))) < 1e-9);
    else assert.equal(found, -1);
  }
}
const spot = {x: [1, 1, 1, 9], y: [1, 1, 1, 1], latitude: [5, 5, 5, 5], longitude: [7, 7, 7, 8], magnitude: [10, 30, 20, 40]};
assert.equal(S.pick([0, 1, 2, 3], spot, {scale: 10, left: 0, top: 0}, 12, 10, 5, () => 0), 1, 'the largest of the events of one position');
assert.deepEqual([S.together([0, 1, 2, 3], spot, 0), S.together([1, 3], spot, 0)], [3, 1]);
assert.deepEqual(S.limits([0, 1, 2, 3], {x: [3, 1, 2, 9], y: [5, 6, 4, -Infinity]}), [1, 4, 3, 6], 'the box of the events of the map');
/* An event beyond the edge is selected, but it is not in view, drawn or under the pointer. */
{
  const {catalogue, data} = files[0], rows = range(catalogue.events), latitude = i => data.latitude[i] / catalogue.position_scale, beyond = new Set(rows.filter(i => Math.abs(latitude(i)) > 85.05)), frame = {scale: 8, left: 0, top: -400, width: 2800, height: 700};
  const {rows: drawn, inView} = S.drawingOrder(rows, data, frame, 26, new Uint16Array(catalogue.events), 1), expected = rows.filter(i => !beyond.has(i) && S.worldY(latitude(i)) * 8 < 300).length;
  assert.ok(beyond.size > 100); assert.deepEqual([S.density(rows, data, frame, 2).inView, inView], [expected, expected]); assert.ok(!drawn.some(i => beyond.has(i)));
  for (const i of [...beyond].slice(0, 100)) assert.ok(!beyond.has(S.pick(rows, data, frame, data.x[i] * 8, S.worldY(latitude(i)) * 8 + 400, 14, () => 0)));
}
pass('density cells, order of the circles and event under the pointer equal to a plain search; nothing beyond the edge of the map');

/* ---------- address ---------- */
const again = (view, catalogue) => S.parse(S.serialise(view, catalogue), manifest.catalogues, bases);
for (const [catalogue, view] of views) assert.deepEqual(again(view, catalogue), {view, invalid: []});
for (const catalogue of manifest.catalogues) {
  assert.equal(S.serialise(S.initial(catalogue), catalogue), 'workspace=large&catalogue=' + catalogue.key); assert.equal(S.initial(catalogue).plates, catalogue === world);
  const full = {...exampleView(catalogue, catalogue.examples[0]), map: [-12.5, 200.25, 6.75], display: 'epicentres', colour: 'time', plates: Boolean(catalogue.places.length), base: 'osm', event: catalogue.examples[0].id, shown: catalogue.fields.map(field => field.values.map(() => false))};
  assert.deepEqual(again(full, catalogue), {view: full, invalid: []});
}
const parse = address => S.parse(address, manifest.catalogues, bases);
assert.equal(parse('workspace=large').view.catalogue, 'comcat-global');
const wrong = parse('?workspace=large&catalogue=geonet-nz&from=2020-02-30&to=2021&mmin=x&mmax=&unknown=2&dmin=1&area=1,2,3&map=0,0,99&display=3d&base=moon&event=a%20b&event_type=earthquake,none&dmax=30');
assert.deepEqual(wrong.invalid, ['from', 'to', 'mmin', 'mmax', 'unknown', 'area', 'map', 'display', 'base', 'event', 'event_type']);
assert.deepEqual(wrong.view, {...S.initial(manifest.catalogues[4]), dmin: 1, dmax: 30});
assert.deepEqual(parse('workspace=large&unknown=toString&plates=1').invalid, ['unknown']);
const crossed = parse('workspace=large&mmin=5&mmax=4&area=10,0,5,20&depth=1');
assert.deepEqual(crossed, {view: S.initial(world), invalid: ['mmin', 'mmax', 'area']});
assert.deepEqual(parse('workspace=large&from=0201-01-01&to=9999-12-31&mmin=65&dmin=30'), {view: {...S.initial(world), dmin: 30}, invalid: ['from', 'to', 'mmin']});
for (const [name, value] of [['map', '91,0,3'], ['map', '0,361,3'], ['map', '0,0,15'], ['event', '<b>'], ['event', 'a'.repeat(61)]]) assert.deepEqual(parse(`workspace=large&${name}=${value}`).invalid, [name], value);
for (const map of [[87.4, 7, 5], [0, 0, 0], [-90, -180, 14], [90, 360, 14]]) assert.deepEqual(parse('workspace=large&map=' + map), {view: {...S.initial(world), map}, invalid: []}, 'map ' + map);
pass('every filter returns from its address; wrong values are left out and named');

/* ---------- export ---------- */
for (const {catalogue, data, ids} of files) {
  const rows = S.select(data, catalogue, exampleView(catalogue, catalogue.examples[0])), names = S.csvHeader(catalogue).trim().split(','), lines = S.csv(rows, 0, rows.length, data, row => ids[row], catalogue).split('\r\n');
  assert.equal(lines.pop(), ''); assert.equal(lines.length, rows.length);
  lines.forEach((line, j) => {
    const values = line.split(','), event = Object.fromEntries(names.map((name, k) => [name, values[k]])), i = rows[j];
    assert.equal(values.length, 6 + catalogue.fields.length); assert.equal(event.id, ids[i]); assert.equal(Date.parse(event.time), data.time[i]);
    assert.equal(Math.round(event.latitude * catalogue.position_scale), data.latitude[i]); assert.equal(Math.round(event.longitude * catalogue.position_scale), data.longitude[i]);
    assert.equal(Math.round(event.depth_km * 1000), data.depth[i]); assert.equal(Math.round(event.magnitude * catalogue.magnitude_scale), data.magnitude[i]);
    catalogue.fields.forEach((field, k) => assert.equal(event[field.name], field.values[data.codes[k][i]].code));
  });
}
const gap = files[4], unknown = [gap.data.magnitude.indexOf(S.NONE)];
assert.equal(S.csv(unknown, 0, 1, gap.data, row => gap.ids[row], gap.catalogue).split(',')[5], '', 'no magnitude is an empty value');
pass('the CSV has the values of the provider');

/* ---------- page and loader ---------- */
const source = fs.readFileSync(path.join(folder, 'view.js'), 'utf8'), page = {window: {LargeCatalogueStore: S}}, site = {window: {}};
vm.runInNewContext(source, page);
vm.runInNewContext(fs.readFileSync(path.join(dist, 'i18n.js'), 'utf8'), site);
const {en, es} = page.window.LargeCatalogueView.COPY, places = text => (text.match(/\{\w+\}/g) || []).sort().join();
assert.deepEqual(Object.keys(en), Object.keys(es));
for (const key of Object.keys(en)) { assert.ok(en[key] && es[key], key); assert.equal(places(en[key]), places(es[key]), key); assert.doesNotMatch(en[key] + es[key], /\d[.,]\d/, key + ': the page writes the numbers, in the format of the language'); }
/* The page also uses some texts of the site. */
for (const [, shared, key] of source.matchAll(/(SeismicI18n\.)?\bt\('(\w+)'/g)) for (const texts of shared ? Object.values(site.window.SeismicI18n.messages) : [en, es]) assert.ok(texts[key], key);
for (const catalogue of manifest.catalogues) for (const text of [catalogue.name, catalogue.region, catalogue.note, catalogue.terms, ...catalogue.examples.map(example => example.name), ...catalogue.fields.flatMap(field => [field.label, ...field.values.map(value => value.label)])]) assert.ok(text.en && text.es, catalogue.key);
const css = fs.readFileSync(path.join(folder, 'large-catalogues.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/@media\([^)]*\)\s*\{/g, '');
const bare = selectors => selectors.replace(/\([^()]*\)/g, '');
for (const [, selectors] of css.matchAll(/([^{}]+)\{[^{}]*\}/g)) for (const selector of bare(bare(selectors)).split(',')) assert.match(selector, /\.large-catalogues|#largeWorkspace/, selectors);
/* The canvas needs numbers from the colours of the site and of the workspace, in every theme and mode. */
const painted = [...(css + fs.readFileSync(path.join(dist, 'style.css'), 'utf8')).matchAll(/--(?:paper|muted|lc-[\w-]+):(#[^;}]+)/g)].map(([, colour]) => colour);
assert.ok(painted.length > 15); for (const colour of painted) assert.ok(S.colours(colour).flat().every(value => value >= 0 && value <= 255), colour);
assert.deepEqual(S.colours('#fff, #0a1b2c'), [[255, 255, 255], [10, 27, 44]]);
pass('the same texts in both languages, no rule of the style outside the workspace, and colours that the map can read');

async function loader() {
  const code = fs.readFileSync(path.join(folder, 'workbench.js'), 'utf8'), assets = JSON.parse(code.match(/const ASSETS=(\{[\s\S]*?\});/)[1]);
  for (const reference of [...assets.styles, ...assets.scripts, assets.manifest]) {
    const [name, key] = reference.split('?v=');
    assert.equal(key, crypto.createHash('sha256').update(fs.readFileSync(path.join(dist, name))).digest('hex').slice(0, 12), name);
  }
  class Element {
    constructor(tag) { this.tag = tag; this.children = []; this.attributes = {}; }
    setAttribute(name, value) { this.attributes[name] = value; }
    replaceChildren(...nodes) { this.children = nodes; }
    addEventListener(name, listener) { this[name] = listener; }
    remove() {}
  }
  const asked = [], mounted = [];
  let answer = () => { throw new TypeError('Failed to fetch'); };
  const scope = {URL, Promise, Object, Error, crypto, SeismicLargeFiles: F, document: {currentScript: {src: 'https://example.test/repo/large-catalogues/workbench.js?v=0'}, createElement: tag => new Element(tag),
    head: {append(node) { asked.push(node.href || node.src); queueMicrotask(node.onload); }}},
  fetch: async address => { asked.push(address); return answer(); }};
  scope.window = scope;
  vm.runInNewContext(code, scope);
  scope.LargeCatalogueView = {mount(host, options) { const calls = []; mounted.push({options, calls}); return {setState: next => calls.push(next), setLanguage: () => calls.push('language'), setVisible: visible => calls.push(visible)}; }};
  const host = new Element('div'), panel = scope.SeismicLargeCatalogues.mount(host, {query: 'workspace=large&mmin=6', getLanguage: () => 'en', onStateChange() {}});
  panel.setState('workspace=large&mmin=7'); panel.setLanguage(); panel.setVisible(false);   // while its files arrive
  await new Promise(setImmediate);
  assert.deepEqual(asked.map(address => address.split('?')[0]), ['data/manifest.json', 'large-catalogues.css', 'view.js'].map(name => 'https://example.test/repo/large-catalogues/' + name));
  /* Neither a lost connection nor an error of the server is taken as the manifest. */
  for (const next of [new Response('', {status: 503}), new Response(JSON.stringify(manifest))]) {
    const [message, retry] = host.children;
    assert.equal(message.attributes.role, 'alert'); assert.match(message.textContent, /large-catalogues\/data\/manifest\.json/); assert.equal(mounted.length, 0);
    answer = () => next;
    await retry.click();
  }
  assert.equal(mounted.length, 1); assert.equal(mounted[0].options.query, 'workspace=large&mmin=7', 'it opens the last address'); assert.equal(JSON.stringify(mounted[0].options.files.manifest), JSON.stringify(manifest));
  assert.equal(await scope.SeismicLargeCatalogues.open(), mounted[0].options.files, 'the files are the same for the rest of the site');
  panel.setState('workspace=large'); panel.setLanguage(); panel.setVisible(true);
  assert.deepEqual(mounted[0].calls, ['workspace=large', 'language', true]);
  pass('the loader asks for its files with their keys, says a failure and retries');
}
loader().catch(error => { console.error(error); process.exitCode = 1; });
