// Teste 2: aviso preso SEM nenhum programa conectado (como quando o usuário via o "Recarregar site?") → destravarAvisos fecha
import { destravarAvisos, trocarAbasPresas } from './navegador.mjs';
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const nova = await (await fetch('http://127.0.0.1:9333/json/new?about:blank', { method: 'PUT' })).json();
const ws = new WebSocket(nova.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const cmd = (method, params = {}) => ws.send(JSON.stringify({ id: ++id, method, params }));
cmd('Runtime.evaluate', { expression: `window.onbeforeunload=e=>{e.preventDefault();e.returnValue='x'}; 1`, userGesture: true });
await esperar(500);
cmd('Page.reload');
await esperar(1500);
ws.close();
// confere se a aba travou
const ws2 = new WebSocket(nova.webSocketDebuggerUrl);
await new Promise((r) => (ws2.onopen = r));
const resp = new Promise((r) => (ws2.onmessage = (m) => r(true)));
ws2.send(JSON.stringify({ id: 1, method: 'Runtime.evaluate', params: { expression: '1' } }));
console.log('aba respondendo antes?', await Promise.race([resp, esperar(3000).then(() => false)]));
ws2.close();
console.log('avisos fechados pelo comando:', await destravarAvisos());
console.log('abas presas trocadas:', await trocarAbasPresas());
await esperar(1500);
const restam = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).some((t) => t.id === nova.id);
console.log('aba presa ainda existe?', restam);
if (restam) await fetch(`http://127.0.0.1:9333/json/close/${nova.id}`);
