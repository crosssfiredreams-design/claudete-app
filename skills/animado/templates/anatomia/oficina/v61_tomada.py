"""#61 Dedo na tomada: a corrente atravessa a pele e trava o músculo. Virada: NÃO ENCOSTE NA PESSOA! Certo: desligar o disjuntor, ligar 192; todo choque forte = hospital (coração)."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Dedo na Tomada', 'CHOQUE', 'SEMANAS DEPOIS'
rng = np.random.default_rng(610); MAO = dedao('clara'); BX, BY = 202, 346


def zig(im, a, b, amp, sem, e=5, cs=('#1a3a9a', '#6ae0ff', '#ffffff')):
    r = np.random.default_rng(sem); n = 9; q = [(mistura(a[0], b[0], k / n) + (r.uniform(-amp, amp) if 0 < k < n else 0), mistura(a[1], b[1], k / n) + (r.uniform(-amp, amp) if 0 < k < n else 0)) for k in range(n + 1)]; p = np.array(q, np.int32)
    for w, c in ((e + 4, cs[0]), (e, cs[1]), (max(1, e - 3), cs[2])): cv2.polylines(im, [p], False, cor(c).tolist(), w)
def _parede():
    im = parede('#b8c8f0', '#a8baea', 400, None, rng, 30); quadro_p(im, 40, 60, 90, 70, '#ffe0a0', '#e8804a'); ret(im, 222, 286, 70, 118, '#8a94b4'); ret(im, 218, 282, 70, 118, '#f8fbff', '#ffffff', '#5a6684'); cv2.rectangle(im, (218, 282), (288, 400), cor('#5a6684').tolist(), 2); ret(im, 226, 318, 54, 48, '#dce4f2', None, '#8a94b4'); [(bol(im, x, 342, 6, '#5a6684'), bol(im, x, 342, 5, '#0a0a14')) for x in (238, 253, 268)]; return im
BG = _parede()
def cena(te):
    im = BG.copy(); ch = .28 < te < 2.6; d = float(chaves(te, [(-4, -46), (-2.4, -46), (-1.2, -34), (-.6, -40), (0, -16), (.3, 26), (2.4, 26)])) if te < .3 else 26 + 3 * sen(te * 80) * (te < 2.6); m = MAO[0].copy(); al = MAO[1]
    if ch: q = np.hypot((FX_ - 190) / 60., (FY_ - 346) / 46.); pintura(m, al & (q < 1), '#ffe04a', np.clip(1.2 - q, 0, 1) * .8); b = al & (cv2.erode(al.astype(np.uint8), np.ones((5, 5), np.uint8)) == 0); im2 = b & (int(te * 20) % 2 == 0); m[im2] = cor('#6ae0ff')
    if te > 1.2: pintura(m, al & (np.hypot(FX_ - 200, FY_ - 348) < 13), '#3a1a10', .7 * rampa(te, 1.2, 1.8))
    elif -4.1 < te < -2.4: pintura(m, al & (np.hypot(FX_ - 200, FY_ - 348) < 10), '#ffb0a0', .6 * (1 - rampa(te, -3.2, -2.4)))
    if ch and int(te * 16) % 3 == 0 and te < 1.1: im[:] = 255 - (255 - im) // 3
    por(im, (m, al), d, treme(te, 5))
    if ch: s = int(te * 18); [zig(im, (230, 342), (230 - 100 * cos(g), 342 + 90 * sen(g)), 13, s + k, 4) for k, g in enumerate((-1.2, -.6, 0, .5, 1.0))]; [zig(im, (236, 340), (236 + 50 * cos(g), 340 + 50 * sen(g)), 8, s + 20 + k, 3, ('#8a4a04', '#ffe04a', '#ffffff')) for k, g in enumerate((-1.3, -.4, .5, 1.4))]; [bol(im, 236 + (k * 37 % 80 - 40), 330 - (te * 130 + k * 23) % 90, 2, '#ffe04a') for k in range(12)]
    impacto(im, te, .28, 226, 342, 66, 14, c='#ffffff'); return im
CAM_FORA = [(-4, (190, 340, 2.0)), (-2.8, (186, 336, 1.8)), (-1.6, (155, 262, 1.0)), (.9, (155, 262, 1.0)), (1.6, (190, 330, 1.7)), (2.4, (212, 340, 2.4))]
ALVO = (222, 344); BATE = (.3, 10); GRITO = (.34, 1.05, 'BZZZT!', 24, 220, '#e0202a'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(611, casca=17, epi=58, derme=96, gord=54, fundo='musculo', suor=(24, 306), vaso=112, nervo=146); XC = 165; FIM = 330; RN = ruido(W, H, 8, 8, rng)
def _pino():
    im, al = vazio(70, 300); forma(im, al, [(12, -14), (58, -14), (58, 280), (50, 298), (20, 298), (12, 280)], ['#8a5a08', '#c89018', '#f0c040', '#ffe890', '#ffffff'], '#3a2404', 20, 2, True); return pronto(im, al)
PI_ = _pino()
def antes(im, t, e):
    v = float(chaves(t, [(4.1, 0), (6.4, 1), (11, 1.1), (14, 1), (23.6, 0)])); q = np.hypot((XX - XC) / 62., (YY - 270) / 90.) + (RN - .5) * .5; m = YY > e['topo']
    if v > 0: pintura(im, m & (q < v), '#ffd8b8', .55); pintura(im, m & (q < v * .6), '#3a1810', .65)
def frente(im, t, e):
    liga = 3.95 < t < 11.0
    if t < 12.3: por(im, PI_, XC - 35, min(e['tip'], e['topo'][XC] + 20) - 298 + float(chaves(t, [(11.6, 0), (12.3, -340)])) + (2 * sen(t * 70) if liga else 0))
    if liga:
        s = int(t * 16)
        for k, (x, y) in enumerate(((40, 470), (110, 540), (165, 560), (228, 540), (296, 470))): zig(im, (XC, e['topo'][XC] + 14), (x, y), 17, s + k, 5)
        m = (YY > e['M'].y(165, T.fun[165]) + 6) & (((XX + s * 23) // 9) % 7 == 0); pintura(im, m, '#ffe04a', .55)
        [lin(im, (x + 26 * sen(s + x), 500 + (x * 7) % 90), (x + 14 + 26 * sen(s + x), 500 + (x * 7) % 90), '#ffffff', 2) for x in range(20, 320, 34)]
    if 8.0 < t < 10.6:                                                       # segunda pessoa encostando
        x = float(chaves(t, [(8.0, 330), (8.6, 74), (10.0, 74), (10.6, 340)])); por_dedo(im, D2, XC + x, e['topo'][250] - 6 + (3 * sen(t * 70) if 8.6 < t < 10 else 0)); 8.6 < t < 10.0 and [zig(im, (XC + x, e['topo'][250] - 4), (XC + x + 40 + k * 16, 60 + k * 14), 14, int(t * 18) + k, 5) for k in range(3)]
    if 10.4 < t < 12.4:                                                      # disjuntor
        f = rampa(t, 10.4, 10.7) * (1 - rampa(t, 12.1, 12.4)); y = int(mistura(-150, 92, f)); ret(im, 224, y, 74, 108, '#dce4f2', '#ffffff', '#5a6684'); cv2.rectangle(im, (224, y), (298, y + 108), cor('#1c2236').tolist(), 2); ret(im, 243, y + 22, 36, 60, '#1c2236'); of = t > 11.0; ret(im, 246, y + (52 if of else 25), 30, 27, '#e8404a' if of else '#5ad8a0', '#ffffff'); bol(im, 261, y + 12, 5, '#e8404a' if of else '#5ad8a0')
    if 13.4 < t < 16.6:                                                      # coração sendo vigiado
        f = rampa(t, 13.4, 13.8) * (1 - rampa(t, 16.2, 16.6)); y = mistura(-120, 160, f); b = 1 + .1 * max(0, sen(t * 8)); [pol(im, [(74 + (r * b) * 16 * sen(a) ** 3 / 16., y - (r * b) * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) / 16.) for a in np.linspace(0, 6.28, 40)], c) for r, c in ((40, '#5a0614'), (36, '#e8304a'))]; elp(im, 60, y - 16, 9, 6, '#ffa0b0', -30)
        q = [(130 + k * 5, y + (0 if (k + int(t * 14)) % 13 not in (4, 5, 6) else (-10, -40, 22)[(k + int(t * 14)) % 13 - 4])) for k in range(32)]; ret(im, 124, y - 50, 168, 90, '#0a1c14', '#5ad8a0', '#5ad8a0'); cv2.polylines(im, [np.array(q, np.int32)], False, cor('#5affa0').tolist(), 3)
def depois(im, t, e):
    if 4.4 < t < 12: [cv2.polylines(im, [np.array([(x + 6 * sen(z / 8. + t * 7), e['topo'][x] - 4 - z) for z in range(0, 54, 4)], np.int32)], False, cor('#c8ccd8').tolist(), 4) for x in (112, 218)]
    gaze(im, e['topo'], t, 16.7, 19.0, XC, 84, .2)
D2 = dedo_g('negra', -28, True)
F = Ferida(T, [(2.95, 60), (3.5, 238), (3.95, 256), (4.1, 290), (4.5, FIM), (11.6, FIM)], FIM, larg=24, boca=1.2, bico=40, estica=22, nivel=[(12, FIM), (13.6, 296), (15, 262)], incha=12, antes=antes, frente=frente, depois=depois, dor_=(4.1, 12), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.0); CAM[4] = (6.2, (165, 380, 1.0)); CAM[3] = (4.8, (165, 340, 1.0)); CAM[5] = (7.6, (165, 380, 1.0)); CAM[8] = (13.2, (165, 270, 1.0)); CAM[9] = (15.0, (165, 270, 1.0)); CAM[10] = (16.6, (165, 280, 1.0))
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.8, '>', 'MENOS DE 1 SEGUNDO'), (10.4, '>', 'QUEM TENTA AJUDAR'), (12.6, '>', 'DESLIGUE O DISJUNTOR'), (16.6, '>', 'NO HOSPITAL')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'TOMADA', '127 OU 220 VOLTS', 20, 404, lambda e, t: (165, 180)), (4.5, 6.0, 'CORRENTE', 'ANDA PELO SANGUE E NERVOS', 10, 84, (120, 420)), (6.1, 7.7, 'MÚSCULO TRAVA', 'POR ISSO A MÃO GRUDA', 20, 84, (165, 500)), (10.9, 12.6, 'SEM ENERGIA', 'AGORA SIM: LIGUE 192', 20, 404, lambda e, t: (240, e['topo'][240] - 60)), (13.9, 16.3, 'CORAÇÃO', 'O CHOQUE PODE MEXER NELE', 10, 404, (74, 178))] + cura_etiq(FIM, ('TUDO DESLIGADO', 'TAMPE AS TOMADAS'))[2:]
AVISO = (8.1, 10.3, 'NÃO ENCOSTE|NA PESSOA!'); CLARAO = [3.98, 4.3, 8.62]; TREME = [(3.98, 7.8, 4), (8.6, 10.0, 5)]
MUSICA = dict(seed=161, tom=-2, bpm=128)
SONS = [(0, 'swish', .8, .3), (.3, 'choque', 1.2, 1.6), (.34, 'crac', .8), (.7, 'ai', 1), (3.0, 'swish', .8, .6), (4.0, 'choque', 1.2, 2), (6.0, 'choque', 1, 1.7), (8.3, 'erro', 1), (8.6, 'choque', 1.2, 1.4), (11.0, 'toc', 1.2), (11.1, 'swish', .5), (12.0, 'pronto', .5), (13.9, 'tique', .9, 2.4), (15.0, 'fios', .8, 1.2)] + CURA_SOM[2:] + [(28.6, 'swish', .7, .6)]
