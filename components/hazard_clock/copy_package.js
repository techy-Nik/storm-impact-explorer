// After the build, copy the generated Python package to the repo root so app.py can `import storm_clock`.
const fs = require('fs');
const path = require('path');

const src = path.join(__dirname, 'storm_clock');
const dest = path.join(__dirname, '..', '..', 'storm_clock');
fs.copyFileSync(path.join(__dirname, 'python', '__init__.py'), path.join(src, '__init__.py'));
fs.rmSync(dest, {recursive: true, force: true});
fs.cpSync(src, dest, {recursive: true});
console.log('copied', src, '->', dest);
