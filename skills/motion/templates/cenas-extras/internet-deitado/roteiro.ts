// TEXTO NA TELA. tipo fina = serifada inclinada (ligação); grande = condensada gigante (palavra-chave).
// ate = segundo em que o bloco sai; voa = sai crescendo na direção da câmera; left = alinhado à esquerda.
export type P = { x: string; em: number };
export type Bloco = {
  tipo: "fina" | "grande" | "ano"; palavras: P[]; ate: number; top: number; left?: number; tam: number; cor?: string; voa?: boolean;
};

// tempo de cada palavra, medido na narração (já com o meio segundo de entrada)
const v = (s: string, ...em: number[]): P[] => s.split(" ").map((x, i) => ({ x, em: em[i] - 0.05 }));
export const BLOCOS: Bloco[] = [
  { tipo: "fina", palavras: v("A primeira mensagem da internet", 0.56, 0.62, 1.16, 1.74, 1.88), ate: 2.85, top: 790, tam: 108 },
  { tipo: "grande", palavras: v("FALHOU", 3.13), ate: 3.8, top: 350, tam: 330, voa: true, cor: "#ffe3df" },
  { tipo: "fina", palavras: v("era pra ser", 4.05, 4.15, 4.28), ate: 5.45, top: 105, tam: 100 },
  { tipo: "fina", palavras: v("só chegaram", 5.79, 5.91), ate: 7.7, top: 60, tam: 100 },
  { tipo: "grande", palavras: v("DUAS LETRAS", 6.77, 7.05), ate: 7.7, top: 780, tam: 180 },
  { tipo: "fina", palavras: v("mais de", 8.27, 8.33), ate: 11.85, top: 225, tam: 96 },
  { tipo: "grande", palavras: v("5 DÉCADAS", 8.39, 8.72), ate: 11.85, top: 405, tam: 250 },
  { tipo: "fina", palavras: v("e essa ideia nunca parou", 10.02, 10.12, 10.42, 10.99, 11.26), ate: 11.85, top: 735, tam: 92 },
  { tipo: "grande", palavras: v("BILHÕES", 17.34), ate: 20.75, top: 225, left: 130, tam: 212 },
  { tipo: "fina", palavras: v("de pessoas", 17.55, 17.71), ate: 20.75, top: 520, left: 136, tam: 100 },
  { tipo: "fina", palavras: v("um planeta inteiro", 18.45, 18.61, 19.19), ate: 20.75, top: 640, left: 136, tam: 100 },
  { tipo: "grande", palavras: v("CONECTADO", 19.85), ate: 20.75, top: 785, left: 130, tam: 150, cor: "#ffc79a" },
  { tipo: "fina", palavras: v("E tudo começou… com um", 21.29, 21.58, 21.85, 22.93, 23.05), ate: 25.1, top: 275, tam: 96 },
  { tipo: "grande", palavras: v("ERRO", 23.17), ate: 25.1, top: 440, tam: 330, cor: "#ff5a50" },
];
