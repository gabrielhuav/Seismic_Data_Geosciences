/* The map of several catalogues on a round world: positions, counts, order of the circles, clicks and outlines. Pure functions, without the page.
   The plane is the one of Leaflet at zoom 0: x goes from 0 at 180° W to 256 at 180° E and then begins again. A `frame` is {scale, left, top, width, height},
   the part of the plane in view in screen pixels. A `layer` is {rows, x, y, ...}: some rows of one catalogue and the positions of all of them. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./store.js'));
  else root.SeismicGlobe = factory(root.LargeCatalogueStore);
})(typeof globalThis === 'object' ? globalThis : this, function (S) {
  'use strict';
  const {NONE, EDGE} = S, WORLD = 256, LAYER = 21;   // a row of a layer is written in one number: layer * 2^21 + row

  /* ---------- positions ---------- */
  const worldX = longitude => ((longitude + 180) % 360 + 360) % 360 * WORLD / 360;
  const worldY = latitude => Math.abs(latitude) > EDGE ? -latitude * Infinity : S.worldY(latitude);
  const longitudeAt = x => (x % WORLD + WORLD) % WORLD * 360 / WORLD - 180;
  /* The columns of the large catalogues have another first meridian. */
  const turned = x => { const values = new Float32Array(x.length); for (let i = 0; i < x.length; i++) values[i] = x[i] >= WORLD ? x[i] - WORLD : x[i]; return values; };

  /* The image of an event that is nearest to the centre of the view: from x to the pixels of the screen. */
  function turn({scale, left, width}) {
    const world = WORLD * scale, spare = (world - width) / 2;
    return {world, spare, origin: ((left - spare) % world + world) % world};
  }
  function pixelX(x, frame) {
    const {world, spare, origin} = turn(frame), px = x * frame.scale - origin;
    return (px < 0 ? px + world : px) - spare;
  }

  /* ---------- events ---------- */
  /* Events in each square cell. The cells are fixed to the ground, so they do not flicker when the map moves. */
  function density(layers, frame, cell) {
    const {scale, left, top, width, height} = frame, {world, spare, origin} = turn(frame), x0 = Math.floor(left / cell) * cell - left, y0 = Math.floor(top / cell) * cell - top;
    const columns = Math.ceil((width - x0) / cell), lines = Math.ceil((height - y0) / cell), counts = new Uint32Array(columns * lines);
    let inView = 0, most = 0;
    for (const {rows, x, y} of layers) for (let j = 0; j < rows.length; j++) {
      let px = x[rows[j]] * scale - origin;
      if (px < 0) px += world;
      px -= spare;
      const py = y[rows[j]] * scale - top;
      if (px < 0 || py < 0 || px >= width || py >= height) continue;
      inView++;
      const count = ++counts[((py - y0) / cell | 0) * columns + ((px - x0) / cell | 0)];
      if (count > most) most = count;
    }
    return {counts, columns, lines, x0, y0, inView, most};
  }

  /* Circles to draw, in view or within `margin` pixels of it, in the order of `kindOf` of their layer, a number below `kinds` that grows with the size.
     Of those with their centre in the same half pixel only the last one stays, because it covers the others; between equal ones, the first. `room` keeps the grids for the next call. */
  function drawingOrder(layers, frame, margin, kinds, room = {}) {
    const {scale, top, width, height} = frame, {world, spare, origin} = turn(frame), edge = 2 * margin, columns = 2 * width + 2 * edge, lines = 2 * height + 2 * edge, cells = columns * lines, shift = margin - spare;
    if (!(room.kindAt?.length >= cells)) { room.kindAt = new Uint16Array(cells); room.rowAt = new Uint32Array(cells); }
    else room.kindAt.fill(0, 0, cells);
    const {kindAt, rowAt} = room, starts = new Uint32Array(kinds + 2);
    let inView = 0;
    layers.forEach(({rows, x, y, kindOf}, layer) => {
      const tag = layer * 2 ** LAYER;
      for (let j = 0; j < rows.length; j++) {
        const i = rows[j];
        let px = x[i] * scale - origin;
        if (px < 0) px += world;
        px = 2 * (px + shift);
        const py = 2 * (y[i] * scale - top + margin);
        if (px < 0 || py < 0 || px >= columns || py >= lines) continue;
        if (px >= edge && py >= edge && px < columns - edge && py < lines - edge) inView++;
        const at = (py | 0) * columns + (px | 0), k = kindOf[i] + 1;
        if (k > kindAt[at]) { kindAt[at] = k; rowAt[at] = tag + i; }
      }
    });
    for (let at = 0; at < cells; at++) if (kindAt[at]) starts[kindAt[at] + 1]++;
    for (let k = 0; k <= kinds; k++) starts[k + 1] += starts[k];
    const ordered = new Uint32Array(starts[kinds + 1]), next = starts.slice(1);
    for (let at = 0; at < cells; at++) if (kindAt[at]) ordered[next[kindAt[at] - 1]++] = rowAt[at];
    return {rows: ordered, starts: starts.subarray(1), inView};
  }
  const layerOf = value => value >>> LAYER, rowOf = value => value & 2 ** LAYER - 1;

  /* Magnitude of a row; an event without it comes after all the others. */
  const size = ({magnitude, unit}, i) => magnitude[i] === NONE ? -Infinity : magnitude[i] / unit;

  /* The event under the pointer, as {layer, row}: the largest of the circles that contain it, or else the nearest one within reach, and of those in one place the largest.
     No circle is larger than 50 pixels. */
  function pick(layers, frame, px, py, reach, radius) {
    const {scale, top} = frame, {world, spare, origin} = turn(frame);
    let circle = null, near = null, closest = reach * reach, most = -Infinity, largest = -Infinity;
    layers.forEach((layer, k) => {
      const {rows, x, y} = layer;
      for (let j = 0; j < rows.length; j++) {
        const i = rows[j];
        let dx = x[i] * scale - origin;
        if (dx < 0) dx += world;
        dx -= spare + px;
        const dy = y[i] * scale - top - py, d = dx * dx + dy * dy;
        if (!(d < 2500)) continue;
        const m = size(layer, i);
        if (d < closest || d === closest && near && m > most) { closest = d; most = m; near = {layer: k, row: i}; }
        if ((!circle || m > largest) && d <= radius(k, i) ** 2) { largest = m; circle = {layer: k, row: i}; }
      }
    });
    return circle || near;
  }

  /* Pixels of a symbol of radius `r` around its centre: those of its inside and those of its edge, `rim` pixels wide. Without `corners`, those of a shape of radius 1, it is a circle. */
  function stamp(corners, r, rim) {
    const inner = [], outer = [], most = Math.floor(r);
    const inside = (x, y, size) => {
      if (!corners) return x * x + y * y <= size * size;
      let odd = false;
      for (let i = 0, j = corners.length - 1; i < corners.length; j = i++) {
        const [ax, ay, bx, by] = [corners[i][0] * size, corners[i][1] * size, corners[j][0] * size, corners[j][1] * size];
        if (ay > y !== by > y && x < (bx - ax) * (y - ay) / (by - ay) + ax) odd = !odd;
      }
      return odd;
    };
    for (let y = -most; y <= most; y++) for (let x = -most; x <= most; x++) if (inside(x, y, r)) (!rim || inside(x, y, r - rim) ? inner : outer).push([x, y]);
    if (!inner.length && !outer.length) inner.push([0, 0]);
    return {inner, outer};
  }

  /* The smallest box around the rows, [left, top, right, bottom] on the plane at zoom 0: outside it is the widest run of longitudes without events. Nothing when no row is on the map.
     Its right side can be beyond 256. */
  function limits(layers) {
    const used = new Uint8Array(4 * WORLD), n = used.length;
    let top = Infinity, bottom = -Infinity;
    for (const {rows, x, y} of layers) for (let j = 0; j < rows.length; j++) {
      const py = y[rows[j]];
      if (!Number.isFinite(py)) continue;
      used[x[rows[j]] * 4 & n - 1] = 1;
      if (py < top) top = py;
      if (py > bottom) bottom = py;
    }
    if (top > bottom) return null;
    let widest = 0, end = 0, run = 0;
    for (let k = 0; k < 2 * n; k++) { if (used[k % n]) run = 0; else if (++run > widest && run < n) { widest = run; end = k + 1; } }
    const start = end % n / 4;
    let left = Infinity, right = -Infinity;
    for (const {rows, x, y} of layers) for (let j = 0; j < rows.length; j++) {
      if (!Number.isFinite(y[rows[j]])) continue;
      const d = (x[rows[j]] - start + WORLD) % WORLD;
      if (d < left) left = d;
      if (d > right) right = d;
    }
    return [start + left, top, start + right, bottom];
  }

  /* ---------- outlines ---------- */
  /* A line of longitudes and latitudes on the plane, as numbers x, y, x, y..., with its limits. An outline of the source never crosses the antimeridian, so that 180° E is x = 256. */
  function shape(points) {
    const xy = new Float32Array(points.length * 2), limits = [Infinity, Infinity, -Infinity, -Infinity];
    points.forEach(([longitude, latitude], i) => {
      const x = xy[2 * i] = (longitude + 180) * WORLD / 360, y = xy[2 * i + 1] = S.worldY(Math.max(-89, Math.min(89, latitude)));
      limits[0] = Math.min(limits[0], x); limits[1] = Math.min(limits[1], y); limits[2] = Math.max(limits[2], x); limits[3] = Math.max(limits[3], y);
    });
    return {xy, limits};
  }
  /* The rings are cut at the antimeridian, where the source closes them with straight lines that are not coast or border. */
  function linesOf(rings) {
    const list = [];
    for (const ring of rings) {
      let line = [ring[0]];
      for (let i = 1; i < ring.length; i++) {
        if (Math.abs(ring[i][0]) === 180 && Math.abs(ring[i - 1][0]) === 180 || ring[i][1] === -90) { list.push(line); line = []; }
        line.push(ring[i]);
      }
      list.push(line);
    }
    return list.filter(line => line.length > 1).map(shape);
  }

  /* Adds outlines to the path of a canvas, once for every turn of the world in view and without the points that would fall on the same pixel. */
  function trace(ctx, shapes, {scale, left, top, width, height}) {
    for (const {xy, limits} of shapes) {
      if (limits[3] * scale < top || limits[1] * scale > top + height) continue;
      for (let shift = Math.ceil((left / scale - limits[2]) / WORLD) * WORLD; (limits[0] + shift) * scale <= left + width; shift += WORLD) {
        let px = (xy[0] + shift) * scale - left, py = xy[1] * scale - top;
        ctx.moveTo(px, py);
        for (let i = 2; i < xy.length; i += 2) {
          const x = (xy[i] + shift) * scale - left, y = xy[i + 1] * scale - top;
          if (Math.abs(x - px) + Math.abs(y - py) < .7 && i < xy.length - 2) continue;
          ctx.lineTo(px = x, py = y);
        }
      }
    }
  }

  /* Number of the first area that contains a point of the plane, or -1. An area is a list of rings, with its holes among them: the point is inside when a line from it crosses them an odd number of times. */
  function areaAt(areas, x, y) {
    x = (x % WORLD + WORLD) % WORLD;
    return areas.findIndex(rings => {
      let inside = false;
      for (const {xy, limits} of rings) {
        if (x < limits[0] || x > limits[2] || y < limits[1] || y > limits[3]) continue;
        for (let i = 0, j = xy.length - 2; i < xy.length; j = i, i += 2) if (xy[i + 1] > y !== xy[j + 1] > y && x < (xy[j] - xy[i]) * (y - xy[i + 1]) / (xy[j + 1] - xy[i + 1]) + xy[i]) inside = !inside;
      }
      return inside;
    });
  }

  /* The box that shows an area: its largest ring and every other one within `reach` units of those already inside, so that the islands of the other side of the world do not make it as wide as the map. */
  function boxOf(rings, reach = 15 * WORLD / 360) {
    const spread = ({xy}) => { let sum = 0; for (let i = 0, j = xy.length - 2; i < xy.length; j = i, i += 2) sum += (xy[j] - xy[i]) * (xy[i + 1] + xy[j + 1]); return Math.abs(sum); };
    let [first, ...rest] = [...rings].sort((a, b) => spread(b) - spread(a)).map(ring => ring.limits), before;
    const box = [...first];
    do {
      before = rest.length;
      rest = rest.filter(([a, b, c, d]) => {
        const shift = WORLD * Math.round((box[0] + box[2] - a - c) / (2 * WORLD));
        if (a + shift > box[2] + reach || c + shift < box[0] - reach || b > box[3] + reach || d < box[1] - reach) return true;
        box[0] = Math.min(box[0], a + shift); box[1] = Math.min(box[1], b); box[2] = Math.max(box[2], c + shift); box[3] = Math.max(box[3], d);
        return false;
      });
    } while (rest.length < before);
    return box;
  }

  return Object.freeze({WORLD, EDGE, worldX, worldY, longitudeAt, turned, pixelX, density, drawingOrder, layerOf, rowOf, pick, stamp, limits, shape, linesOf, trace, areaAt, boxOf});
});
