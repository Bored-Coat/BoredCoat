// Runs the G-code generator embedded in index.html on a list of settings.
// Usage: node run_page_generator.mjs <index.html> <settings.json> <out.json>
import fs from 'node:fs';

const [, , htmlPath, cfgPath, outPath] = process.argv;
const html = fs.readFileSync(htmlPath, 'utf8');
const src = html.split('// <generator>')[1].split('// </generator>')[0];
const G = new Function(src + '\nreturn BilayerGen;')();

const out = JSON.parse(fs.readFileSync(cfgPath, 'utf8')).map(c => {
  const v = G.validate(c);
  if (v.errors.length) return { invalid: v.errors };
  try { return { gcode: G.generate(c).gcode }; } catch (e) { return { error: String(e.message || e) }; }
});
fs.writeFileSync(outPath, JSON.stringify(out));
