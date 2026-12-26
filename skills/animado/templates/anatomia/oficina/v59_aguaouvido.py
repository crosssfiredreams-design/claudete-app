"""#59 Água no ouvido: fica presa atrás da cera, abafa o som e amolece a pele. Virada: NÃO PINGUE ÁLCOOL! Certo: deitar a cabeça, puxar a orelha, secar por fora com toalha; dor = médico."""
from ouvido import *

NOME, LESAO, DEPOIS = 'Água no Ouvido', 'ÁGUA PRESA', 'UM DIA DEPOIS'
rng = np.random.default_rng(590)
def jato(im, te, f):
    """onda que vem da direita e entra na orelha."""
    if f <= 0: return
    q = [(330, 60), (270, 120), (226, 190), (196, 246), (OX, OY)]; n = max(2, int(24 * f)); P_ = [(mistura(q[min(3, int(u * 3.999))][0], q[min(3, int(u * 3.999)) + 1][0], u * 3.999 - int(u * 3.999)), mistura(q[min(3, int(u * 3.999))][1], q[min(3, int(u * 3.999)) + 1][1], u * 3.999 - int(u * 3.999)) + 4 * sen(u * 14 - te * 22)) for u in np.linspace(0, f, n)]
    for e, c in ((48, '#0e5a94'), (43, '#2a9ae0'), (26, '#6ac8f8'), (8, '#e8faff')): cv2.polylines(im, [np.array(P_, np.int32)], False, cor(c).tolist(), e)
    x, y = P_[-1]; [bol(im, x + (20 + (k * 13) % 26) * cos(k * .9 + te * 5), y + (20 + (k * 17) % 26) * sen(k * .9 + te * 5), 3 + k % 4, ('#6ac8f8', '#e8faff')[k % 2]) for k in range(14)]
def cena(te):
    im = orelha(te, .3); f = float(chaves(te, [(-4, 0), (-1.5, 0), (-.7, .32), (0, .7), (.3, 1), (.9, 1), (1.3, 0)]))
    if te < 1.0 and te > -1.6: jato(im, te, f)
    if .3 < te < 1.4: [bol(im, OX + (k * 37 % 40 - 20) * (1 + 4 * (te - .3)), OY - 160 * (te - .3) * (.5 + (k % 5) * .2) + 200 * (te - .3) ** 2, 3 + k % 4, ('#6ac8f8', '#e8faff', '#2a9ae0')[k % 3]) for k in range(26)]
    if te > .8 and te < 15: elp(im, OX + 3, OY + 4, 14, 17, '#1a6aa8'); elp(im, OX + 3, OY + 7 + 2 * sen(te * 6), 12, 12, '#4ab4f0'); elp(im, OX - 2, OY + 2 + 2 * sen(te * 6), 5, 3, '#e8faff'); [elp(im, OX - 4 + k * 8, OY + 24 + (te * 40 + k * 30) % 70, 3, 5, '#6ac8f8') for k in range(3)]
    impacto(im, te, .28, OX, OY, 56, 13, c='#e8faff'); return im
CAM_FORA = CAM_ORE; ALVO = (OX, OY); BATE = (.3, 5); GRITO = (.34, 1.05, 'TCHIBUM!', 24, 350, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro
GR = [(rng.uniform(-.85, .85), rng.uniform(0, 1), rng.uniform(0, 1)) for _ in range(34)]; CE = [(-1, 300, 17), (-1, 322, 14), (1, 308, 16), (1, 330, 13), (-1, 280, 11), (1, 286, 11)]
def ang(t): return float(chaves(t, [(10.6, 0), (11.6, 128), (15.4, 128), (16.6, 0)]))
def vira(im, g): M = cv2.getRotationMatrix2D((165, 330), g, 1); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT_101)
def gira(x, y, g): a = math.radians(g); x, y = x - 165, y - 330; return 165 + x * cos(a) + y * sen(a), 330 - x * sen(a) + y * cos(a)


def mundo(t):
    niv = float(chaves(t, [(3.0, 420), (3.9, 190), (4.6, 262), (5.2, 254), (11.4, 254)])); sai = rampa(t, 11.7, 15.0); g = ang(t); seco = t > 15.2; som = 3 * sen(t * 24) if t > 19 else 0
    def meio(im, ym):
        irrita(im, t, rampa(t, 6.4, 9.4) * (1 - rampa(t, 16, 20)), 250, 410)
        for l, y, r in CE: r = r + 5 * rampa(t, 4.6, 7) * (1 - rampa(t, 15, 18)); x = XC + l * (meia(y) - r * .5); bol(im, x, y, r + 2, '#6a3a04'); bol(im, x, y, r, '#d8901a'); bol(im, x - r * .25, y - r * .25, r * .55, '#ffc04a')
        if 3.0 < t < 15.2:                                                   # água: presa embaixo, depois escorre para a saída
            dentro_ = np.abs(XX - XC) < meia(YY.astype(float)) - 1
            if t < 11.7: to = niv + 5 * np.sin(X / 13. + t * 7); m = dentro_ & (YY > to) & (YY < ym)
            else: a, b = mistura(254, -160, sai ** .8), mistura(424, -20, sai ** 1.3); m = dentro_ & (YY > a + 8 * np.sin(X / 11. + t * 9)) & (YY < np.minimum(b + 8 * np.sin(X / 9. - t * 8), ym)); to = a
            im[m] = (im[m] * .3 + cor('#2a9ae0') * .7).astype(np.uint8); e = m & ~(cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0); im[e] = cor('#e8faff'); im[m & (((YY + 4 * np.sin(XX / 9. + t * 5)).astype(int) % 26) < 2) & (XX % 34 < 20)] = cor('#8ad8fa')
            if t < 11.7: [bol(im, XC + x * 60, 410 - ((t * 26 + f * 150) % 140), 3 + int(f * 4), '#e8faff', 1) for x, f, h in GR[:14] if 410 - ((t * 26 + f * 150) % 140) > niv + 10]
        for x, f, h in GR:                                                   # germes gostam de umidade
            u = rampa(t, 5.6 + f * 2, 6.4 + f * 2); s = rampa(t, 11.8 + h * 2.4, 13 + h * 2.4); u > .4 and s < 1 and colar(im, BAC[int(t * 7 + f * 9) % 5], XC + x * 60 + 4 * sen(t * 2 + h * 6), mistura(300 + 106 * h, -30, s))
        if 8.0 < t < 10.6:                                                   # álcool ardendo
            for k in range(9): v = (t * .9 + k / 9.) % 1; elp(im, XC - 40 + (k * 31) % 80, 90 + v * (niv - 90), 5, 8, '#e8d0ff'); elp(im, XC - 41 + (k * 31) % 80, 88 + v * (niv - 90), 2, 3, '#ffffff')
            [pol(im, [(XC + l * (meia(y) - 2) - 9, y + 12), (XC + l * (meia(y) - 2) + 9, y + 12), (XC + l * (meia(y) - 2), y - 14 - 7 * sen(t * 11 + y))], '#ff7a2a', '#7a1a04') for l in (-1, 1) for y in (276, 330, 380)]
    im, ym = canal(t, 0, som, lambda y: 8 if t < 11 else -9 if t < 16 else -5, meio); abaf = 3.4 < t < 11.4
    if abaf: [cv2.ellipse(im, (XC, int(60 + ((t * .8 + k / 3) % 1) * (niv - 90))), (int(50 - 26 * ((t * .8 + k / 3) % 1)), 14), 0, 20, 160, cor('#8af0ff').tolist(), max(1, int(4 - 4 * ((t * .8 + k / 3) % 1)))) for k in range(3)] if t < 8 else None
    if 7.8 < t < 10.6: y = float(chaves(t, [(7.8, -200), (8.2, 0), (10.1, 0), (10.6, -220)])); a = np.zeros((H, W), bool); forma(im, a, [(XC - 40, y - 60), (XC + 40, y - 60), (XC + 40, y + 34), (XC + 14, y + 52), (XC + 9, y + 84), (XC - 9, y + 84), (XC - 14, y + 52), (XC - 40, y + 34)], ['#a8b4d8', '#d0d8f0', '#f0f4ff', '#ffffff'], '#3a4470', 20, 2, True); ret(im, XC - 34, y - 26, 68, 34, '#e8404a'); cv2.putText(im, '70%', (XC - 28, int(y - 1)), 0, .8, (255, 255, 255), 3)
    for k in range(5): l = 1 if k % 2 else -1; a = 270 + k * 26; ator(im, t, FIBR if k > 1 else MAC, [(16.6 + k * .15, (XC + l * 150, a)), (17.8 + k * .1, (XC + l * (meia(a) + 14), a)), (20.6, (XC + l * (meia(a) + 12), a + 14)), (22, (XC + l * 150, a))], 3, k)
    if t > 19: ondas(im, t)
    if abs(g) > .3: im = vira(im, g)
    if 11.4 < t < 15.6: [pol(im, [(x - 13, 560 + v), (x + 13, 560 + v), (x, 584 + v)], '#ffffff', '#1c2236') for x, v in ((60, (t * 60) % 30), (270, (t * 60) % 30))]
    if 12.2 < t < 15.4:                                                      # gotas saindo pela porta do ouvido
        x0, y0 = gira(165, 20, g); [elp(im, x0 + (k * 23) % 60 - 30, y0 + ((t * 170 + k * 50) % 200), 5, 8, '#4ab4f0') or elp(im, x0 + (k * 23) % 60 - 32, y0 - 2 + ((t * 170 + k * 50) % 200), 2, 3, '#e8faff') for k in range(9)]
    return im, dict(ym=ym, niv=niv)


CAM = [(2.2, (165, 300, 1.2)), (3.0, (165, 250, 1.0)), (4.4, (165, 300, 1.05)), (6.0, (165, 340, 1.3)), (7.6, (165, 340, 1.2)), (8.6, (165, 260, 1.0)), (10.6, (165, 300, 1.0)), (11.6, (165, 330, 1.0)), (15.4, (165, 360, 1.0)), (17, (165, 330, 1.2)), (20.6, (165, 330, 1.25)), (23, (165, 300, 1.0)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.8, '>>', 'HORAS'), (10.6, '>', 'IDEIA RUIM'), (15.6, '>', 'DEITE A CABEÇA'), (19.0, '>', 'TOALHA SÓ POR FORA'), (99, '>>', 'NO DIA SEGUINTE')]
ETIQ = [(3.2, 4.6, 'ÁGUA', 'O TÚNEL TEM CURVA E PRENDE', 10, 404, (165, 300)), (4.8, 6.1, 'CERA', 'INCHA E FECHA A SAÍDA', 20, 84, (108, 304)), (6.3, 7.7, 'GERMES', 'ADORAM LUGAR ÚMIDO', 20, 84, (180, 370)), (11.8, 13.4, 'PUXE A ORELHA', 'O TÚNEL FICA RETO', 20, 84, (165, 330)), (13.6, 15.4, 'GRAVIDADE', 'A ÁGUA CAI SOZINHA', 20, 84, (165, 330)), (17.0, 19.2, 'DOEU OU VAZOU?', 'VÁ AO MÉDICO', 20, 84, (92, 300)), (22.6, 25.85, 'SOM DE VOLTA', 'PRONTO PRO PRÓXIMO MERGULHO', 10, 404, lambda e, t: (165, e['ym'][165] + 4))]
AVISO = (8.2, 10.5, 'NÃO PINGUE|ÁLCOOL!'); CLARAO = []; TREME = [(3.2, 4.2, 3), (8.8, 10, 2)]
MUSICA = dict(seed=159, tom=4, bpm=112)
SONS = [(0, 'agua', 1.1, .6), (.3, 'impacto', .6), (.5, 'bolhas', 1, 1), (3.0, 'agua', 1.1, 1.4), (4.6, 'bolhas', .9, 1.4), (6.4, 'bacteria', 1), (8.3, 'bolhas', .6, .6), (8.5, 'erro', 1), (8.8, 'chia', 1, 1.4), (10.8, 'swish', .9, .7), (11.9, 'estica', .7, .5), (12.2, 'agua', 1, 2.6), (15.6, 'swish', .8, .7), (17.4, 'nhac', .8), (18.0, 'cresce', .9, 2.6), (22.4, 'sobe', .8), (22.9, 'pronto', 1), (28.4, 'agua', .7, 1.4)]
