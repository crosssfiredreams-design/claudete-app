// TEXTO NA TELA. tipo fina = serifada inclinada (ligação); grande = condensada gigante (palavra-chave).
// ate = segundo em que o bloco sai; voa = sai crescendo na direção da câmera; left = alinhado à esquerda.
export type P = { x: string; em: number };
export type Bloco = {
  tipo: "fina" | "grande" | "ano"; palavras: P[]; ate: number; top: number; left?: number; tam: number; cor?: string; voa?: boolean;
};

// tempo de cada palavra, medido na narração (já com o meio segundo de entrada)
const v = (s: string, ...em: number[]): P[] => s.split(" ").map((x, i) => ({ x, em: em[i] - 0.05 }));
export const BLOCOS: Bloco[] = [
  { tipo: "fina", palavras: v("E se o segredo", 0.55, 0.63, 0.72, 0.82), ate: 1.25, top: 760, tam: 104 },
  { tipo: "fina", palavras: v("não for", 1.3, 1.48), ate: 3.35, top: 110, tam: 92 },
  { tipo: "grande", palavras: v("ADIVINHAR", 1.74), ate: 3.35, top: 235, tam: 215, voa: true },
  { tipo: "fina", palavras: v("o que vem depois", 2.32, 2.42, 2.6, 2.91), ate: 3.35, top: 860, tam: 92 },
  { tipo: "fina", palavras: v("mas saber", 3.79, 3.93), ate: 6.55, top: 90, tam: 92 },
  { tipo: "grande", palavras: v("SE ADAPTAR", 4.24, 4.38), ate: 6.55, top: 215, tam: 225, voa: true },
  { tipo: "fina", palavras: v("quando tudo muda", 5.05, 5.62, 5.97), ate: 6.55, top: 520, tam: 92 },
  { tipo: "fina", palavras: v("mais de", 7.12, 7.24), ate: 10.35, top: 225, tam: 96 },
  { tipo: "grande", palavras: v("4 DÉCADAS", 7.4, 7.72), ate: 10.35, top: 405, tam: 250 },
  { tipo: "fina", palavras: v("de história em um só lugar", 8.38, 8.5, 9.2, 9.4, 9.55, 9.75), ate: 10.35, top: 735, tam: 92 },
  { tipo: "grande", palavras: v("24/7", 15.18), ate: 18.6, top: 290, left: 150, tam: 300 },
  { tipo: "fina", palavras: v("mercados que", 16.92, 17.4), ate: 18.6, top: 670, left: 156, tam: 100 },
  { tipo: "fina", palavras: v("nunca dormem", 17.6, 17.95), ate: 18.6, top: 770, left: 156, tam: 100 },
  { tipo: "fina", palavras: v("Senhoras e senhores…", 18.98, 19.42, 19.55), ate: 23.1, top: 275, tam: 88 },
  { tipo: "grande", palavras: v("A SUA HISTÓRIA", 20.78, 20.9, 21.15), ate: 23.1, top: 460, tam: 240 },
];
