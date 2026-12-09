// Verificações do simulador de relações (Etapa 04): sem JavaScript e com a estrutura esperada.
// Uso: node simulacao-relacoes/tests/check.mjs
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const aqui = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(aqui, '..', 'index.html'), 'utf8');
let falhas = 0;
const ok = (cond, msg) => { console.log(`${cond ? 'ok  ' : 'FALHA'} ${msg}`); if (!cond) falhas++; };
const conta = (re) => (html.match(re) || []).length;

ok(!/<script\b/i.test(html), 'nenhuma tag <script>');
ok(!/\son[a-z]+\s*=/i.test(html), 'nenhum atributo on* (onclick, onsubmit...)');
ok(!/javascript:/i.test(html), 'nenhum link javascript:');
ok(conta(/<input class="par" type="checkbox"/g) === 17 * 17, 'matriz com 17 × 17 pares');
ok(conta(/<label class="no /g) === 17, '17 equipamentos no desenho');
ok(conta(/ checked aria-label="Seta de/g) === 13, 'começa com as 13 setas do fluxo da aula 11');
for (const id of ['st-r', 'st-s', 'st-a', 'st-t', 'st-op', 'st-ot', 'st-eq', 'classe'])
  ok(html.includes(`id="${id}"`), `carimbo tem #${id}`);
for (let n = 0; n <= 6; n++) ok(html.includes(`id="mis-${n}"`), `missão ${n} presente`);
ok(html.includes('type="reset"'), 'botão de restaurar (reset do formulário)');
ok(html.includes('data:font/woff2;base64,'), 'fonte embutida (funciona aberto do disco)');

if (falhas) { console.error(`\n${falhas} verificação(ões) falharam`); process.exit(1); }
console.log('\nTudo certo.');
