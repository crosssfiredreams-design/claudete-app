"""#70 Tombo na esteira: a lona leva a mão e os dois ossos do antebraço partem. Virada: NÃO SAIA MEXENDO! Certo: tala como está, 192, gesso."""
from treino import *

NOME, LESAO, DEPOIS = 'Tombo na Esteira', 'ANTEBRAÇO', 'MESES DEPOIS'
rng = np.random.default_rng(701); LY = 372
BG = academia(rng, 330, ('#2a5a7a', '#265270'), '#3a3448')


def esteira(im, te):
    v = 0 if te < -3.2 else 150; ret(im, 236, 150, 16, 230, '#5a6684', '#aeb9cf', '#1c2236'); ret(im, 196, 120, 104, 48, '#1c2236', '#5a6684', '#0a0c18'); ret(im, 206, 130, 60, 28, '#0f3a2a'); im[130:158, 206:266][::4] = cor('#1a5a40'); cv2.putText(im, f'{12 if v else 0:02d}', (214, 154), 0, .8, cor('#7dffb0').tolist(), 2); bol(im, 282, 144, 9, '#ff3a4a'); ret(im, 150, 168, 100, 11, '#aeb9cf', '#ffffff', ESC)
    ret(im, 0, LY - 6, FW, 34, '#14141e', '#4a4a5e'); [pol(im, [(x, LY - 3), (x + 16, LY - 3), (x + 8, LY + 14), (x - 8, LY + 14)], '#3a3a4c') for x in range(-40, 340, 34) for x in (int((x - te * v) % 374) - 40,)]; ret(im, 0, LY + 28, FW, 26, '#c8d0e0', '#ffffff', '#5a6684'); ret(im, 0, LY + 38, FW, 5, '#e8404a'); [ret(im, x, LY + 54, 30, 18, '#1c2236') for x in (30, 230)]
def cena(te):
    im = BG.copy(); esteira(im, te); k = float(chaves(te, [(.28, 0), (.37, 1.15), (.5, 1), (15, 1)])) if te > 0 else 0.; q = float(chaves(te, [(-4, 0), (-2.2, 0), (-1.2, 1), (-.6, 1), (0, .2), (.28, 0), (15, 0)])) if te < .29 else 0; d = treme(te, 4)
    o = np.array([20 + 10 * q, -30 - 60 * q + 40 * k]); c = np.array([58 + 20 * q - 6 * k + d, 150 - 110 * q + 48 * k]); m = np.array([192 + 14 * q - 74 * k, 354 - 130 * q]); meio = (c + m) / 2 + np.array([-34 * k, 26 * k])
    sombra(im, 160, LY + 4, 90, 6); a = membro_f(im, [(*o, 52, *c, 40), (*c, 40, *meio, 35), (*meio, 33, *m, 23)], 'clara', 7); roupa(im, a, [(o[0] - 20, o[1] - 60, 74, *(o * .52 + c * .48), 58)], int(o[1] * .5 + c[1] * .5 + 10), ['#5a1a8a', '#8a3ac8', '#b86af0', '#e8c0ff'], '#280a44')
    for j, (x, y) in enumerate(((58, -8), (66, 2), (62, 11), (46, 18))): membro_f(im, [(m[0] + 18, m[1] - 4 + j * 5, 10, m[0] + x, m[1] + y - 6, 8)], 'clara', 3)
    b = membro_f(im, [(*m, 21, m[0] + 22, m[1] + 4, 18)], 'clara', 5); a |= b; membro_f(im, [(m[0] + 2, m[1] + 4, 11, m[0] + 24, m[1] + 18, 8)], 'clara', 3)
    if te > .3: z = np.hypot((FX_ - meio[0]) / 54., (FY_ - meio[1]) / 50.); pintura(im, a & (z < 1), '#ff2a3a', np.clip(1.25 - z, 0, 1) * .7 * rampa(te, .3, .9))
    roxo(im, a, te, *meio, 40, 36); 0 < te < 15 and te > .9 and osso_x(im, a, meio + (c - meio) * .7, meio + (m - meio) * .75, 9, 1, -5, 7, meio)
    if -1.2 < te < .28: [lin(im, (150 + 24 * j, 40 + (j * 29) % 60), (156 + 24 * j, 84 + (j * 29) % 60), '#ffffff', 2) for j in range(5)]
    if .3 < te < 2.2: [lin(im, (m[0] + 90 + j * 16, LY - 12 - j * 7), (m[0] + 126 + j * 16, LY - 12 - j * 7), '#ffffff', 2) for j in range(3)]
    impacto(im, te, .28, 104, 288, 66, 15); return im
CAM_FORA = [(-4, (134, 280, 1.7)), (-2.8, (136, 276, 1.5)), (-1.6, (150, 252, 1.0)), (.9, (150, 252, 1.0)), (1.6, (110, 288, 1.6)), (2.4, (94, 294, 2.2))]
ALVO = (72, 296); BATE = (.3, 10); GRITO = (.34, 1.05, 'CRAC!', 150, 210, '#ffe066'); MIRA = 72

# ------------------------------------------------------------ dentro: os DOIS ossos partem juntos (o visual da referência)
def depois(im, t, e): puxao(im, t, e, pele='clara', xs=(60, 270))
M = Membro(702, sup=196, inf=512, ossos=((282, 326), (372, 416)), quebra=(0, 1), nervo=454, vaso=349, corte=.4, A=66, passo=22, vao=12, coag=(96, 112), depois=depois, gesso=('tala', 11.0, 23.0), esp_vaso=12, bojo=17, lascas_=8, camadas=(24, 18, 16)); mundo = M.mundo
CAM = CAM_M; RELOGIO = rel('TALA E HOSPITAL', 'SEMANA 2', 'SEMANA 4', 'SEMANA 8', 'MÊS 4')
ETIQ = [(2.96, 3.6, 'RÁDIO E ULNA', 'TRABALHAM EM DUPLA', 20, 404, (110, 394)), (3.8, 5.2, 'PARTIRAM', 'OS DOIS DE UMA VEZ', 20, 84, lambda e, t: (160, e['yo'](160, 304))), (5.6, 7.4, 'SANGUE', 'VAZA DO TUTANO', 20, 84, lambda e, t: (130, e['yo'](130, 350))), (11.7, 12.6, 'TALA', 'SEGURA ATÉ O HOSPITAL', 20, 404, lambda e, t: (165, float(np.min(e['topo'])) - 18))] + etq_cura(M, ('DUPLA DE VOLTA', 'PRENDA A CORDINHA!'))
AVISO = (8.0, 10.2, 'NÃO PONHA|NO LUGAR!'); CLARAO = [3.66, 8.2]; TREME = [(3.64, 4.8, 9), (8.0, 9.8, 5)]
MUSICA = dict(seed=170, tom=-4, bpm=128)
SONS = som_osso('impacto', (.42, 'raspa', .7, .8), (3.75, 'crac', 1), (7.5, 'swish', .8), (8.1, 'erro', 1), (8.4, 'crac', .8), (9.1, 'crac', .7), (11.1, 'toc', 1), (11.8, 'toc', .9), (12.0, 'toc', .8))
