/* Publikuojama versija: node tools/build/build.cjs  ->  dist/index.html (šaltinis index.html nekeičiamas).
   Vieną kartą: cd tools/build && npm i terser@5 clean-css@5 */
const fs = require('fs'), path = require('path'), {minify} = require('terser'), CleanCSS = require('clean-css'), R = path.join(__dirname, '../..');
(async () => {
  let s = fs.readFileSync(R + '/index.html', 'utf8'); const n0 = s.length, out = [];
  const re = /<(script|style)([^>]*)>([\s\S]*?)<\/\1>/g; let m, last = 0;
  while ((m = re.exec(s))){
    out.push(s.slice(last, m.index)); last = re.lastIndex; let b = m[3];
    if (m[1] === 'script' && !/src=|application\/(ld\+)?json/.test(m[2]) && b.trim()){
      const r = await minify(b, {compress: {passes: 2, unused: true, dead_code: true, sequences: false}, mangle: true, format: {ascii_only: false, inline_script: true}}); b = r.code;
    } else if (m[1] === 'style'){ const r = new CleanCSS({level: {1: {all: false, removeWhitespace: true, specialComments: 0}}, inline: false}).minify(b); if (r.errors.length) throw new Error(r.errors.join()); b = r.styles; }
    out.push(`<${m[1]}${m[2]}>${b}</${m[1]}>`);
  }
  out.push(s.slice(last)); const o = out.join(''); if (o.includes('\u2014')) throw new Error('ilgasis brūkšnys');
  fs.mkdirSync(R + '/dist', {recursive: true}); fs.writeFileSync(R + '/dist/index.html', o); const gz = x => require('zlib').gzipSync(x).length;
  console.log('index.html', n0, '->', o.length, 'gzip', gz(s), '->', gz(o));
})().catch(e => { console.error(e); process.exit(1); });
