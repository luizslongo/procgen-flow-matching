// Gera o PDF do relatório técnico a partir de docs/RELATORIO.md (Markdown → HTML → PDF com Chrome headless).
// Uso: node ferramentas/relatorio.mjs   (MARKED_JS=<marked.esm.js> CHROME=<navegador>)
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const RAIZ = resolve(HERE, '..');
const DOCS = join(RAIZ, 'docs');
const SAIDA = join(RAIZ, 'DSM4_ChunkLink_LuizSlongo_relatorio.pdf');
const MARKED = process.env.MARKED_JS ?? resolve(RAIZ, '..', 'DSM1', 'ferramentas', 'node_modules', 'marked', 'lib', 'marked.esm.js');
if (!existsSync(MARKED)) throw new Error(`marked.esm.js não encontrado em ${MARKED}; defina MARKED_JS`);
const { marked } = await import(pathToFileURL(MARKED).href);

const inWsl = process.platform === 'linux' && existsSync('/mnt/c/Windows');
const nativo = (p) => (inWsl ? execFileSync('wslpath', ['-w', p]).toString().trim() : p);
const url = (p) => (inWsl ? 'file:///' + nativo(p).replace(/\\/g, '/') : 'file://' + p);
const chrome = process.env.CHROME ?? [
  '/mnt/c/Program Files/Google/Chrome/Application/chrome.exe', '/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((c) => existsSync(c));
if (!chrome) throw new Error('Chrome/Edge não encontrado; defina CHROME=<caminho>');

// O HTML fica em docs/ para que os caminhos relativos das figuras continuem válidos.
const html = join(DOCS, '.relatorio.html');
const perfil = join(DOCS, '.relatorio-perfil');
mkdirSync(perfil, { recursive: true });
const corpo = marked.parse(readFileSync(join(DOCS, 'RELATORIO.md'), 'utf8'));
writeFileSync(html, `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>ChunkLink — relatório DSM4</title>
<style>${readFileSync(join(HERE, 'relatorio.css'), 'utf8')}</style></head><body>${corpo}</body></html>`);
try {
  execFileSync(chrome, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${nativo(perfil)}`,
    '--virtual-time-budget=5000', '--no-pdf-header-footer', `--print-to-pdf=${nativo(SAIDA)}`, url(html)], { stdio: 'pipe' });
} finally {
  rmSync(html, { force: true });
  rmSync(perfil, { recursive: true, force: true });
}
console.log(`→ ${SAIDA}`);
