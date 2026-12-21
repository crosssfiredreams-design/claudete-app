// Roda um JS direto na aba do Studio pelo CDP cru (sem playwright). node cdp_eval.mjs "<expressão>" [--frente]
const expr = process.argv[2];
const lista = await (await fetch('http://127.0.0.1:9333/json/list')).json();
const alvo = lista.find((t) => t.type === 'page' && t.url.includes('studio.youtube.com'));
const ws = new WebSocket(alvo.webSocketDebuggerUrl);
await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
let n = 0;
const chamar = (method, params = {}, ms = 30000) => new Promise((res) => {
  const id = ++n;
  const fim = setTimeout(() => res({ timeout: method }), ms);
  ws.addEventListener('message', function h(m) { const d = JSON.parse(m.data); if (d.id === id) { clearTimeout(fim); ws.removeEventListener('message', h); res(d); } });
  ws.send(JSON.stringify({ id, method, params }));
});
if (process.argv.includes('--frente')) {
  console.log('frente', JSON.stringify(await chamar('Page.bringToFront', {}, 10000)));
  await chamar('Emulation.setFocusEmulationEnabled', { enabled: true }, 10000);
  await chamar('Page.setWebLifecycleState', { state: 'active' }, 10000);
}
const r = await chamar('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
console.log(JSON.stringify(r.result?.result?.value ?? r, null, 1));
ws.close();
