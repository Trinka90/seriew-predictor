// Rendering delle nuove diciture senza dipendenze browser.
// Eseguire: node tests/test_cup_ui.cjs
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '../docs/index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
// Compilazione dell'intero script, rendering delle sole funzioni interessate.
new vm.Script(script);
const context = vm.createContext({});
vm.runInContext(script.slice(script.indexOf('const esc ='), script.indexOf('const pc =')) +
                script.slice(script.indexOf('function cupContext('), script.indexOf('function detail(')), context);
function render(m) { context.m = m; return vm.runInContext('cupContext(m)', context); }
assert.equal(render({coppa: false}), '');
const legacy = render({coppa: true});
assert.match(legacy, /90 minuti/);
assert.match(legacy, /Fase non disponibile/);
assert.match(legacy, /Qualificazione: probabilità non calcolata/);
const final = render({coppa: true, contesto_coppa: {fase: 'Finale', campo_neutro: true}});
assert.match(final, /Vincente del trofeo: probabilità non calcolata/);
assert.match(final, /Campo neutro: casa e ospite/);
const second = render({coppa: true, casa: 'Casa', ospite: 'Ospite', contesto_coppa: {
  fase: 'Semifinale', gara: 2, aggregato_prepartita: {casa: 0, ospite: 2},
  descrizione_fonte: '<img src=x onerror=alert(1)>', rilevato_il: '2026-11-09T20:00+00:00'
}});
assert.match(second, /Casa 0 – 2 Ospite/);
assert.match(second, /Casa parte in svantaggio/);
assert.ok(!second.includes('<img'));
assert.match(second, /&lt;img/);
const missing = render({coppa: true, contesto_coppa: {gara: 2}});
assert.match(missing, /Risultato dell’andata non disponibile/);
console.log('UI: sintassi completa e 5 scenari di rendering verificati');
