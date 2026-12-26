"""#68 Salto na caixa: o pé escorrega e a quina abre a canela até o osso. Virada: NÃO É SÓ UM RALADO! Certo: apertar, lavar, pontos."""
from treino import *

NOME, LESAO, DEPOIS = 'Salto na Caixa', 'CORTE FUNDO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(681); BG = academia(rng, 400, ('#8a5a3a', '#7e5234'), '#3c3a44'); QX, QY = 160, 306


def _caixa():
    im, al = vazio(200, 220); t = madeira(200, 220, rng, ('#d8a060', '#e8b878', '#c48c4c'), '#9a6430'); im[:] = t; al[:] = True; ret(im, 0, 0, 200, 12, '#f4cc90', '#fff0d0', '#8a5426'); im[:, :5] = cor('#ffe0b0'); im[:, 5:9] = cor('#9a6430'); cv2.putText(im, '60', (44, 130), 0, 2.6, cor('#1c1c28').tolist(), 9); cv2.putText(im, 'CM', (66, 168), 0, 1., cor('#1c1c28').tolist(), 4); [bol(im, 18, y, 4, '#5a3214') for y in (28, 110, 196)]; return im, al
CX = _caixa()
def _perna():
    n = 620; im, al = vazio(FW, n); yy, xx = np.mgrid[0:n, 0:FW]; p = PELES['clara'][0]; carne(im, al, [(66, 40, 66, 108, 170, 49), (110, 176, 48, 88, 290, 45), (88, 290, 45, 96, 440, 29)], 'clara', 8); pintura(im, al & (np.hypot((xx - 134) / 20., (yy - 172) / 22.) < 1), p[4], .6); cv2.ellipse(im, (130, 178), (26, 26), 0, 30, 150, cor(p[1]).tolist(), 2)
    m, l, _ = volume(FW, n, [(95, 424, 34, 98, 470, 34)], 5); m &= yy > 430; pintar(im, m, l, ['#b8c4dc', '#dce4f2', '#ffffff'], [.35, .6], '#5a6684'); al |= m; forma(im, al, [(60, 470), (66, 452), (98, 458), (134, 454), (160, 478), (204, 494), (218, 508), (210, 522), (60, 522)], ['#5a1a8a', '#8a3ac8', '#b86af0', '#e8c0ff'], '#280a44', 20); ret(im, 58, 518, 154, 10, '#ffffff', None, '#a8b4cc'); al |= im.any(2); [lin(im, (116 + k * 13, 468 + k * 6), (132 + k * 13, 460 + k * 7), '#ffffff', 3) for k in range(3)]
    roupa(im, al, [(62, 0, 78, 100, 120, 66)], 96, ['#1c1c28', '#34344c', '#565678', '#8c8cb0'], '#08080e'); return im, al
PN = _perna(); FX, FY = 124, 330                                              # ponto da canela no sprite
def cena(te):
    im = BG.copy(); x, y, g = chaves(te, [(-4, (-6, 40, 0)), (-2.6, (-6, 40, 0)), (-1.9, (-10, 78, 0)), (-1.0, (-26, -150, -8)), (-.4, (-10, -176, -14)), (0, (14, -96, -10)), (.3, (36, -24, 0)), (.42, (30, -20, 0)), (.9, (12, 0, 0)), (2.4, (8, 6, 0)), (15, (8, 6, 0))]) if te < 15 else (0, 0, 0)
    por(im, CX, QX, QY); s = ferir(PN, te, FX, FY, r=7, desce=80, halo=40, n=4, furos=((-2, -16), (0, 0), (-2, 16)), marca='#e8907a'); por(im, girar(s, float(g), 100, 300), x + treme(te, 4), y); por(im, (CX[0][:, 60:], CX[1][:, 60:]), QX + 60, QY)
    if .3 < te < 15: tubo(im, [(QX + 2, QY + 4 + k) for k in np.arange(0, 60 * rampa(te, .4, 1.8) + 2, 4)], 4, '#7a0f22', '#d8203a', None); gotas(im, te, QX - 20, QY + 40, 468)
    if -.3 < te < .28: [lin(im, (20 + k * 30, 60 + (k * 23) % 50), (24 + k * 30, 100 + (k * 23) % 50), '#ffffff', 2) for k in range(4)]
    impacto(im, te, .28, QX, QY + 4, 62, 15); return im
CAM_FORA = [(-4, (130, 340, 1.7)), (-2.8, (136, 340, 1.5)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (140, 330, 1.7)), (2.4, (136, 336, 2.3))]
ALVO = (134, 338); BATE = (.3, 11); GRITO = (.34, 1.05, 'TOC!', 178, 220, '#ffffff'); MIRA = 70

# ------------------------------------------------------------ dentro: pele fina esmagada entre a madeira e o osso
FIM = 384; T = Tecido(682, casca=11, epi=46, derme=66, gord=26, fundo='osso', suor=(20, 312), vaso=86, nervo=118)
def _quina():
    im, al = vazio(300, 420); q = [(0, -4), (300, -4), (300, 230), (150, 418), (0, 230)]; m = np.zeros((420, 300), np.uint8); cv2.fillPoly(m, [np.array(q, np.int32)], 1); m = m > 0; t = madeira(300, 420, rng, ('#d8a060', '#e8b878', '#c48c4c'), '#9a6430'); im[m] = t[m]; im[m & (np.mgrid[0:420, 0:300][1] > 150)] = (im[m & (np.mgrid[0:420, 0:300][1] > 150)] * .72).astype(np.uint8); cv2.polylines(im, [np.array(q, np.int32)], True, cor('#3a1c0a').tolist(), 4); lin(im, (150, 0), (150, 412), '#ffe0b0', 3); al |= m; return pronto(im, al)
SUJ = [(rng.uniform(60, 270), rng.uniform(250, 372), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(46)]
def depois(im, t, e):
    if 7.6 < t < 11.6:
        for k, (x, y, a, g) in enumerate(SUJ):
            x = 165 + (x - 165) * .3; t0 = 7.7 + a * 1.2; u = rampa(t, t0, t0 + .5); v = rampa(t, 10.5 + a * .5, 11.1 + a * .5); yy = mistura(120, y, u); xx = x + 260 * v; u > 0 and v < 1 and ((colar(im, BAC[int(t * 7 + g) % 5], xx, yy)) if k % 2 else (bol(im, xx, yy, 5, '#3a2410'), bol(im, xx - 1, yy - 1, 3, '#a87840')))
        if 8.0 < t < 10.2: dor_luz(im, t, 8, 10.2, 165, FIM + 8, 44, 11)
    agua(im, t, 10.3, 11.7, e['topo'], 60, '#7ad8ff'); pontos(im, e['topo'], t, 12.0, 21.6, meia=46, fundo=84)
F = Ferida(T, [(2.95, -40), (3.5, 236), (3.95, 270), (4.15, 350), (4.35, FIM), (5.2, FIM), (6.0, -160)], FIM, larg=27, boca=1.7, bico=16, obj=_quina(), pega=(150, 418), some=6.1, fecha=[(12.0, 1), (13.0, .42)], nivel=[(4.2, FIM), (5.8, 330), (7.4, 300), (7.7, 372), (10.2, 340), (10.6, 380), (11.8, 380), (13.4, 250)], incha=17, dor_=(4.1, 11.6), depois=depois, seed=68, neu=8, mac=5); mundo = F.mundo
CAM = camera_ferida(FIM, 1.25); CAM = [(a, (165, 320, 1.15)) if 7 < a < 10 else (a, b) for a, b in CAM]
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.6, '>', 'OLHE LÁ NO FUNDO'), (10.2, '>', 'SUJEIRA ENTRANDO'), (11.8, '>', 'ÁGUA LIMPA'), (13.4, '>', 'NO MÉDICO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.8, 'QUINA DA CAIXA', 'MADEIRA CONTRA CANELA', 20, 404, lambda e, t: (165, e['tip'] - 20)), (4.5, 5.6, 'RASGOU', 'PELE ESMAGADA NO OSSO', 20, 84, (165, 300)), (6.1, 7.6, 'OSSO À MOSTRA', 'A CANELA QUASE NÃO TEM CARNE', 8, 84, (165, FIM + 4)), (10.5, 11.7, 'LAVE BEM', 'DEPOIS APERTE COM PANO', 20, 404, em(120, 10)), (12.2, 13.4, 'PONTOS', 'EM ATÉ POUCAS HORAS', 20, 404, em(165, 30))] + cura_etiq(FIM, ('CANELA FECHADA', 'COMECE NA CAIXA BAIXA'))
AVISO = (8.0, 10.1, 'NÃO É SÓ|UM RALADO!'); CLARAO = [4.35]; TREME = [(4.1, 5.2, 8)]
MUSICA = dict(seed=168, tom=3, bpm=128)
SONS = som_f('impacto', 'rasga', (.31, 'toc', 1.1), (4.35, 'impacto', 1.1), (4.6, 'bolhas', .8, 1.8), (7.9, 'bacteria', .9, 1.2), (8.1, 'erro', 1), (10.4, 'agua', 1, 1.3), (12.1, 'fios', .9, .8), (12.9, 'toc', .6), (28.0, 'mola', .7))
