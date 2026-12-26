/* Shared by Node (cell.cjs) and the browser page: read an exported catalogue, run the engine, compare with Python. */
(function (root) {
  'use strict';
  function read(buffer) {
    const view = new DataView(buffer), size = view.getUint32(0, true);
    const header = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, size)));
    const n = header.events, column = k => new Float64Array(buffer, 4 + size + 8 * n * k, n);
    return {header, catalogue: {time: column(0), latitude: column(1), longitude: column(2), magnitude: column(3)}, python: column(4)};
  }
  /* 64 bits (FNV-1a with two seeds) over the bits of all the parents and proximities, to compare one run with another. */
  function digest(...arrays) {
    let a = 0x811c9dc5, b = 0x050c5d1f;
    for (const array of arrays) {
      for (const word of new Uint32Array(array.buffer, array.byteOffset, array.byteLength / 4)) {
        a = Math.imul(a ^ word, 0x01000193);
        b = Math.imul(b ^ word ^ (a >>> 15), 0x01000193);
      }
    }
    return [a, b].map(v => (v >>> 0).toString(16).padStart(8, '0')).join('');
  }
  function measure(engine, buffer, method, repetitions) {
    const {header, catalogue, python} = read(buffer), {d, w, rMin, tick} = header;
    const few = {};
    for (const name of Object.keys(catalogue)) few[name] = catalogue[name].subarray(0, 3000);
    engine.findParents(few, {d, w, rMin, tick, method});                           // compile before the clock starts
    const seconds = [];
    let got;
    for (let k = 0; k < repetitions; k++) {
      const begin = performance.now();
      got = engine.findParents(catalogue, {d, w, rMin, tick, method});
      seconds.push((performance.now() - begin) / 1000);
    }
    let different = 0;
    for (let i = 0; i < header.events; i++) {
      different += got.parent[i] !== python[i] ? 1 : 0;
    }
    return {...header, method, seconds, info: got.info, different_from_python: different, digest: digest(got.parent, got.eta)};
  }
  const api = {read, measure, digest};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.ParentMeasure = api;
})(typeof self !== 'undefined' ? self : globalThis);
