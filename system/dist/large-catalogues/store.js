/* Large catalogues: columns, filters, counts, density and address of a view. Pure functions, without the page. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LargeCatalogueStore = factory();
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';
  const DAY = 86400000, NONE = -2147483648, EDGE = 85.05;   // NONE marks an event without magnitude; EDGE is the last latitude of the map
  const isoDay = ms => new Date(ms).toISOString().slice(0, 10);

  /* Colours of a variable of the styles, `#rgb` or `#rrggbb` separated by commas, as red, green and blue from 0 to 255. */
  const colours = text => text.split(',').map(colour => {
    const hex = colour.trim().replace(/^#(.)(.)(.)$/, '#$1$1$2$2$3$3');
    return [1, 3, 5].map(k => parseInt(hex.slice(k, k + 2), 16));
  });

  /* Position on the Web Mercator plane of Leaflet at zoom 0, 256 units wide. Longitudes below `wrap` are drawn 360 degrees to the east. */
  const worldX = (longitude, wrap) => ((longitude < wrap ? longitude + 360 : longitude) + 180) * 256 / 360;
  const worldY = latitude => 128 - Math.asinh(Math.tan(latitude * Math.PI / 180)) * 128 / Math.PI;

  /* A 4-byte column is stored as the lowest byte of all its values, then the second, and so on. `whole` has the bars of the whole catalogue.
     An event beyond the edge of the map has an infinite `y`: it is not drawn, not in view and not under the pointer. */
  function decode(bytes, catalogue) {
    const n = catalogue.events, scale = catalogue.position_scale;
    const column = (k, Type) => {
      const values = new Type(n), at = 4 * k * n;
      for (let i = 0; i < n; i++) values[i] = bytes[at + i] | bytes[at + n + i] << 8 | bytes[at + 2 * n + i] << 16 | bytes[at + 3 * n + i] << 24;
      return values;
    };
    const delay = column(0, Uint32Array), latitude = column(1, Int32Array), longitude = column(2, Int32Array);
    const time = new Float64Array(n), x = new Float32Array(n), y = new Float32Array(n), every = new Uint32Array(n).map((_, i) => i), depth = column(3, Int32Array), magnitude = column(4, Int32Array);
    for (let i = 0, t = catalogue.first_ms; i < n; i++) {
      time[i] = t += delay[i];
      x[i] = worldX(longitude[i] / scale, catalogue.wrap);
      y[i] = Math.abs(latitude[i] / scale) > EDGE ? -latitude[i] * Infinity : worldY(latitude[i] / scale);
    }
    return {time, latitude, longitude, depth, magnitude, x, y, codes: catalogue.fields.map((_, k) => bytes.slice((20 + k) * n, (21 + k) * n)),
      whole: {magnitude: countValues(every, magnitude, magnitudeBins(catalogue)), depth: countValues(every, depth, depthBins(catalogue))}};
  }

  /* ---------- filters ---------- */
  const initial = catalogue => ({catalogue: catalogue.key, from: '', to: '', mmin: null, mmax: null, unknown: true, dmin: null, dmax: null, area: null,
    shown: catalogue.fields.map(field => field.values.map(value => !value.off)),
    map: null, display: 'auto', colour: 'depth', plates: !catalogue.places.length, base: 'local', event: ''});

  /* First row at or after a time; the rows are in order of time. */
  function firstAt(time, t) {
    let low = 0, high = time.length;
    while (low < high) { const middle = low + high >> 1; if (time[middle] < t) low = middle + 1; else high = middle; }
    return low;
  }

  /* Rows that pass the filters. An area whose west is greater than its east crosses the antimeridian. */
  function select(data, catalogue, view) {
    const {time, latitude, longitude, depth, magnitude, codes} = data, {position_scale: p, magnitude_scale: s} = catalogue;
    const least = (value, scale) => value === null ? -Infinity : Math.ceil(value * scale - 1e-6);
    const most = (value, scale) => value === null ? Infinity : Math.floor(value * scale + 1e-6);
    const m0 = least(view.mmin, s), m1 = most(view.mmax, s), d0 = least(view.dmin, 1000), d1 = most(view.dmax, 1000);
    const [south, west, north, east] = view.area ? [least(view.area[0], p), least(view.area[1], p), most(view.area[2], p), most(view.area[3], p)] : [-Infinity, -Infinity, Infinity, Infinity];
    const [a, b] = codes, [keepA, keepB] = view.shown.map(list => Uint8Array.from(list)), unknown = view.unknown, across = west > east;
    const last = view.to ? firstAt(time, Date.parse(view.to) + DAY) : time.length;
    let i = view.from ? firstAt(time, Date.parse(view.from)) : 0, count = 0;
    const rows = new Uint32Array(Math.max(0, last - i));
    for (; i < last; i++) {
      const m = magnitude[i], o = longitude[i];
      if (m === NONE ? !unknown : m < m0 || m > m1) continue;
      if (depth[i] < d0 || depth[i] > d1 || latitude[i] < south || latitude[i] > north) continue;
      if (across ? o < west && o > east : o < west || o > east) continue;
      if (keepA[a[i]] && keepB[b[i]]) rows[count++] = i;
    }
    return rows.subarray(0, count);
  }

  /* Names of the limits that are days outside the catalogue, or that leave out all its magnitudes or depths. These and the `problems` are not applied. */
  function outside(view, catalogue) {
    const {magnitude, depth_km: depth} = catalogue, day = value => value !== '' && (value < isoDay(catalogue.first_ms) || value > isoDay(catalogue.last_ms));
    const out = {from: day(view.from), to: day(view.to), mmin: view.mmin > magnitude[1], mmax: view.mmax !== null && view.mmax < magnitude[0], dmin: view.dmin > depth[1], dmax: view.dmax !== null && view.dmax < depth[0]};
    return Object.keys(out).filter(name => out[name]);
  }

  /* Names of the ranges that cannot be. */
  function problems(view) {
    const wrong = [], [south, west, north, east] = view.area || [0, 0, 1, 1];
    if (view.from && view.to && view.from > view.to) wrong.push('period');
    if (view.mmin !== null && view.mmax !== null && view.mmin > view.mmax) wrong.push('magnitude');
    if (view.dmin !== null && view.dmax !== null && view.dmin > view.dmax) wrong.push('depth');
    if (south >= north || south < -90 || north > 90 || west === east || Math.min(west, east) < -180 || Math.max(west, east) > 180) wrong.push('area');
    return wrong;
  }

  /* ---------- time ---------- */
  /* First millisecond of the period and the one after its last day. */
  const period = (view, catalogue) => [Date.parse(view.from || isoDay(catalogue.first_ms)), Date.parse(view.to || isoDay(catalogue.last_ms)) + DAY];
  const month = t => (new Date(t).getUTCFullYear() - 2000) * 12 + new Date(t).getUTCMonth();   // months since January 2000, so that steps of years fall on round years

  /* Edges of the bars of the time chart and the name of their step: the shortest one that gives at most 260 bars, or else a year. In `full` the
     first and the last bar have all the days of their step; in `edges`, only those of the period. */
  function timeEdges([first, end]) {
    const steps = {minutes: 600000, hour: 3600000, hours: 21600000, day: DAY, week: 7 * DAY}, step = Object.keys(steps).find(name => (end - first) / steps[name] <= 260);
    const months = [1, 3].find(m => (month(end) - month(first)) / m < 260) || 12;
    const edge = k => step ? first + k * steps[step] : Date.UTC(2000, (Math.floor(month(first) / months) + k) * months), full = [edge(0)];
    while (full.at(-1) < end) full.push(edge(full.length));
    return {edges: [first, ...full.slice(1, -1), end], full, step: step || {1: 'month', 3: 'quarter', 12: 'year'}[months]};
  }

  /* Dates below the time chart, as pairs of time and text: the shortest step of which no more than `room` fit, or else 10 years. Fewer than two give way to the first and the last day. */
  function timeTicks([first, end], room) {
    const hours = [1, 3, 6, 12, 24, 48, 168, 336].find(k => (end - first) / (k * 3600000) <= room), months = [1, 3, 6, 12, 24, 60].find(k => (end - first) / (k * 30.4 * DAY) <= room) || 120;
    const tick = k => hours ? first + k * hours * 3600000 : Date.UTC(2000, (Math.ceil(month(first) / months) + k) * months), cut = hours ? hours < 24 ? [5, 16] : [0, 10] : [0, months < 12 ? 7 : 4], ticks = [];
    for (let k = 0; tick(k) <= end; k++) if (tick(k) >= first) ticks.push([tick(k), new Date(tick(k)).toISOString().slice(...cut).replace('T', ' ')]);
    return ticks.length > 1 ? ticks : [first, end - DAY].map(day => [day, isoDay(day)]);
  }

  /* ---------- counts ---------- */
  function countTimes(rows, time, edges) {
    const counts = new Uint32Array(edges.length - 1);
    for (let j = 0, bin = 0; j < rows.length; j++) { const t = time[rows[j]]; while (t >= edges[bin + 1]) bin++; counts[bin]++; }
    return counts;
  }
  const countAllTimes = (time, edges) => Uint32Array.from(edges.slice(1), (edge, k) => firstAt(time, edge) - firstAt(time, edges[k]));

  /* Bars of equal width of a column of whole numbers, none of them below `first`; events without a value are left out. */
  function countValues(rows, values, {first, width, bars}) {
    const counts = new Uint32Array(bars);
    for (let j = 0; j < rows.length; j++) { const v = values[rows[j]]; if (v !== NONE) counts[(v - first) / width | 0]++; }
    return counts;
  }
  function bins([low, high], scale, width) {
    const first = Math.floor(Math.round(low * scale) / width) * width;
    return {first, width, bars: Math.floor((Math.round(high * scale) - first) / width) + 1};
  }
  const magnitudeBins = catalogue => bins(catalogue.magnitude, catalogue.magnitude_scale, catalogue.magnitude_scale / 10);
  const depthBins = catalogue => bins(catalogue.depth_km, 1000, catalogue.depth_km[1] > 200 ? 10000 : 1000);

  /* Numbers below a chart whose bars take `width` pixels: one every `step` units, or every 2, 5 or 10 times as many when their digits would run together. */
  function valueTicks(edges, step, width) {
    const first = edges[0], last = edges.at(-1), digits = Math.max(...[first, last].map(value => String(Math.trunc(value)).length));
    const every = step * [1, 2, 5, 10].find(k => k * step * width / (last - first) >= 7 * digits + 5);
    return edges.filter(value => value % every === 0);
  }

  /* Filter for the bars `a` to `b`, whose edges are divided by `scale`: it ends at the last whole number of the last bar and has no limit at the ends of the chart. */
  const barLimits = ({first, width, bars}, scale, a, b) => [a ? (first + a * width) / scale : null, b < bars - 1 ? (first + (b + 1) * width - 1) / scale : null];

  /* An upper limit in words: one unit below a whole step, as those of the charts, it is "less than" that step. */
  function upTo(value, scale, step) {
    const next = Math.floor(value * scale + 1e-6) + 1;
    return next % step ? ['≤', value] : ['<', next / scale];
  }

  /* Limits of the six colours of depth in km, from the bars of the selection: a deeper scale when more than one event in twenty needs it. */
  function depthLimits(counts, {first, width}) {
    const below = km => counts.reduce((n, count, k) => n + (first + k * width >= km * 1000 ? count : 0), 0), some = counts.reduce((n, count) => n + count, 0) / 20;
    return below(100) > some ? [35, 70, 150, 300, 500] : below(30) > some ? [10, 20, 30, 40, 60] : [4, 8, 12, 16, 20];
  }

  /* The largest events, the earlier one first when two are equal; those without magnitude come last. */
  function largest(rows, magnitude, count) {
    const top = [];
    let least = -Infinity;
    for (let j = 0; j < rows.length; j++) {
      const m = magnitude[rows[j]];
      if (m <= least) continue;
      let at = top.length;
      while (at && magnitude[top[at - 1]] < m) at--;
      top.splice(at, 0, rows[j]);
      top.length = Math.min(top.length, count);
      if (top.length === count) least = magnitude[top[count - 1]];
    }
    return top;
  }

  /* ---------- map: `frame` is {scale, left, top, width, height}, the part of the world in view, in screen pixels ---------- */
  /* Events in each square cell. The cells are fixed to the ground, so they do not flicker when the map moves. */
  function density(rows, {x, y}, {scale, left, top, width, height}, cell) {
    const x0 = Math.floor(left / cell) * cell - left, y0 = Math.floor(top / cell) * cell - top;
    const columns = Math.ceil((width - x0) / cell), lines = Math.ceil((height - y0) / cell), counts = new Uint32Array(columns * lines);
    let inView = 0, most = 0;
    for (let j = 0; j < rows.length; j++) {
      const px = x[rows[j]] * scale - left, py = y[rows[j]] * scale - top;
      if (px < 0 || py < 0 || px >= width || py >= height) continue;
      inView++;
      const count = ++counts[((py - y0) / cell | 0) * columns + ((px - x0) / cell | 0)];
      if (count > most) most = count;
    }
    return {counts, columns, lines, x0, y0, inView, most};
  }

  /* Circles to draw, in view or within `margin` pixels of it, in the order of `kindOf`, a number below `kinds` that grows with the size. Of those
     with their centre in the same half pixel only the last one stays, because it covers the others. */
  function drawingOrder(rows, {x, y}, {scale, left, top, width, height}, margin, kindOf, kinds) {
    const edge = 2 * margin, columns = 2 * width + 2 * edge, lines = 2 * height + 2 * edge, kindAt = new Uint16Array(columns * lines), rowAt = new Uint32Array(columns * lines), starts = new Uint32Array(kinds + 2);
    let inView = 0;
    for (let j = 0; j < rows.length; j++) {
      const i = rows[j], px = 2 * (x[i] * scale - left + margin), py = 2 * (y[i] * scale - top + margin);
      if (px < 0 || py < 0 || px >= columns || py >= lines) continue;
      if (px >= edge && py >= edge && px < columns - edge && py < lines - edge) inView++;
      const at = (py | 0) * columns + (px | 0), k = kindOf[i] + 1;
      if (k > kindAt[at]) { kindAt[at] = k; rowAt[at] = i; }
    }
    for (let at = 0; at < kindAt.length; at++) if (kindAt[at]) starts[kindAt[at] + 1]++;
    for (let k = 0; k <= kinds; k++) starts[k + 1] += starts[k];
    const ordered = new Uint32Array(starts[kinds + 1]), next = starts.slice(1);
    for (let at = 0; at < kindAt.length; at++) if (kindAt[at]) ordered[next[kindAt[at] - 1]++] = rowAt[at];
    return {rows: ordered, starts: starts.subarray(1), inView};
  }

  /* The event under the pointer: the largest of the circles that contain it, or else the nearest one within reach, and of those in one place the largest. */
  function pick(rows, {x, y, magnitude}, {scale, left, top}, px, py, reach, radius) {
    let circle = -1, near = -1, closest = reach * reach;
    for (let j = 0; j < rows.length; j++) {
      const i = rows[j], dx = x[i] * scale - left - px, dy = y[i] * scale - top - py, d = dx * dx + dy * dy;
      if (d < closest || d === closest && magnitude[i] > magnitude[near]) { closest = d; near = i; }
      if (d < 2500 && (circle < 0 || magnitude[i] > magnitude[circle]) && d <= radius(magnitude[i]) ** 2) circle = i;
    }
    return circle < 0 ? near : circle;
  }

  /* How many of the rows are at the position of one event. */
  function together(rows, {latitude, longitude}, event) {
    let count = 0;
    for (let j = 0; j < rows.length; j++) if (latitude[rows[j]] === latitude[event] && longitude[rows[j]] === longitude[event]) count++;
    return count;
  }

  /* Limits of the rows of the map on the plane at zoom 0: left, top, right, bottom. */
  function limits(rows, {x, y}) {
    const box = [Infinity, Infinity, -Infinity, -Infinity];
    for (let j = 0; j < rows.length; j++) {
      const px = x[rows[j]], py = y[rows[j]];
      if (!Number.isFinite(py)) continue;
      if (px < box[0]) box[0] = px;
      if (px > box[2]) box[2] = px;
      if (py < box[1]) box[1] = py;
      if (py > box[3]) box[3] = py;
    }
    return box;
  }

  /* ---------- address of a view ---------- */
  function serialise(view, catalogue) {
    const query = new URLSearchParams({workspace: 'large', catalogue: view.catalogue}), usual = initial(catalogue);
    for (const name of ['from', 'to', 'mmin', 'mmax', 'dmin', 'dmax', 'display', 'colour', 'base', 'event']) if (view[name] !== usual[name]) query.set(name, view[name]);
    for (const name of ['unknown', 'plates']) if (view[name] !== usual[name]) query.set(name, Number(view[name]));
    for (const name of ['area', 'map']) if (view[name]) query.set(name, view[name]);
    catalogue.fields.forEach((field, k) => {
      if (String(view.shown[k]) !== String(usual.shown[k])) query.set(field.name, view.shown[k].includes(true) ? field.values.filter((_, i) => view.shown[k][i]).map(value => value.code) : 'none');
    });
    return query.toString().replace(/%2C/g, ',');
  }

  /* A wrong value is left out and its name is returned in `invalid`. */
  function parse(address, catalogues, bases) {
    const query = new URLSearchParams(address), invalid = [];
    const read = (name, usual, convert) => {
      const value = query.has(name) ? convert(query.get(name)) : usual;
      if (value === undefined) invalid.push(name);
      return value === undefined ? usual : value;
    };
    const number = text => text.trim() !== '' && Number.isFinite(Number(text)) ? Number(text) : undefined;
    const numbers = (text, n) => { const list = text.split(',').map(number); return list.length === n && !list.includes(undefined) ? list : undefined; };
    const day = text => { const date = new Date(text); return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === text ? text : undefined; };
    const oneOf = list => text => list.find(item => item === text), flag = text => ['0', '1'].includes(text) ? text === '1' : undefined;
    const key = read('catalogue', catalogues[0].key, oneOf(catalogues.map(catalogue => catalogue.key)));
    const catalogue = catalogues.find(item => item.key === key), view = initial(catalogue);
    for (const name of ['from', 'to']) view[name] = read(name, '', day);
    for (const name of ['mmin', 'mmax', 'dmin', 'dmax']) view[name] = read(name, null, number);
    for (const name of ['unknown', 'plates']) view[name] = read(name, view[name], flag);
    view.area = read('area', null, text => numbers(text, 4));
    view.map = read('map', null, text => { const map = numbers(text, 3); return map && Math.abs(map[0]) <= 90 && map[1] >= -180 && map[1] <= 360 && map[2] >= 0 && map[2] <= 14 ? map : undefined; });
    view.display = read('display', 'auto', oneOf(['auto', 'density', 'epicentres']));
    view.colour = read('colour', 'depth', oneOf(['depth', 'time', 'magnitude']));
    view.base = read('base', 'local', oneOf(bases));
    view.event = read('event', '', text => /^[\w.-]{1,60}$/.test(text) ? text : undefined);
    catalogue.fields.forEach((field, k) => {
      view.shown[k] = read(field.name, view.shown[k], text => {
        const codes = text === 'none' ? [] : text.split(',');
        return codes.every(code => field.values.some(value => value.code === code)) ? field.values.map(value => codes.includes(value.code)) : undefined;
      });
    });
    const names = {period: ['from', 'to'], magnitude: ['mmin', 'mmax'], depth: ['dmin', 'dmax'], area: ['area']}, usual = initial(catalogue);
    for (const name of outside(view, catalogue)) { view[name] = usual[name]; invalid.push(name); }
    for (const problem of problems(view)) for (const name of names[problem]) { view[name] = usual[name]; invalid.push(name); }
    return {view, invalid};
  }

  /* ---------- export ---------- */
  /* Lines of the CSV for the rows `start` to `end` of the selection, with the values of the provider. */
  function csv(rows, start, end, data, idOf, catalogue) {
    const {position_scale: p, magnitude_scale: s, fields} = catalogue, lines = [];
    for (let j = start; j < end; j++) {
      const i = rows[j], m = data.magnitude[i];
      lines.push([idOf(i), new Date(data.time[i]).toISOString(), data.latitude[i] / p, data.longitude[i] / p, data.depth[i] / 1000, m === NONE ? '' : m / s,
        ...fields.map((field, k) => field.values[data.codes[k][i]].code)].join(','));
    }
    return lines.join('\r\n') + '\r\n';
  }
  const csvHeader = catalogue => ['id', 'time', 'latitude', 'longitude', 'depth_km', 'magnitude', ...catalogue.fields.map(field => field.name)].join(',') + '\r\n';

  return Object.freeze({DAY, NONE, EDGE, isoDay, colours, worldX, worldY, decode, initial, select, outside, problems, period, timeEdges, timeTicks, valueTicks, countTimes, countAllTimes, countValues, magnitudeBins, depthBins,
    barLimits, upTo, depthLimits, largest, density, drawingOrder, pick, together, limits, serialise, parse, csv, csvHeader});
});
