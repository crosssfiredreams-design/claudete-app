// ---------- 🎤 Ditado sem internet: imita o reconhecimento do navegador (start, stop, onresult, onerror, onend) ----------
// Assim as vírgulas, os comandos de voz e o Modo conversa do app.js funcionam iguais. Quem escuta é o Whisper baixado (offline.mjs).
// Grava enquanto você fala; na pausa, manda só aquela frase para o próprio computador escrever. Nada sai da máquina.
class DitadoOffline {
  static TAXA = 16000;
  constructor() { this.resultados = []; this.fila = Promise.resolve(); this.pendentes = 0; this.falando = false; this.ligado = false; }
  // ainda tem fala chegando ou sendo escrita? (o Modo conversa espera por isso antes de enviar)
  ocupado() { return this.falando || this.pendentes > 0; }
  async esperar() { for (let i = 0; i < 300 && this.pendentes; i++) await new Promise((r) => setTimeout(r, 100)); }
  async start() {
    if (this.ligado) return;
    this.ligado = true; this.resultados = []; const vez = (this.vez = (this.vez || 0) + 1);
    fetch('/api/ouvir/preparar', { method: 'POST' }).catch(() => {});
    try {
      const som = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 } });
      if (!this.ligado || vez !== this.vez) return som.getTracks().forEach((t) => t.stop());
      this.som = som; this.ctx = new (window.AudioContext || window.webkitAudioContext)(); await this.ctx.resume?.();
      const fonte = this.ctx.createMediaStreamSource(som), no = this.ctx.createScriptProcessor(4096, 1, 1);
      no.onaudioprocess = (e) => this.ouvirPedaco(new Float32Array(e.inputBuffer.getChannelData(0)), this.ctx.sampleRate);
      fonte.connect(no); no.connect(this.ctx.destination); // sem isto o navegador não manda o som; a saída fica muda
    } catch (e) { this.ligado = false; this.onerror?.({ error: e.name === 'NotFoundError' ? 'audio-capture' : 'not-allowed' }); this.onend?.(); }
  }
  // junta os pedaços da frase; 0,6 s de silêncio (ou 25 s seguidos) fecha a frase
  ouvirPedaco(p, taxa) {
    let s = 0; for (const x of p) s += x * x; const forca = Math.sqrt(s / p.length), dur = p.length / taxa;
    this.ruido = Math.min(0.02, this.ruido === undefined ? Math.min(forca, 0.005) : forca < this.ruido ? forca : this.ruido * 1.01 + 1e-6);
    const voz = forca > Math.max(0.006, this.ruido * 3);
    this.antes = this.antes || []; this.taxa = taxa;
    if (!this.falando) {
      this.antes.push(p); if (this.antes.length > 4) this.antes.shift(); // guarda o comecinho, senão a primeira sílaba some
      if (voz) { this.falando = true; this.frase = this.antes; this.antes = []; this.calado = 0; this.dura = dur; }
      return;
    }
    this.frase.push(p); this.dura += dur; this.calado = voz ? 0 : this.calado + dur;
    if (this.calado >= 0.6 || this.dura > 25) this.fechar();
  }
  fechar() {
    if (!this.falando) return;
    const wav = DitadoOffline.wav(this.frase, this.taxa), vez = this.vez; this.falando = false; this.frase = null; this.pendentes++;
    this.fila = this.fila.then(async () => {
      try {
        const r = await fetch('/api/ouvir', { method: 'POST', headers: { 'Content-Type': 'audio/wav' }, body: wav }), j = await r.json();
        if (!r.ok) throw new Error(j.erro || 'erro');
        // o ponto final de cada frase sai: quem pontua as pausas é a vírgula automática
        const t = String(j.texto || '').trim().replace(/(?<!\.)\.$/, ''); if (!t || vez !== this.vez) return;
        const res = [{ transcript: t }]; res.isFinal = true; this.resultados.push(res);
        this.onresult?.({ results: this.resultados });
      } catch (e) { console.error(e); this.stop(); this.onerror?.({ error: 'offline' }); }
    }).finally(() => { this.pendentes--; });
  }
  async stop() {
    if (!this.ligado) return;
    this.ligado = false; this.fechar(); this.antes = [];
    this.som?.getTracks().forEach((t) => t.stop()); this.ctx?.close?.().catch?.(() => {}); this.som = this.ctx = null;
    await this.fila; this.onend?.();
  }
  // pedaços do microfone → WAV simples (16 mil amostras por segundo, 1 canal), o formato que o Whisper usa
  static wav(pedacos, taxa) {
    const n = pedacos.reduce((a, p) => a + p.length, 0), tudo = new Float32Array(n); let o = 0; for (const p of pedacos) { tudo.set(p, o); o += p.length; }
    const passo = taxa / DitadoOffline.TAXA, m = Math.floor(n / passo), v = new DataView(new ArrayBuffer(44 + m * 2));
    const txt = (i, s) => [...s].forEach((c, k) => v.setUint8(i + k, c.charCodeAt(0)));
    txt(0, 'RIFF'); v.setUint32(4, 36 + m * 2, true); txt(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, DitadoOffline.TAXA, true); v.setUint32(28, DitadoOffline.TAXA * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); txt(36, 'data'); v.setUint32(40, m * 2, true);
    for (let i = 0; i < m; i++) { // média das amostras de cada passo: evita chiado ao diminuir a taxa
      const a = Math.floor(i * passo), b = Math.max(a + 1, Math.floor((i + 1) * passo)); let s = 0; for (let k = a; k < b; k++) s += tudo[k] || 0;
      v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s / (b - a))) * 32767, true);
    }
    return new Blob([v.buffer], { type: 'audio/wav' });
  }
}
