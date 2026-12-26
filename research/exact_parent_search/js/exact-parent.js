/* Exact nearest-neighbour parents of earthquakes under the magnitude-weighted space-time proximity.
 *
 * JavaScript version of python/exact_parent (index and definition, one thread, epicentral distance).
 * Same numerical contract, tree, frontier, bounds and tie rule; see arithmetic.py and tree.py. The library
 * functions of the two languages may round differently, so eta can differ in the last digits between
 * them; within this file the index returns exactly what the definition returns.
 *
 * Browser: <script src="exact-parent.js"> defines ExactParent. Node: require('./exact-parent.js').
 */
(function (root) {
  'use strict';
  const RADIUS_M = 6367300, YEAR_S = 31557600, LEAF = 128, CAP = 4;
  const SUB = 6, EMIN = -80, EMAX = 2, OFFSET = (EMIN + 1023) << SUB, CELLS = ((EMAX - EMIN + 1) << SUB) + 1;
  const DEFLATE = 1 - 9.094947017729282e-13;                                      // 2^-40, written out
  const real = new Float64Array(1), word = new Uint32Array(real.buffer);
  const HIGH = new Uint8Array(new Uint32Array([1]).buffer)[0] === 1 ? 1 : 0;      // position of the leading 32 bits

  function cell(c2) {
    real[0] = c2;
    const k = (word[HIGH] >>> (20 - SUB)) - OFFSET + 1;
    return k > 0 ? k : 0;
  }
  function spatialFactor(c2, d, rMin) {
    let r = 2 * Math.asin(Math.min(1, 0.5 * Math.sqrt(c2)));
    r *= RADIUS_M;
    return Math.pow(r < rMin ? rMin : r, d);
  }
  function lowerTable(d, rMin) {
    const table = new Float64Array(CELLS);
    table[0] = rMin > 0 ? Math.pow(rMin, d) * DEFLATE : 0;
    for (let k = 1; k < CELLS; k++) {
      word[HIGH] = (k - 1 + OFFSET) << (20 - SUB);
      word[1 - HIGH] = 0;
      table[k] = Math.max(table[k - 1], spatialFactor(real[0], d, rMin) * DEFLATE);
    }
    return table;
  }

  function prepare(catalogue, w) {
    const n = catalogue.time.length, t = new Float64Array(n), f = new Float64Array(n);
    const p = [new Float64Array(n), new Float64Array(n), new Float64Array(n)], rad = Math.PI / 180;
    for (const name of ['latitude', 'longitude', 'magnitude']) {
      if (catalogue[name].length !== n) throw new RangeError('all columns must have the same length');
    }
    for (let i = 0; i < n; i++) {
      const lat = catalogue.latitude[i] * rad, lon = (catalogue.longitude[i] === -180 ? 180 : catalogue.longitude[i]) * rad;
      t[i] = catalogue.time[i] - catalogue.time[0];
      if (t[i] > Number.MAX_SAFE_INTEGER) throw new RangeError('time span exceeds 2^53 ticks');
      f[i] = Math.pow(10, -w * catalogue.magnitude[i]);
      p[0][i] = Math.cos(lat) * Math.cos(lon);
      p[1][i] = Math.cos(lat) * Math.sin(lon);
      p[2][i] = Math.sin(lat);
      if (!Number.isFinite(t[i] + f[i] + p[0][i] + p[1][i] + p[2][i]) || !(f[i] > 0)) {
        throw new RangeError(`missing or non-finite value in event ${i}`);
      }
      if (Math.abs(catalogue.latitude[i]) > 90 || Math.abs(catalogue.longitude[i]) > 360) {
        throw new RangeError(`coordinates out of range in event ${i}`);
      }
      if (i && t[i] < t[i - 1]) throw new RangeError('events must be sorted by time');
    }
    return {n, t, f, p};
  }

  /* Reorder order[lo..hi) so that position nth is in place under (value, index). */
  function select(order, value, lo, hi, nth) {
    const less = (a, b) => value[a] < value[b] || (value[a] === value[b] && a < b);
    while (hi - lo > 1) {
      const a = order[lo], b = order[(lo + hi) >> 1], c = order[hi - 1];
      const pivot = less(a, b) ? (less(b, c) ? b : less(a, c) ? c : a) : (less(a, c) ? a : less(b, c) ? c : b);
      let i = lo, j = hi - 1;
      while (i <= j) {
        while (less(order[i], pivot)) i++;
        while (less(pivot, order[j])) j--;
        if (i <= j) {
          const swap = order[i];
          order[i++] = order[j];
          order[j--] = swap;
        }
      }
      if (nth <= j) hi = j + 1;
      else if (nth >= i) lo = i;
      else return;
    }
  }

  /* Median splits on the widest side; coincident points are split by age. Children of k: 2k+1, 2k+2. */
  function build(events, leaf) {
    const {n, t, f, p} = events;
    let depth = 0;
    while (Math.ceil(n / (1 << depth)) > leaf) depth++;
    const nodes = (2 << depth) - 1, first = (1 << depth) - 1;
    const order = Int32Array.from({length: n}, (_, i) => i), leafOf = new Int32Array(n), oldest = new Int32Array(nodes);
    const start = new Int32Array(nodes), stop = new Int32Array(nodes), box = new Float64Array(6 * nodes);
    const place = new Float64Array(3 * n), mark = new Float64Array(3 * n);             // see read_backwards() in tree.py
    stop[0] = n;
    for (let k = 0; k < nodes; k++) {
      const lo = start[k], hi = stop[k];
      let low = n, side = 0, wide = -1;
      for (let o = lo; o < hi; o++) low = Math.min(low, order[o]);
      oldest[k] = low;
      for (let q = 0; q < 3; q++) {
        let least = Infinity, most = -Infinity;
        const value = p[q];
        for (let o = lo; o < hi; o++) {
          const v = value[order[o]];
          if (v < least) least = v;
          if (v > most) most = v;
        }
        box[6 * k + q] = least;
        box[6 * k + q + 3] = most;
        if (most - least > wide) { wide = most - least; side = q; }
      }
      if (k < first) {
        const mid = lo + ((hi - lo + 1) >> 1);
        if (wide > 0) select(order, p[side], lo, hi, mid);
        else order.subarray(lo, hi).sort();
        start[2 * k + 1] = lo; stop[2 * k + 1] = mid;
        start[2 * k + 2] = mid; stop[2 * k + 2] = hi;
      } else {
        order.subarray(lo, hi).sort();
        for (let o = lo, least = Infinity; o < hi; o++) {
          const j = order[o];
          leafOf[j] = k;
          least = Math.min(least, f[j]);
          place[3 * o] = p[0][j]; place[3 * o + 1] = p[1][j]; place[3 * o + 2] = p[2][j];
          mark[3 * o] = t[j]; mark[3 * o + 1] = f[j]; mark[3 * o + 2] = least;
        }
      }
    }
    return {nodes, first, start, box, oldest, order, leafOf, place, mark};
  }

  /* Add an event at least as recent as every entry of node k; see insert() in tree.py. */
  function insert(time, weight, size, cap, k, tj, fj) {
    const b = k * cap;
    let c = size[k];
    while (c > 0 && weight[b + c - 1] >= fj) c--;
    if (c < cap) {
      time[b + c] = tj;
      weight[b + c] = fj;
      size[k] = c + 1;
      return;
    }
    let drop = cap - 1, least = fj / weight[b + cap - 1];
    for (let e = 0; e < cap - 1; e++) {
      let loss = weight[b + e + 1] / weight[b + e];
      const lag = tj - time[b + e + 1];
      if (lag > 0) loss = Math.min(loss, (tj - time[b + e]) / lag);
      if (loss < least) { drop = e; least = loss; }
    }
    if (drop < cap - 1) {
      time[b + drop] = time[b + drop + 1];
      for (let e = drop + 1; e < cap - 1; e++) {
        time[b + e] = time[b + e + 1];
        weight[b + e] = weight[b + e + 1];
      }
      weight[b + cap - 1] = fj;
    }
    time[b + cap - 1] = tj;
  }

  function indexed(events, d, rMin, leaf, cap, eta, parent) {
    const {n, t, p} = events, [px, py, pz] = p, table = lowerTable(d, rMin);
    const {nodes, first, start, box, oldest, order, leafOf, place, mark} = build(events, leaf);
    const time = new Float64Array(nodes * cap), weight = new Float64Array(nodes * cap), size = new Int32Array(nodes);
    const active = new Int32Array(nodes);
    const nodeStack = new Int32Array(128), boundStack = new Float64Array(128), nearStack = new Float64Array(128);
    let pairs = 0, exact = 0, bounds = 0, s = 0;
    const lagAndWeight = (k, ti) => {
      let g = Infinity;
      for (let e = k * cap, end = e + size[k]; e < end; e++) {
        const v = (ti - time[e]) * weight[e];
        if (v < g) g = v;
      }
      return g;
    };
    const boxFactor = (k, x, y, z) => {
      const b = 6 * k;
      let dx = box[b] - x, dy = box[b + 1] - y, dz = box[b + 2] - z;
      if (dx < 0) { dx = x - box[b + 3]; if (dx < 0) dx = 0; }
      if (dy < 0) { dy = y - box[b + 4]; if (dy < 0) dy = 0; }
      if (dz < 0) { dz = z - box[b + 5]; if (dz < 0) dz = 0; }
      return table[cell(dx * dx + dy * dy + dz * dz)];
    };
    for (let i = 0; i < n; i++) {
      const ti = t[i], x = px[i], y = py[i], z = pz[i];
      while (s < i && t[s] < ti) {
        let k = leafOf[s];
        active[k]++;
        for (;;) {
          insert(time, weight, size, cap, k, t[s], events.f[s]);
          if (k === 0) break;
          k = (k - 1) >> 1;
        }
        s++;
      }
      let best = Infinity, parentIndex = -1, depth = 0, k = s > 0 ? 0 : -1, near = table[0];
      while (k >= 0) {
        if (k >= first) {
          for (let lo = start[k], o = lo + active[k] - 1; o >= lo; o--) {
            const q = 3 * o, lag = ti - mark[q], g = lag * mark[q + 1];
            if (lag * mark[q + 2] * near > best) break;
            pairs++;
            if (g * near > best) continue;
            const dx = place[q] - x, dy = place[q + 1] - y, dz = place[q + 2] - z;
            const c2 = dx * dx + dy * dy + dz * dz, low = g * table[cell(c2)];
            if (low < best || (low === best && order[o] < parentIndex)) {
              const value = g * spatialFactor(c2, d, rMin);
              exact++;
              if (value < best || (value === best && order[o] < parentIndex)) { best = value; parentIndex = order[o]; }
            }
          }
        } else {
          let a = 2 * k + 1, b = a + 1, la = lagAndWeight(a, ti), lb = lagAndWeight(b, ti), na = 0, nb = 0;
          bounds += 2;
          if (la < Infinity) { na = boxFactor(a, x, y, z); la *= na; }
          if (lb < Infinity) { nb = boxFactor(b, x, y, z); lb *= nb; }
          if (lb < la) {
            const node = a, bound = la, factor = na;
            a = b; la = lb; na = nb;
            b = node; lb = bound; nb = factor;
          }
          if (lb < best || (lb === best && lb < Infinity && oldest[b] < parentIndex)) {
            nodeStack[depth] = b;
            nearStack[depth] = nb;
            boundStack[depth++] = lb;
          }
          if (la < best || (la === best && la < Infinity && oldest[a] < parentIndex)) { k = a; near = na; continue; }
        }
        k = -1;
        while (depth > 0) {
          depth--;
          if (boundStack[depth] < best || (boundStack[depth] === best && oldest[nodeStack[depth]] < parentIndex)) {
            k = nodeStack[depth];
            near = nearStack[depth];
            break;
          }
        }
      }
      eta[i] = best;
      parent[i] = parentIndex;
    }
    return {pairs, exact_evaluations: exact, bound_tests: bounds};
  }

  function definition(events, d, rMin, eta, parent) {
    const {n, t, f, p} = events, [px, py, pz] = p;
    for (let i = 0; i < n; i++) {
      let best = Infinity, parentIndex = -1;
      for (let j = 0; j < i && t[j] < t[i]; j++) {
        const dx = px[j] - px[i], dy = py[j] - py[i], dz = pz[j] - pz[i];
        const value = (t[i] - t[j]) * f[j] * spatialFactor(dx * dx + dy * dy + dz * dz, d, rMin);
        if (value < best) { best = value; parentIndex = j; }
      }
      eta[i] = best;
      parent[i] = parentIndex;
    }
    return {};
  }

  /**
   * Parent of every event of a catalogue sorted by time.
   * @param {{time: ArrayLike<number>, latitude: ArrayLike<number>, longitude: ArrayLike<number>, magnitude: ArrayLike<number>}} catalogue
   *        time in ticks (integers whose span is below 2^53 are differenced exactly)
   * @param {{d?: number, w?: number, rMin?: number, tick?: number, method?: 'index'|'definition', leaf?: number, cap?: number}} [options]
   *        rMin in metres; tick in seconds (default one microsecond)
   * @returns {{parent: Int32Array, eta: Float64Array, info: object}} parent is -1 without an earlier event; eta in s m^d 10^(-w m)
   */
  function findParents(catalogue, options = {}) {
    const {d = 1.6, w = 1, rMin = 0, tick = 1e-6, method = 'index', leaf = LEAF, cap = CAP} = options;
    if (!(d > 0 && d <= 3) || !(rMin >= 0) || !(leaf >= 1) || !(cap >= 1) || !Number.isInteger(cap)) {
      throw new RangeError('require 0 < d <= 3, rMin >= 0, leaf >= 1 and an integer cap >= 1');
    }
    if (method !== 'index' && method !== 'definition') throw new RangeError(`unknown method ${method}`);
    const events = prepare(catalogue, w), eta = new Float64Array(events.n).fill(Infinity), parent = new Int32Array(events.n).fill(-1);
    const info = events.n === 0 ? {} : method === 'index'
      ? indexed(events, d, rMin, leaf, cap, eta, parent) : definition(events, d, rMin, eta, parent);
    for (let i = 0; i < events.n; i++) eta[i] *= tick;
    return {parent, eta, info: {method, ...info}};
  }
  const log10EtaYearsKm = (eta, d) => Math.log10(eta) - Math.log10(YEAR_S) - 3 * d;

  const api = {findParents, log10EtaYearsKm, LEAF, CAP, RADIUS_M, YEAR_S, _internal: {cell, spatialFactor, lowerTable, CELLS}};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.ExactParent = api;
})(typeof self !== 'undefined' ? self : globalThis);
