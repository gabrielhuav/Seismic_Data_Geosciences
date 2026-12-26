'use strict';
// Small inputs whose results are worked out by hand, for errors that the index and the definition of exact-parent.js would share.
//     node research/exact_parent_search/tests/test_small_cases.cjs
const assert = require('node:assert/strict');
const {findParents, log10EtaYearsKm, _internal: {cell, spatialFactor, lowerTable}} = require('../js/exact-parent.js');
const near = (a, b, words) => assert.ok(Math.abs(a / b - 1) < 1e-12, `${words}: ${a} ${b}`);

// 60 degrees north and 90 degrees of longitude apart: the cosine of the arc is 3/4
const pair = {time: [0, 1e6], latitude: [60, 60], longitude: [0, 90], magnitude: [2, 5]};
near(findParents(pair, {d: 1.6}).eta[1], (6367300 * Math.acos(0.75)) ** 1.6 / 100, 'proximity');
near(findParents(pair, {d: 1.6, tick: 1e-3}).eta[1], 1000 * (6367300 * Math.acos(0.75)) ** 1.6 / 100, 'milliseconds');
near(findParents(pair, {d: 2, w: 0.5, rMin: 1e7}).eta[1], 1e14 / 10, 'floor and exponent of the magnitude');
near(10 ** log10EtaYearsKm(31557600 * 1000 ** 1.6, 1.6), 1, 'one year and one kilometre');

// one antimeridian
assert.equal(findParents({time: [0, 1], latitude: [10, 10], longitude: [180, -180], magnitude: [1, 1]}).eta[1], 0);

// simultaneous equal events at the same distance north and south: the first of the catalogue is the parent
for (const latitude of [[1, -1, 0], [-1, 1, 0]]) {
  for (const options of [{leaf: 1}, {leaf: 2}, {leaf: 3}, {method: 'definition'}]) {
    assert.equal(findParents({time: [0, 0, 1], latitude, longitude: [0, 0, 0], magnitude: [1, 1, 1]}, options).parent[2], 0);
  }
}

// weights near 1e-314 have few digits: the margin of the table is lost, and the bound of a node equals the eta of its events, which are
// simultaneous and lie at distinct places nearer than the floor, in every order
const orders = n => n ? orders(n - 1).flatMap(p => Array.from({length: n}, (_, k) => [...p.slice(0, k), n - 1, ...p.slice(k)])) : [[]];
for (const order of [2, 3, 4].flatMap(orders)) {
  const last = order.length, equal = value => Array(last + 1).fill(value);
  const small = {time: equal(0).fill(1, last), latitude: [...order.map(k => k * 1e-6), 0], longitude: equal(0), magnitude: equal(3.14)};
  for (const leaf of [1, 2]) assert.equal(findParents(small, {w: 100, rMin: 10, leaf}).parent[last], 0, `${order}`);
}

// in a single leaf, whose distance bound is zero, every earlier event is read
const n = 50, time = Array.from({length: n}, (_, i) => i);
const line = {time, latitude: time.map(i => i / 9), longitude: time, magnitude: time.map(i => i % 3)};
assert.equal(findParents(line, {leaf: n}).info.pairs, n * (n - 1) / 2);
// with one epicentre and a floor the bound is not zero: small events are skipped without computing their distance, but they are read, because the
// first event of all is the largest
const place = {time, latitude: time.map(() => 35), longitude: time.map(() => 20), magnitude: time.map(i => i ? 1 : 9)};
const read = findParents(place, {leaf: n, rMin: 10});
assert.equal(read.info.pairs, n * (n - 1) / 2);
assert.ok(read.info.exact_evaluations < 2 * n);
assert.ok(read.parent.every((p, i) => p === (i ? 0 : -1)));

// the margin of the table, and the right cell
const table = lowerTable(1.6, 0);
for (let e = -80; e <= 2; e++) assert.ok(table[cell(2 ** e)] <= spatialFactor(2 ** e, 1.6, 0) * (1 - 2 ** -41));
for (let e = -79; e <= 2; e++) assert.ok(table[cell(2 ** e)] >= spatialFactor(2 ** e, 1.6, 0) * (1 - 2 ** -39));

assert.throws(() => findParents({time: [0, 1], latitude: [0, 0], longitude: [0, 361], magnitude: [1, 1]}), RangeError);
console.log('exact-parent.js: small cases passed');
