// Exercise the same layout, pin, lining, inertia and reset contracts as 424.
const fs = require('node:fs'), path = require('node:path');
const src = fs.readFileSync(path.join(__dirname, 'test424.cjs'), 'utf8');
const test = src.replace("const version='424'", "const version='425'");
if (test === src) throw Error('Missing test kernel selector');
Function('require', '__dirname', test)(require, __dirname);
