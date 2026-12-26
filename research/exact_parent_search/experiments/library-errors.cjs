'use strict';
// Arguments and values of Math.asin and Math.pow in the distance factor, for library_errors.py.   node library-errors.cjs <in> <out>
const fs = require('node:fs');
const {RADIUS_M} = require('../js/exact-parent.js');
const bytes = fs.readFileSync(process.argv[2]), [d, ...c2] = new Float64Array(bytes.buffer, bytes.byteOffset, bytes.length / 8);
const n = c2.length, out = new Float64Array(4 * n);
function factor(i) {
  const half = Math.min(1, 0.5 * Math.sqrt(c2[i])), asin = Math.asin(half);
  let r = 2 * asin;
  r *= RADIUS_M;
  out[i] = half; out[n + i] = asin; out[2 * n + i] = r; out[3 * n + i] = Math.pow(r, d);
}
for (let i = 0; i < n; i++) factor(i);
fs.writeFileSync(process.argv[3], Buffer.from(out.buffer));
