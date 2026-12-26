'use strict';
// node cell.cjs <catalogue.bin> <index|definition> <repetitions>
const fs = require('node:fs'), path = require('node:path');
const engine = require(path.join(__dirname, '..', 'js', 'exact-parent.js')), {measure} = require('./measure.js');
const file = fs.readFileSync(process.argv[2]);
const buffer = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);
process.stdout.write(JSON.stringify(measure(engine, buffer, process.argv[3], Number(process.argv[4]))));
