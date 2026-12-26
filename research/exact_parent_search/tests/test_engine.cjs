'use strict';
// Identity of the JavaScript index with the definition on inputs that break an incorrect bound or tie rule.
//     node research/exact_parent_search/tests/test_engine.cjs
const assert = require('node:assert/strict');
const {findParents, _internal: {cell, spatialFactor, lowerTable, CELLS}} = require('../js/exact-parent.js');

let seed = 20261221;
const random = () => {                                       // mulberry32
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const make = (n, f) => Array.from({length: n}, (_, i) => f(i));
const between = (a, b) => a + (b - a) * random();
const pick = values => values[Math.floor(random() * values.length)];

function* catalogues(n) {
  const time = make(n, () => Math.floor(random() * 1e15)).sort((a, b) => a - b);
  const latitude = make(n, () => between(30, 38)), longitude = make(n, () => between(-122, -113));
  const magnitude = make(n, () => Math.round((1 - Math.log(1 - random()) * 0.43) * 10) / 10);
  const base = {time, latitude, longitude, magnitude};
  yield ['uniform', base];
  yield ['many equal times', {...base, time: make(n, () => Math.floor(random() * n / 3) * 1e6).sort((a, b) => a - b)}];
  yield ['all times equal', {...base, time: make(n, () => 5)}];
  yield ['few epicentres', {...base, latitude: latitude.map(Math.round), longitude: longitude.map(Math.round)}];
  yield ['one epicentre', {...base, latitude: make(n, () => 35), longitude: make(n, () => -117)}];
  yield ['magnitudes decrease', {...base, magnitude: make(n, i => 8 - 8 * i / n)}];
  yield ['extreme magnitudes', {...base, magnitude: make(n, () => between(-3, 9.5))}];
  yield ['antimeridian', {...base, longitude: make(n, () => (between(170, 190) + 180) % 360 - 180)}];
  yield ['poles', {...base, latitude: make(n, () => pick([-90, 90, 0, 89.999999])), longitude: make(n, () => pick([-180, 180, 0, 90]))}];
  yield ['metres apart', {...base, latitude: make(n, () => 35 + Math.floor(random() * 4) * 1e-5), longitude: make(n, () => -117)}];
}

let checks = 0;
for (const n of [0, 1, 2, 33, 1200]) {
  for (const [name, catalogue] of catalogues(n)) {
    for (const options of [{}, {w: 0}, {w: 1.5, d: 2.3}, {d: 1, rMin: 10}]) {
      const truth = findParents(catalogue, {...options, method: 'definition'});
      for (const shape of [{}, {leaf: 1, cap: 1}, {leaf: 3, cap: 2}, {leaf: 8, cap: 64}]) {
        const got = findParents(catalogue, {...options, ...shape});
        assert.deepEqual(got.parent, truth.parent, `${name} n=${n} ${JSON.stringify({...options, ...shape})}`);
        assert.deepEqual(got.eta, truth.eta, `${name} n=${n} ${JSON.stringify({...options, ...shape})}`);
        checks++;
      }
    }
  }
}
for (const d of [0.5, 1.6, 3]) {
  for (const rMin of [0, 10]) {
    const table = lowerTable(d, rMin);
    assert.equal(table.length, CELLS);
    for (let k = 1; k < CELLS; k++) assert.ok(table[k] >= table[k - 1]);
    for (let k = 0; k < 200000; k++) {
      const c2 = 2 ** between(-90, 2);
      assert.ok(table[cell(c2)] <= spatialFactor(c2, d, rMin));
    }
  }
}
const small = {time: [0, 1], latitude: [0, 0], longitude: [0, 1], magnitude: [1, 1]};
for (const [catalogue, options] of [[{...small, time: [1, 0]}, {}], [{...small, magnitude: [1, NaN]}, {}], [{...small, latitude: [1]}, {}], [{...small, latitude: [1, 91]}, {}],
  [{...small, time: [-9e15, 9e15]}, {}], [small, {d: 0}], [small, {d: 3.1}], [small, {cap: 2.5}], [small, {method: 'guess'}]]) assert.throws(() => findParents(catalogue, options), RangeError);
console.log(`exact-parent.js: ${checks} comparisons with the definition, table bounds and input checks passed`);
