"""#49 Arame farpado na perna: a farpa entra e rasga quando a perna puxa. Virada: NÃO PUXE A PERNA! Certo: parar, soltar farpa por farpa, lavar, vacina de tétano."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Arame Farpado', 'RASGO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(490)
BX, BY = 128, 322
BG = campo(rng, 310); FERR = ['#4a2410', '#8a4a20', '#c0763a', '#e8b070']
for _x in (222, 290): ret(BG, _x, 206, 13, 190, '#7a5230', '#c89a68', '#3a2410'); BG[206:396, _x:_x + 3] = cor('#b08850')
PERNA = coxa('negra', ('#5a3a10', '#8a6020', '#c09038', '#f0cc78'), '#2a1a04', 84)
def fio(im, pts, e=4, passo=34, R=11):
    tubo(im, pts, e, '#2a1206', '#a8683a', '#f0c090'); L = 0
    for a, b in zip(pts, pts[1:]):
        L += math.hypot(b[0] - a[0], b[1] - a[1])
        if L > passo: L = 0; x, y = b; [tubo(im, [(x - R * cos(g), y - R * sen(g)), (x + R * cos(g), y + R * sen(g))], max(2, e - 1), '#2a1206', '#dfe8f6', None) for g in (.9, 2.2)]; bol(im, x, y, e, '#2a1206'); bol(im, x, y, e - 2, '#e8b070')
def dx(te): return float(chaves(te, [(-4, -8), (-2.7, -8), (-1.4, -70), (0, -44), (.3, 0), (.7, 5), (1.0, 0)]))
def cena(te):
    """a perna vem correndo e bate no arame."""
    im = BG.copy(); d = dx(te) if te < .3 else 0; sombra(im, 110 + d, 488, 80, 8); puxa = 10 * sen((te - .3) * 9) * math.exp(-(te - .3) * 2) if te > .3 else 0
    [fio(im, [(x, y + 3 * sen(x / 30.)) for x in range(150, FW + 6, 5)]) for y in (244, 372)]; m = ferir(PERNA, te, BX, BY, r=5, desce=62, halo=44, n=3, furos=((0, -8), (-8, 10)), marca='#9a5a4a'); p = m[0]
    if te > .3: n = p.copy(); tubo(n, [(BX - 2, BY - 8), (BX - 26 * rampa(te, .3, .9), BY - 1)], 5, '#7a0f22', '#d8203a', None); p[m[1]] = n[m[1]]
    por(im, (p, m[1]), d + puxa, treme(te, 3)); x0 = BX - 12 + puxa if te > .25 else 146; fio(im, [(x0 + (FW + 6 - x0) * u, 316 + (8 * sen(u * pi) if te < .3 else 14 * sen(u * pi * 1.0)) ) for u in np.linspace(0, 1, 34)], 5, 30, 14)
    if -.9 < te < .28: riscos(im, max(0, 6 + d * .2), 200, 50, 5, 34)
    gotas(im, te, BX - 6, 390, 486, .9, 4); impacto(im, te, .28, BX, 318, 56, 13); return im
CAM_FORA = camf(134, 324, 2.2, 262); ALVO = (BX - 4, BY); BATE = (.3, 6); GRITO = (.34, 1.05, 'RASG!', 176, 140, '#ffffff'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(491, casca=13, epi=54, derme=108, gord=80, fundo='musculo', suor=(18, 314), vaso=124, nervo=160); XC = 165; FIM = 376
def _farpa():
    """arame torcido deitado com a farpa para baixo; ponta em (200, 226)."""
    im, al = vazio(400, 230)
    for f in (0, pi): q = [(x, 74 + 13 * sen(x / 17. + f)) for x in range(-6, 408, 4)]; tubo(im, q, 15, '#2a1206', '#a8683a', '#f0c090')
    pol(im, [(188, 60), (212, 60), (209, 150), (201, 227), (199, 227), (191, 150)], '#b8a494', '#2a1206'); pol(im, [(192, 62), (199, 62), (200, 210)], '#ffffff'); pol(im, [(186, 74), (206, 74), (164, 4), (158, 8)], '#b8a494', '#2a1206')
    for k in range(4): tubo(im, [(180 + k * 11, 50), (188 + k * 11, 98)], 11, '#2a1206', '#c0763a', '#ffd8a8')
    [bol(im, 194 + (k * 7) % 12, 110 + k * 13, 2, '#a84c1c') for k in range(7)]; return pronto(im, al)
FA = _farpa(); FAS = sujar(FA, 110, 230, .5)


def frente(im, t, e):
    if t > 12.9: return
    s = float(chaves(t, [(7.8, 0), (8.2, 26), (8.5, 4), (8.8, 30), (9.2, 0)])); up = float(chaves(t, [(11.6, 0), (12.0, 12), (12.9, 430)])); por(im, FA if t < 4.1 else FAS, XC - 200 + s, e['tip'] - 228 - up)
    if 10.7 < t: por(im, PINCA, XC - 16, e['tip'] - 228 - up + 70 - 296 + float(chaves(t, [(10.7, -330), (11.3, 0)])))


def depois(im, t, e):
    [lascas(im, t, t0, 36, XC + 14, 250, VERM, 1.1, .8, larg=26, seed=s) for t0, s in ((8.1, 3), (8.7, 4))]; seringa(im, t, 13.0, 14.7, 262, 330) if False else None
    for k in range(12): f = (k * .37) % 1; ator(im, t, BAC, [(5 + f, (165, 340)), (7.4, (165 + (k - 6) * 6, 280 + 70 * f)), (12.9, (165 + (k - 6) * 7, 276 + 70 * f)), (14.3 + f * .3, (165 + (k - 6) * 9, 150))], 8, k)
    espuma(im, t, 13.0, 14.9, e['topo']); pontos(im, e['topo'], t, 15.0, 21.0, (165,), 36, 60)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 272), (4.1, 310), (4.5, FIM - 5), (12.9, FIM - 5)], FIM, larg=15, boca=1.6, bico=60, estica=34, cav=[(7.9, 1), (8.8, 1.9), (13, 1.9), (15, 1.9), (30, 1.9)], fecha=[(15.0, 1), (16.0, .55), (30, .55)], nivel=[(5, FIM), (6.6, 290), (8.8, 252), (12, 246)], jorro=[(8.1, 0), (9, 28), (12, 22), (13.1, 0)], incha=11, frente=frente, depois=depois, dor_=(4.1, 11), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.2)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.6, '>>', 'SEGUNDOS'), (10.4, '>', 'CÂMERA LENTA'), (13.0, '>', 'PARADO E COM CALMA'), (15.0, '>', 'ÁGUA E SABÃO'), (16.6, '>', 'NO POSTO')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'FARPA', 'FEITA PRA SEGURAR', 20, 404, lambda e, t: (165, e['tip'] - 50)), (4.7, 6.0, 'GANCHOU', 'AGORA VOCÊ ESTÁ PRESO', 20, 404, (165, 340)), (6.1, 7.6, 'SUJEIRA', 'TERRA PODE TER TÉTANO', 20, 404, (170, 320)), (11.2, 12.7, 'SOLTE A FARPA', 'NÃO A PERNA', 20, 404, em(150, -8)), (13.4, 14.8, 'VACINA', 'TÉTANO: CONFIRA A SUA', 20, 404, em(140, 20))] + cura_etiq(FIM, ('PERNA NOVA', 'DÊ A VOLTA NA CERCA'), nomes=[('', ''), ('PONTOS', 'JUNTAM AS BORDAS'), ('MACRÓFAGOS', 'FAZEM A FAXINA'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')])[1:]
AVISO = (7.9, 9.9, 'NÃO PUXE|A PERNA!'); CLARAO = [4.05]; TREME = [(4.05, 4.8, 4), (8.0, 9.2, 4)]
MUSICA = dict(seed=149, tom=0, bpm=128)
SONS = som_f('rasga', 'crava', (.32, 'metal', .8), (4.4, 'metal', .7), (5.4, 'bacteria', .8), (8.0, 'rasga', 1.1, .4), (8.3, 'erro', 1), (8.6, 'rasga', 1.1, .4), (11.3, 'toc', .8), (12.1, 'sobe', .9), (13.1, 'agua', 1, 1.6), corta=1)
