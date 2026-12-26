'use strict';
// node published_engines.cjs <inputs_x_y.json> <source>: parents of the engine published with the browser application (2026.11.19-r3)
const fs = require('node:fs'), path = require('node:path');
const engine = require(path.join(__dirname, '..', '..', '..', 'system', 'dist', 'sequences', 'nearest-parent.js'));
const file = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), {d, w, q} = file.parameters;
const got = engine.search(file.sources[process.argv[3]], {d, w, q, backend: 'kd'});
process.stdout.write(JSON.stringify({parent: [...got.parent], eta: [...got.eta].map(v => Number.isFinite(v) ? v : null), ms: got.metadata.total_ms}));
