// TEXTO NA TELA (em pé, 1080x1920). tipo fina = serifada inclinada; grande = condensada gigante.
// ate = segundo em que o bloco sai; voa = sai crescendo na direção da câmera.
export type P = { x: string; em: number };
export type Bloco = {
  tipo: "fina" | "grande"; palavras: P[]; ate: number; top: number; left?: number; tam: number; cor?: string; voa?: boolean;
};

// tempo de cada palavra, medido na narração (já com o meio segundo de entrada)
const v = (s: string, ...em: number[]): P[] => s.split(" ").map((x, i) => ({ x, em: em[i] - 0.05 }));
const VERM = "#ff5a50", SOL = "#ffd9a0";
export const BLOCOS: Bloco[] = [
  { tipo: "fina", palavras: v("nessa madrugada", 3.07, 3.35), ate: 4.0, top: 700, tam: 128 },
  { tipo: "fina", palavras: v("o mundo quase", 4.28, 4.42, 4.88), ate: 5.6, top: 300, tam: 128 },
  { tipo: "grande", palavras: v("ACABOU", 5.17), ate: 5.6, top: 460, tam: 330, voa: true, cor: "#ffe3df" },
  { tipo: "fina", palavras: v("um satélite soviético", 6.13, 6.22, 6.75), ate: 8.2, top: 270, tam: 118 },
  { tipo: "fina", palavras: v("deu o alerta…", 7.42, 7.6, 7.66), ate: 8.2, top: 400, tam: 118 },
  { tipo: "grande", palavras: v("CINCO", 8.5), ate: 9.95, top: 170, tam: 300 },
  { tipo: "grande", palavras: v("MÍSSEIS", 9.08), ate: 9.95, top: 530, tam: 262, cor: VERM },
  { tipo: "fina", palavras: v("a caminho", 9.42, 9.5), ate: 9.95, top: 1500, tam: 128 },
  { tipo: "fina", palavras: v("no comando,", 10.5, 10.62), ate: 12.0, top: 250, tam: 112 },
  { tipo: "grande", palavras: v("UM HOMEM", 11.41, 11.55), ate: 12.0, top: 385, tam: 240 },
  { tipo: "grande", palavras: v("POUCOS", 12.29), ate: 13.2, top: 240, tam: 230 },
  { tipo: "grande", palavras: v("MINUTOS", 12.62), ate: 13.2, top: 520, tam: 230 },
  { tipo: "fina", palavras: v("e uma pergunta:", 13.44, 13.5, 13.72), ate: 15.0, top: 165, tam: 118 },
  { tipo: "grande", palavras: v("É REAL?", 14.53, 14.62), ate: 15.0, top: 400, tam: 320, voa: true },
  { tipo: "fina", palavras: v("ele decidiu:", 15.42, 15.65), ate: 17.7, top: 330, tam: 124 },
  { tipo: "grande", palavras: v("ALARME", 16.47), ate: 17.6, top: 560, tam: 330 },
  { tipo: "grande", palavras: v("FALSO", 17.02), ate: 17.6, top: 960, tam: 370 },
  { tipo: "fina", palavras: v("e era.", 17.92, 18.0), ate: 18.35, top: 830, tam: 190 },
  { tipo: "fina", palavras: v("o satélite só", 18.66, 18.8, 19.25), ate: 20.1, top: 260, tam: 122 },
  { tipo: "fina", palavras: v("tinha visto…", 19.42, 19.72), ate: 20.1, top: 395, tam: 122 },
  { tipo: "grande", palavras: v("O SOL", 20.32, 20.5), ate: 22.05, top: 230, tam: 380, cor: SOL },
  { tipo: "fina", palavras: v("refletido nas nuvens", 20.97, 21.55, 21.72), ate: 22.05, top: 1450, tam: 122 },
  { tipo: "grande", palavras: v("STANISLAV", 22.51), ate: 24.0, top: 320, tam: 230 },
  { tipo: "grande", palavras: v("PETROV", 23.2), ate: 24.0, top: 590, tam: 300 },
  { tipo: "fina", palavras: v("o homem que", 24.22, 24.35, 24.7), ate: 28.1, top: 215, tam: 118 },
  { tipo: "fina", palavras: v("salvou o mundo", 24.85, 25.2, 25.32), ate: 28.1, top: 335, tam: 118 },
  { tipo: "fina", palavras: v("porque", 26.03), ate: 28.1, top: 500, tam: 118 },
  { tipo: "grande", palavras: v("DUVIDOU", 26.36), ate: 28.1, top: 650, tam: 330, cor: SOL },
];
