"""Plano de cenas do vídeo longo: gera src/longo/plano.json e legendas.json. Uso: python3 plano.py
Cada cena: (início em segundos, tipo, dados). Tipos: g globo, s mar/praia, d placas da decisão, o objeto, r retrato, i imagem antiga."""
import json, os, re
P = os.path.dirname(os.path.abspath(__file__)); S = f"{os.path.dirname(P)}/src/longo"
V = json.load(open(f"{P}/voz/palavras.json", encoding="utf-8")); TOTAL = V["total"]
B, O, R, G, A = "#ffffff", "#ffc02e", "#ff4a30", "#38e08e", "#9fe0ff"
OURO, VERM = "#ffb52e", "#ff3a26"
def nau(x, z, ry=0, x2=None, z2=None, ry2=None, **k):
    d = dict(de=[x, ry, z], **k)
    if x2 is not None: d["ate"] = [x2, ry if ry2 is None else ry2, z2 if z2 is not None else z]
    return d
def g(cam, ate, av, n=1, rot=(), **k): return dict(cam=cam, ate=ate, av=av, n=n, rot=[list(r) for r in rot], **k)
def frota(esc=6.5, ry=0.25, dx=5, **k): return [nau(-15.2 + i * 6.1 + (5 - dx) * .5, -8 - (i % 2) * 6, ry, -15.2 + i * 6.1 + dx + (5 - dx) * .5, None, esc=esc - (1 if i == 4 else 0), **{a: b[i] for a, b in k.items() if b[i] is not None}) for i in range(5)]
NOMES = ["TRINIDAD", "SAN ANTONIO", "CONCEPCIÓN", "VICTORIA", "SANTIAGO"]
C = [
 # 1. gancho
 (0, "r", dict(n="magalhaes")), (4.2, "g", g([-45, 0, 3.6, 8], [-236, 9, 2.4, 14], [0, 23], rot=[("ESPANHA", 2, 45, B, 1, 0, 1.4), ("✕", 124.1, 10.2, R, 2.4, 1.9)])),
 (7.8, "s", dict(clima="dia", cam=[-3, 5.5, 20, 0, 3, -6], ate=[3, 4.5, 17, 1, 3, -7], naus=frota(some=[1.7, 2.0, 2.3, None, 2.6]))),
 (11.4, "s", dict(clima="tarde", cam=[7, 2.2, 9, 0, 3, -4], ate=[4, 1.8, 8, 0, 3.4, -4], naus=[nau(-3, -5, .5, 1, -4, esc=7.5)])), (13.5, "r", dict(n="elcano")),
 (16.3, "g", g([-30, 10, 3.4, 8], [-385, 20, 3.1, 8], [0, 39], larga=1)), (19.7, "r", dict(n="magalhaes", z=1)), (21.7, "d", dict(e="GÊNIO", d="TEIMOSO")),
 # 2. plano
 (25.6, "r", dict(n="magalhaes")), (27.3, "g", g([-15, 25, 2.9, 10], [-190, 5, 2.7, 10], [0, 27], larga=1, rot=[("PORTUGAL", -14, 44, B, 1, 0, 2.2), ("ILHAS DAS ESPECIARIAS", 140, -9, O, 1.1, 4.2)], tracejo=1)),
 (34.9, "i", dict(n="cravo", de=[.5, .55, 1], ate=[.5, .24, .72])), (37.7, "o", dict(n=["cravo", "moedas"])), (40.8, "i", dict(n="molucas", de=[.5, .55, .95], ate=[.42, .6, .6])),
 (43.3, "r", dict(n="manuel")), (46.7, "d", dict(e="FICAR QUIETO", d="IR PRA ESPANHA")), (51.4, "g", g([-10, 38, 1.42, 18], [-4, 39, 1.34, 18], [0, .001], n=0, rot=[("PORTUGAL", -9.3, 41.2, B, 1, 0), ("ESPANHA", -2.5, 41.0, O, 1.25, 3.4)])),
 (56.3, "r", dict(n="carlos")), (58.0, "s", dict(clima="dia", cam=[-9, 7, 19, -1, 3, -8], ate=[2, 5, 18, 1, 3, -8], naus=frota())),
 (63.1, "s", dict(clima="dia", cam=[6, 4, 19, 1, 6.6, -6], ate=[3, 3.6, 17, 1, 6.6, -7], naus=[nau(-9, -9, .3, -6, marca=OURO, esc=7), nau(-1, -5, .3, 2, marca=VERM, esc=7), nau(9, -9, .3, 11, marca=VERM, esc=7)])),
 # 3. partida
 (68.0, "g", g([-9, 35, 1.62, 26], [-11, 33, 1.75, 26], [.1, .5], n=5, rot=[("ESPANHA", -4, 40.3, B, 1, 0)])),
 (70.0, "s", dict(clima="dia", cam=[-1, 6.5, 24, .5, 4.4, -8], ate=[1.5, 5.5, 21, 1.5, 4.4, -8], naus=frota(dx=3, nome=NOMES, em=[.1, .9, 1.9, 2.7, 3.5]))),
 (77.6, "g", g([-13, 26, 1.9, 24], [-21, 10, 2.2, 22], [.5, 2.8], n=5, rot=[("ÁFRICA", 4, 20, "#ffe2a0", 1, 0)])),
 (80.3, "s", dict(clima="tarde", cam=[0, 3.4, 19, 0, 6.2, -5], ate=[0, 3, 16.5, 0, 6, -5], naus=[nau(-6, -5, .15, -4.6, marca=OURO, esc=7), nau(7, -5, 3.0, 5.4, marca=VERM, esc=7)])),
 (83.0, "o", dict(n=["corrente"])), (86.3, "d", dict(e="PERDOAR", d="PRENDER", lado=1, em=.7)),
 (89.1, "s", dict(clima="tarde", cam=[-5, 6, 22, 0, 6, -7], ate=[1, 5, 19, 0, 6, -7], naus=frota(marca=[OURO, OURO, VERM, OURO, OURO]))),
 (92.8, "g", g([-28, -8, 1.9, 18], [-40, -21, 1.5, 16], [3.0, 5], n=5, rot=[("RIO DE JANEIRO", -45.5, -18.8, O, 1, .6)])),
 (95.9, "s", dict(clima="tropical", terra="praia", palmeiras=16, cam=[-9, 2.6, 15, 1, 3, -12], ate=[-3, 2.4, 11, 1, 3, -14], naus=[], gente=[dict(x=1, z=-9, n=16, larg=17, fundo=4, cor="#c9a070")])),
 (99.5, "s", dict(clima="tropical", cam=[-4, 3.4, 14, 0, 3, -6], ate=[4, 3, 13, 1, 3, -6], naus=frota())),
 (103.1, "g", g([-45, -27, 1.75, 16], [-58, -41, 1.6, 14], [5, 8.3], n=5, rot=[("RIO DA PRATA", -62, -31.5, B, 1, 3.4), ("✕", -56.5, -35.2, R, 1.4, 4.6)])),
 (110.5, "s", dict(clima="gelo", cam=[-3, 3, 14, 0, 3, -6], ate=[0, 2.6, 12, 1, 3, -6], naus=frota())),
 # 4. motim
 (112.6, "g", g([-60, -44, 1.6, 14], [-66, -49.5, 1.3, 11], [8.3, 9], n=5, rot=[("SAN JULIÁN", -60.5, -49.5, O, 1, 1.9)])),
 (117.0, "s", dict(clima="gelo", terra="baia", cam=[-8, 7, 23, 0, 3, -10], ate=[0, 6, 20, 0, 3, -10], naus=frota(dx=.4))),
 (120.2, "s", dict(clima="gelo", terra="praia", cam=[-4.5, 2.1, 1, 0, 2.1, -11], ate=[-3.6, 2, -1, 0, 2.1, -11], gente=[dict(x=3.4, z=-11, n=34, larg=6, fundo=6, cor="#7d6248", ry=-1.2), dict(x=-2.6, z=-9.5, cor="#c23b28", h=1.1, ry=1.4)])),
 (122.5, "s", dict(clima="noite", terra="baia", treme=.05, cam=[0, 7.5, 25, 0, 6.6, -9], ate=[0, 6.5, 21.5, 0, 6.6, -9], raios=[.35], naus=frota(dx=.4, marca=[OURO] * 5, vira=[None, [VERM, 3.2], [VERM, 3.6], [VERM, 4.0], None]))),
 (128.8, "s", dict(clima="noite", terra="baia", cam=[-13, 3, 14, -3, 6.8, -8], ate=[-9, 2.8, 12, 0, 6.8, -9], naus=frota(dx=.4, marca=[OURO, VERM, VERM, VERM, OURO]))),
 (134.0, "d", dict(e="SE RENDER", d="ATACAR", lado=1, em=4.2)),
 (139.1, "s", dict(clima="noite", terra="baia", cam=[-9, 4.2, 10, 1, 2.4, -6], ate=[-3, 3.2, 8, 4, 2.6, -7], naus=[nau(9, -8, 2.9, marca=VERM, nome="VICTORIA", em=1.8, esc=7.5)], bote=[dict(de=[-7, 0, -1], ate=[1.2, 0, -4], g=5)])),
 (142.5, "s", dict(clima="noite", treme=.06, clarao=2.8, cam=[-4, 2.6, 4.5, 1.6, 2, -4], ate=[-2.4, 2.3, 2.6, 2, 2, -4.4], naus=[nau(4.5, -6, 2.9, esc=8, marca=VERM)], bote=[dict(de=[-.6, .1, -2.4], ate=[1.0, .1, -3.0], g=5)])),
 (146.9, "s", dict(clima="noite", terra="baia", cam=[2, 7, 23, 0, 7.4, -9], ate=[-2, 5.5, 20.5, 0, 7.4, -9], naus=frota(dx=.4, marca=[OURO, VERM, VERM, VERM, OURO], vira=[None, [OURO, 7.0], [OURO, 6.6], [OURO, 2.4], None]))),
 (154.5, "o", dict(n=["espada"])),
 (156.3, "s", dict(clima="gelo", terra="praia", cam=[-2.6, 2.3, -14.5, 1, 2.3, 4], ate=[-3.4, 3, -17.5, 1, 2.3, 4], naus=[nau(4, 16, .2, 11, 24, esc=7)], gente=[dict(x=-.5, z=-8.6, cor="#8a2f22", h=1), dict(x=.6, z=-8.9, cor="#3a332c", h=.97)])),
 (161.4, "r", dict(n="elcano")),
 (166.6, "s", dict(clima="gelo", terra="praia", cam=[-5, 1.5, -1, 0, 2.5, -11], ate=[-3.8, 1.3, -2.2, 0, 2.6, -11], gente=[dict(x=1.2, z=-11, n=1, h=2.2, cor="#8c5f3c", lanca=1, ry=-.8), dict(x=3.8, z=-12.5, h=2.05, cor="#7a4f30", lanca=1, ry=-.8), dict(x=-1.6, z=-10, h=1, cor="#b43a28", ry=1), dict(x=-2.8, z=-10.6, h=1, cor="#39516b", ry=1)])),
 (170.4, "i", dict(n="pigafetta", de=[.5, .3, 1], ate=[.5, .62, .8])),
 (175.2, "s", dict(clima="gelo", terra="praia", cam=[4, 1.8, 0, 0, 1.9, -11], ate=[3, 1.8, -1.4, 0, 1.9, -11], gente=[dict(x=0, z=-11.5, n=9, larg=8, fundo=3, h=1.12, cor="#8c5f3c", lanca=1), dict(x=-3.4, z=-8.6, h=1, cor="#b43a28", ry=2)])),
 (177.9, "g", g([-66, -44, 1.75, 12], [-68, -46, 1.6, 12], [9, 9.01], n=0, rot=[("PATAGÔNIA", -69.5, -44.5, O, 1.9, 2.6)])),
 # 5. estreito
 (183.0, "g", g([-65, -48.5, 1.34, 10], [-66.5, -50.4, 1.26, 9], [9, 10], n=1, rot=[("SANTIAGO", -63.4, -49.0, B, 1, .8)])),
 (186.6, "s", dict(clima="tempestade", terra="rochas", raios=[.15, 1.3, 2.6], cam=[-9, 3.4, 9, 3, 2.6, -5], ate=[-6, 3, 7.5, 5, 2, -6], naus=[nau(-1, -3, .25, 6, -5, esc=7.5, some=1.6)])),
 (190.0, "g", g([-65.5, -50.6, 1.34, 10], [-68.6, -52.6, 1.24, 9], [10, 11], n=4, rot=[("?", -69.4, -52.3, O, 1.7, 1.7)])),
 (194.4, "s", dict(clima="gelo", terra="canal", cam=[-3, 4.5, 16, 1, 3.4, -12], ate=[1, 3.4, 8, 2, 4, -22], naus=[nau(0, -4, 1.45, 2, -14, esc=6), nau(-3, 3, 1.45, -1, -6, esc=6)])),
 (197.9, "i", dict(n="satelite", rota=1, de=[.62, .46, .8], ate=[.5, .56, 1])),
 (201.9, "s", dict(clima="gelo", terra="canal", cam=[4, 9, 4, 2, 4, -20], ate=[2, 7, -4, 0, 4, -30], naus=[nau(1, -13, 1.5, 2, -19, esc=5.5), nau(4, -7, 1.5, 4, -13, esc=5.5), nau(0, -26, 1.6, 0, -32, esc=5.5)])),
 (204.6, "s", dict(clima="noite", terra="canal", cam=[-2, 2.6, 12, 4, 3, -8], ate=[-1, 2.6, 6, 5, 3, -14], naus=[nau(-3, -8, 1.45, -1.5, -14, esc=6)], fogos=[[8.6, 0, -8], [6.6, 0, -18], [-15.6, 0, -22], [6.0, 0, -30], [7.4, 0, -40]], gente=[dict(x=8.4, z=-6, n=4, larg=1, fundo=2, cor="#6d4a30"), dict(x=6.4, z=-16, n=4, larg=1, fundo=2, cor="#6d4a30")])),
 (211.2, "i", dict(n="mapa_estreito", de=[.42, .72, .62], ate=[.6, .62, .5])),
 (215.0, "s", dict(clima="gelo", terra="canal", cam=[-5, 3.4, 13, 0, 6.2, -8], ate=[-3, 3, 11, 0, 6.2, -8], naus=[nau(3, -8, 1.5, 2.6, -7, -1.4, esc=7, marca=VERM), nau(-4, -16, 1.5, -4, -18, esc=6.5, marca=OURO)])),
 (218.4, "d", dict(e="VOLTAR", d="SEGUIR")),
 (222.4, "g", g([-62, -46, 2.3, 12], [-20, 14, 2.6, 12], [12, 0], n=1, larga=1, verde=1, rot=[("ESPANHA", -4, 42, B, 1.2, 1.8)])),
 (227.0, "i", dict(n="americas", de=[.5, .4, .9], ate=[.52, .78, .5])),
 (232.7, "d", dict(e="VOLTAR", d="SEGUIR", lado=1, em=1.1)),
 (234.6, "g", g([-69.5, -53.2, 1.27, 8], [-66.5, -52.2, 1.36, 10], [11.6, 12.6], n=4, foge=[.7, 6.2], rot=[("SAN ANTONIO", -61, -49.6, R, 1, 1)])),
 # 6. Pacífico
 (241.1, "g", g([-72, -52.5, 1.4, 10], [-78, -45, 1.75, 14], [12.2, 14], n=3)),
 (243.6, "s", dict(clima="calmo", cam=[-7, 3.2, 14, 0, 3.4, -8], ate=[0, 2.6, 12, 0, 3.6, -9], naus=[nau(-8, -9, .2, -6, esc=7), nau(1, -5, .2, 3, esc=7), nau(9, -13, .2, 11, esc=7)])),
 (249.8, "g", g([-95, -28, 2.1, 14], [-165, -4, 2.7, 12], [14, 16.6], n=3, larga=1, rot=[("ÁSIA?", -112, -10, A, 1.4, .3, 2.1), ("ÁSIA", 122, 16, O, 1.7, 2.9)])),
 (254.8, "s", dict(clima="calmo", cam=[0, 14, 24, 0, 5, -14], ate=[0, 21, 34, 0, 5, -14], naus=[nau(-4, -12, .1, -2, esc=5), nau(3, -9, .1, 5, esc=5), nau(9, -15, .1, 11, esc=5)])),
 (258.2, "o", dict(n=["agua"])), (259.5, "o", dict(n=["biscoito"])), (261.7, "o", dict(n=["serragem"])), (263.2, "o", dict(n=["couro"])), (265.4, "o", dict(n=["rato"])),
 (268.9, "i", dict(n="victoria", de=[.5, .48, .86], ate=[.5, .42, .5], f="contrast(1.05) saturate(.7) brightness(.62)")), (274.9, "o", dict(n=["laranja"])),
 (278.0, "s", dict(clima="tarde", cam=[-5, 2, 16, 0, 6, -6], ate=[-6, 2, 18, 0, 6, -6], naus=[nau(0, -6, .15, 1.5, esc=8)])),
 (280.3, "s", dict(clima="gelo", terra="canal", cam=[-3, 3, 10, 2, 3.4, -10], ate=[-2, 3, 9, 2, 3.4, -14], naus=[nau(1, -9, 1.5, 3, -24, esc=7)])),
 (284.2, "g", g([-160, -2, 2.4, 14], [-213, 12, 1.6, 14], [18, 21], n=3, rot=[("GUAM", 146.5, 16.8, O, 1.3, 2.9)])),
 (289.1, "s", dict(clima="tropical", terra="praia", palmeiras=14, cam=[-6, 2.4, 9, 0, 2.4, -9], ate=[-3, 2.2, 6, 0, 2.4, -10], gente=[dict(x=2, z=-9, n=22, larg=13, fundo=5, cor="#8a5a38", lanca=1)], bote=[dict(de=[-6, 0, 2], ate=[-2.4, 0, -.6], g=5)])),
 # 7. Mactan
 (292.6, "g", g([-220, 13, 1.8, 18], [-233, 11, 1.45, 14], [21, 23], n=3, rot=[("FILIPINAS", 131.5, 16.6, O, 1.3, 1.6)])),
 (296.4, "r", dict(n="magalhaes", z=1)),
 (299.7, "s", dict(clima="tropical", terra="praia", palmeiras=18, cam=[-5, 2.2, 3, 0, 2.1, -10], ate=[-2, 2, 1.4, 0, 2.1, -11], gente=[dict(x=2.8, z=-11, n=20, larg=7, fundo=5, cor="#9a6238", ry=-1), dict(x=-2.8, z=-10.5, n=10, larg=4, fundo=4, cor="#a8463a", ry=1), dict(x=.6, z=-8.6, cor="#e0b040", h=1.05, ry=-1.2), dict(x=-.8, z=-8.6, cor="#d8d8d8", h=1.05, ry=1.2)])),
 (303.9, "g", g([-235.6, 10.6, 1.24, 10], [-235.9, 11.0, 1.13, 5], [23, 23.001], n=0, perto=[121, 127, 7.5, 13], rot=[("CEBU", 123.2, 10.75, B, 1, 0, 3.8), ("MACTAN", 124.15, 9.95, R, 1.1, .9)])),
 (309.0, "d", dict(e="IGNORAR", d="LUTAR")),
 (314.8, "i", dict(n="molucas", de=[.45, .6, .7], ate=[.5, .6, .5])),
 (318.4, "s", dict(clima="tropical", cam=[-7, 3, 11, 0, 1.6, -3], ate=[-4, 2.6, 9, 1, 1.6, -4], naus=[nau(-10, -20, .1, esc=7), nau(4, -24, .1, esc=7), nau(15, -21, .1, esc=7)], bote=[dict(de=[-4, .1, -1], ate=[1, .1, -1], g=6), dict(de=[-6, .1, -5], ate=[-1, .1, -5], g=6), dict(de=[-1, .1, -8], ate=[4, .1, -8], g=6)])),
 (323.2, "s", dict(clima="tropical", terra="praia", palmeiras=10, cam=[-3, 5, -20, 0, 1, 10], ate=[-1, 4, -17, 0, 1, 12], naus=[nau(-9, 34, .1, esc=7), nau(4, 38, .1, esc=7), nau(16, 35, .1, esc=7)], bote=[dict(de=[-4, -1.5, 13], ate=[-3, -1.5, 9], g=5), dict(de=[3, -1.5, 14], ate=[3, -1.5, 10], g=5)])),
 (329.3, "s", dict(clima="tropical", terra="praia", palmeiras=16, treme=.05, cam=[-7, 3.2, 9, 0, 1.4, -8], ate=[-4, 3.4, 8, 0, 1.4, -10], gente=[dict(x=0, z=1.5, n=49, larg=10, fundo=4, cor="#b8bcc2", ry=3.1, anda=-.45), dict(x=0, z=-19, n=430, larg=42, fundo=11, cor="#8a5530", lanca=1, anda=.35)])),
 (335.4, "s", dict(clima="tropical", terra="praia", palmeiras=16, treme=.08, cam=[7, 2.0, -1, -2, 1.8, -13], ate=[5, 1.9, -2.4, -2, 1.8, -14], gente=[dict(x=0, z=-15, n=430, larg=40, fundo=11, cor="#8a5530", lanca=1, anda=.6)])),
 (340.0, "i", dict(n="mactan", de=[.62, .45, .76], ate=[.74, .5, .5], f="contrast(1.1) sepia(.35) brightness(.86)")),
 (344.2, "s", dict(clima="tarde", terra="praia", cam=[-3, 2, 6, 0, .8, -6], ate=[-3, 2.6, 4, 0, .9, -6], gente=[], espada=[.4, -4.6])),
 (347.0, "d", dict(e="NÃO LUTAR", d="LUTAR", lado=0, em=.6)),
 (348.7, "g", g([-236, 6, 1.9, 14], [-368, 24, 2.9, 10], [23, 39], n=1, larga=1, verde=1, rot=[("ESPECIARIAS", 135, -4, O, 1, .7, 3.2)])),
 # 8. volta
 (355.0, "s", dict(clima="tarde", terra="praia", palmeiras=12, cam=[-3, 1.9, -3, 0, 1.9, -11], ate=[-2, 1.8, -5, 0, 1.9, -11], gente=[dict(x=.6, z=-10, cor="#d0a050", ry=-.3)])),
 (360.0, "o", dict(n=["carta"], muda=3.5)),
 (364.4, "s", dict(clima="noite", terra="praia", palmeiras=16, treme=.05, clarao=3.6, cam=[-5, 2.4, 0, 0, 1.9, -13], ate=[-3, 2.2, -3, 0, 1.9, -13], fogos=[[0, 0, -13], [6, 0, -15], [-6.5, 0, -15.5]], gente=[dict(x=-1, z=-11.4, n=14, larg=6, fundo=2, cor="#a8463a"), dict(x=1, z=-16.5, n=60, larg=20, fundo=4, cor="#7a4a2c", lanca=1)])),
 (371.0, "s", dict(clima="noite", terra="praia", palmeiras=12, cam=[-2.4, 1.8, -5, 0, 1.8, -11], ate=[-1.8, 1.8, -7, 0, 1.8, -11], fogos=[[3.4, 0, -13]], gente=[dict(x=.2, z=-10, cor="#d0a050", ry=-.3)])),
 (376.1, "s", dict(clima="noite", cam=[-6, 3, 17, 0, 4.4, -6], ate=[-4, 2.6, 15, 0, 4.4, -6], naus=[nau(0, -6, .1, esc=8, fogo=1.6), nau(-13, -16, .1, esc=6), nau(13, -18, .1, esc=6)])),
 (380.8, "g", g([-236, 8, 1.55, 14], [-233, 2, 1.4, 12], [23, 27], n=2, rot=[("ILHAS DAS ESPECIARIAS", 131, -2.4, O, 1.1, 2)])),
 (384.4, "o", dict(n=["cravo"])),
 (386.5, "s", dict(clima="tropical", cam=[-7, 3, 17, 0, 4, -6], ate=[-3, 2.6, 15, 1, 4, -6], naus=[nau(0, -6, .1, esc=8, tomba=1.2), nau(11, -16, .1, 15, esc=6.5)])),
 (390.7, "s", dict(clima="dia", cam=[8, 3, 17, 0, 4.6, -5], ate=[3, 2.6, 15, 0, 4.6, -5], naus=[nau(-3, -5, .2, 1, esc=8.5)])),
 (394.2, "r", dict(n="elcano2")), (397.0, "d", dict(e="PACÍFICO", d="OESTE", lado=1, em=2.8)),
 (400.4, "g", g([-233, -6, 1.8, 12], [-262, -20, 2.1, 12], [27, 30.5], n=1, verde=1, larga=1, rot=[("MARES DE PORTUGAL", 92, -8, R, 1.1, .8)])),
 (405.5, "s", dict(clima="tempestade", raios=[.5, 1.7], cam=[-8, 4, 11, 0, 3, -5], ate=[-5, 3.4, 9, 1, 3, -5], naus=[nau(-3, -5, .2, 2, esc=8)])),
 (407.8, "i", dict(n="caboverde", de=[.74, .35, .5], ate=[.74, .42, .4], f="contrast(1.05) brightness(.9)")),
 (412.4, "o", dict(n=["calendario"], muda=5.1)),
 (419.1, "g", g([-10, 10, 3.5, 8], [-370, 10, 3.5, 8], [0, 39], larga=1)),
 (422.6, "g", g([-27, 22, 2.2, 14], [-10, 35, 1.7, 20], [36, 38.95], n=1, verde=1, rot=[("ESPANHA", -3, 40.6, B, 1.3, 1.6)])),
 (428.7, "s", dict(clima="dia", terra="praia", cam=[-4, 2, -17, .5, 2.2, 0], ate=[-2.4, 2, -15, .5, 2.2, 0], naus=[nau(3, 14, .1, esc=8)], gente=[dict(x=0, z=-9, n=18, larg=7, fundo=2.4, cor="#94724a", ry=3.1)])),
 (430.8, "o", dict(n=["cravo", "moedas"])),
 # 9. veredito
 (437.1, "r", dict(n="magalhaes")), (439.3, "d", dict(e="GÊNIO", d="TEIMOSO", lado=2, em=.3)), (441.3, "i", dict(n="satelite", de=[.55, .5, .7], ate=[.5, .56, .9])), (443.0, "i", dict(n="mactan", de=[.74, .5, .5], ate=[.7, .5, .6], f="contrast(1.1) sepia(.35) brightness(.86)")),
 (444.3, "s", dict(clima="noite", terra="baia", cam=[-3, 6, 22, 0, 6.4, -9], ate=[-1, 5, 20, 0, 6.4, -9], naus=frota(dx=.4, marca=[OURO, VERM, VERM, VERM, OURO]))),
 (445.7, "s", dict(clima="gelo", terra="canal", cam=[2, 5, 6, 1, 4, -18], ate=[1, 4.5, 4, 1, 4, -20], naus=[nau(1, -10, 1.5, 1, -13, esc=6)])), (446.5, "o", dict(n=["rato"])),
 (447.3, "s", dict(clima="calmo", cam=[-4, 3, 13, 0, 3.4, -7], ate=[0, 2.6, 11, 0, 3.4, -7], naus=[nau(0, -7, .2, 2, esc=8)])),
 (449.1, "s", dict(clima="tarde", terra="praia", cam=[3, 2, 5, 0, .8, -7], ate=[2.6, 2, 3, 0, .9, -6], gente=[], espada=[.4, -4.6])),
 (450.9, "r", dict(n="elcano2")), (454.0, "s", dict(clima="dia", cam=[6, 3, 16, 0, 4.8, -5], ate=[2, 2.6, 14, 0, 4.8, -5], naus=[nau(-3, -5, .2, 0, esc=8.5)])),
 (456.5, "g", g([-68, -52, 1.6, 10], [-71, -53.5, 1.3, 8], [10.5, 12], n=3)), (458.6, "d", dict(e="VOLTAR", d="SEGUIR", lado=2, em=0)),
]
# títulos: início, fim, posição (e = esquerda, c = centro alto), linhas (texto, tamanho, cor, entra em)
T = [
 (.15, 4.1, "e", [("O HOMEM DA", 110, B), ("PRIMEIRA VOLTA", 150, O), ("AO MUNDO", 150, O)]), (5.7, 7.7, "c", [("MORREU NO MEIO DO CAMINHO", 120, R)]),
 (8.0, 11.3, "c", [("5 NAVIOS SAÍRAM", 110, B), ("SÓ 1 VOLTOU", 130, O, 9.8)]), (13.8, 16.2, "e", [("UM", 110, B), ("REBELDE", 210, R)]), (18.2, 19.6, "c", [("DECISÃO POR DECISÃO", 120, O)]),
 (25.9, 27.2, "e", [("ERA", 100, B), ("PORTUGUÊS", 190, O)]), (33.9, 34.9, "c", [("PELO OESTE!", 150, O)]), (38.0, 40.7, "c", [("CRAVO = FORTUNA", 130, O)]), (43.5, 46.6, "e", [("REI DE PORTUGAL", 110, B), ("NÃO!", 280, R, 45.9)]),
 (56.4, 57.9, "e", [("REI CARLOS", 110, B), ("ACEITO!", 230, G, 57.0)]), (59.2, 63.0, "c", [("5 NAVIOS", 120, B), ("≈ 240 HOMENS", 120, O, 60.4)]), (63.3, 67.8, "c", [("CAPITÃES ESPANHÓIS", 105, R), ("CHEFE PORTUGUÊS", 105, O, 65.7)]),
 (68.2, 70.0, "e", [("SETEMBRO DE", 100, B), ("1519", 260, O)]), (80.6, 82.9, "c", [("CARTAGENA × MAGALHÃES", 110, R)]), (83.3, 86.2, "c", [("PRISIONEIRO", 150, R, 85.4)]), (90.5, 92.7, "c", [("O INIMIGO VAI JUNTO", 120, R)]),
 (96.2, 99.4, "c", [("2 SEMANAS DE DESCANSO", 110, O)]), (99.7, 103.0, "c", [("A ÚLTIMA PARTE FÁCIL", 110, B)]), (110.7, 112.5, "c", [("E O FRIO CHEGA", 140, A)]),
 (113.0, 116.9, "e", [("MARÇO DE", 90, B), ("1520", 220, O)]), (120.3, 122.4, "c", [("“VAMOS VOLTAR!”", 100, B), ("NÃO.", 150, R, 121.5)]), (122.9, 128.7, "c", [("MOTIM!", 210, R, 123.6)]), (129.0, 133.9, "c", [("2 CONTRA 3", 150, B)]),
 (145.3, 146.8, "c", [("MORTO!", 220, R)]), (150.4, 153.1, "c", [("O JOGO VIROU", 110, B), ("3 CONTRA 2", 140, O, 151.2)]), (153.2, 154.4, "c", [("RENDIDOS", 150, G)]), (154.8, 156.2, "e", [("EXECUTADO", 130, R, 155.4)]), (158.2, 161.3, "c", [("NUNCA MAIS FOI VISTO", 115, B, 159.6)]),
 (163.6, 166.5, "e", [("JUAN SEBASTIÁN", 90, B), ("ELCANO", 230, O)]), (173.2, 175.1, "e", [("GIGANTES?", 170, O, 174.2)]), (175.4, 177.8, "c", [("EXAGERO!", 150, B)]), (178.2, 180.8, "c", [("PATAGÕES", 130, B, 179.8)]),
 (187.6, 189.9, "c", [("NAUFRÁGIO", 170, R, 187.9)]), (190.3, 192.6, "e", [("OUTUBRO DE", 90, B), ("1520", 210, O)]), (195.0, 197.8, "c", [("NÃO ACABA...", 130, A)]), (198.0, 201.8, "c", [("A PASSAGEM!", 170, O)]), (202.1, 204.5, "c", [("UM LABIRINTO", 140, A)]), (207.6, 211.1, "c", [("TERRA DO FOGO", 160, O, 210.0)]),
 (212.6, 214.9, "c", [("ESTÊVÃO GOMES", 130, B)]), (216.4, 218.3, "c", [("“VAMOS VOLTAR”", 130, R)]), (222.6, 226.9, "c", [("VIVO E FAMOSO", 120, G), ("COM UMA FROTA NOVA", 100, B, 224.6)]), (227.2, 232.6, "c", [("OU PERDER TUDO", 130, R), ("ESTREITO DE ???", 130, O, 230.8)]), (235.6, 239.6, "c", [("FOGE!", 180, R)]),
 (241.6, 243.5, "e", [("38 DIAS", 150, O), ("NO ESTREITO", 90, B)]), (248.7, 249.7, "c", [("PACÍFICO", 220, A)]), (252.8, 254.7, "c", [("MUITO ERRADO!", 130, R)]), (255.0, 258.1, "c", [("1 MÊS", 150, B), ("2 MESES", 170, O, 255.6)]),
 (258.4, 259.4, "e", [("ÁGUA PODRE", 130, G)]), (259.7, 261.6, "e", [("BISCOITO", 110, B), ("COM BICHO", 140, O, 260.6)]), (262.2, 263.1, "e", [("SERRAGEM", 150, O)]), (263.5, 265.3, "e", [("COURO", 170, O)]), (265.6, 268.8, "e", [("RATO", 190, R), ("À VENDA", 130, B, 267.4)]),
 (269.5, 274.8, "c", [("ESCORBUTO", 190, R, 269.9)]), (276.4, 277.9, "c", [("VITAMINA C", 170, O)]), (278.2, 280.2, "c", [("19 MORTOS", 170, R, 278.7), ("OU MAIS", 80, B, 279.2)]), (281.7, 284.0, "c", [("A COMIDA FOI EMBORA", 115, R)]), (284.5, 287.0, "e", [("+3 MESES", 170, O), ("NO MAR", 100, B)]), (290.2, 292.5, "c", [("CONFLITO", 160, R)]),
 (293.0, 296.2, "e", [("MARÇO DE", 90, B), ("1521", 210, O)]), (296.7, 299.6, "e", [("VENCEU?", 210, O, 298.6)]), (300.0, 303.8, "c", [("HUMABON", 140, O), ("ALIADO", 100, G, 301.7)]), (306.2, 308.9, "c", [("LAPU-LAPU", 130, O), ("NÃO OBEDECE", 120, R, 307.7)]), (315.0, 318.3, "c", [("ESSA ERA A MISSÃO", 125, O)]), (321.0, 323.1, "c", [("ALIADOS SÓ ASSISTEM", 115, R)]),
 (323.4, 324.9, "c", [("27 DE ABRIL DE 1521", 125, O)]), (327.6, 329.2, "c", [("CANHÕES NÃO ALCANÇAM", 110, R)]), (330.9, 335.3, "c", [("49", 190, B), ("CONTRA 1.500?", 130, R, 335.0 - .1)]), (335.4, 340.0, "c", [("CONTRA 1.500?", 170, R)]), (344.4, 346.9, "c", [("MORRE EM MACTAN", 140, R, 344.8)]), (352.1, 354.9, "c", [("A VOLTA SERIA DELE", 120, G)]),
 (356.7, 359.9, "c", [("ENRIQUE, O INTÉRPRETE", 110, O, 357.1)]), (366.2, 367.9, "c", [("UM BANQUETE...", 130, O)]), (368.0, 370.9, "c", [("ARMADILHA!", 200, R)]), (374.3, 376.0, "c", [("NINGUÉM TEM CERTEZA", 110, B)]), (378.7, 380.7, "c", [("CONCEPCIÓN", 130, R)]), (384.6, 386.4, "c", [("PORÕES CHEIOS", 130, O)]),
 (386.8, 390.6, "c", [("TRINIDAD FAZ ÁGUA", 120, R, 388.0)]), (391.7, 394.1, "c", [("VICTORIA", 170, O)]), (394.4, 396.9, "e", [("ELCANO!", 230, O)]), (405.6, 407.7, "c", [("SEM COMIDA", 150, R)]), (408.1, 412.3, "e", [("CABO VERDE", 130, B), ("TRIPULAÇÃO PRESA", 100, R, 410.0)]), (419.6, 422.5, "c", [("−1 DIA", 220, O, 421.0)]), (422.9, 425.5, "e", [("6 DE SETEMBRO DE", 80, B), ("1522", 220, O)]), (428.9, 430.7, "c", [("1 NAVIO", 120, B), ("18 HOMENS", 160, O, 429.7)]), (431.0, 437.0, "c", [("VALIA MAIS QUE", 90, B, 433.0), ("A VIAGEM INTEIRA", 130, O, 433.9)]),
 (437.4, 439.2, "e", [("GÊNIO", 160, G), ("OU TEIMOSO?", 130, R, 438.2)]), (444.4, 445.6, "c", [("O MOTIM", 150, B)]), (445.7, 446.4, "c", [("O FRIO", 150, B)]), (446.5, 447.2, "c", [("A FOME", 150, B)]), (447.3, 449.0, "c", [("O OCEANO", 150, O)]), (449.3, 450.8, "c", [("MENOS A HORA DE PARAR", 110, R)]),
 (451.3, 453.9, "e", [("POUPADO", 180, G)]), (454.9, 456.4, "c", [("O VICTORIA VOLTOU", 120, O)]), (456.7, 458.5, "c", [("AGORA É COM VOCÊ", 140, O)]), (462.6, 466, "c", [("COMENTA AÍ!", 150, O)]),
]
# número da decisão nas placas
DEC = {46.7: "DECISÃO 1", 86.3: "DECISÃO 2", 134.0: "DECISÃO 3", 232.7: "DECISÃO 4", 309.0: "DECISÃO 5", 397.0: "ÚLTIMA DECISÃO", 218.4: "E SE...?", 347.0: "E SE...?", 458.6: "E VOCÊ?", 21.7: "O QUE VOCÊ ACHA?", 439.3: "PRA MIM: OS DOIS"}
fim_d = {a: (b if a != 458.6 else 462.5) for (a, *_), (b, *_) in zip(C, C[1:] + [(TOTAL,)])}
for a, n in DEC.items(): T.append((a + .1, fim_d[a], "c", [(n, 130, O if "E " not in n else G)]))
PERDAS = [["SANTIAGO", 188.0], ["SAN ANTONIO", 236.0], ["CONCEPCIÓN", 379.0], ["TRINIDAD", 388.8], ["VICTORIA", 9999]]
PLACAR = [[188.0, 189.95], [235.6, 241.0], [378.2, 380.75], [388.3, 392.0]]
planos = [dict(a=a, b=b, t=t, d=d) for (a, t, d), (b, *_) in zip(C, C[1:] + [(TOTAL,)])]
for x, y in zip(planos, planos[1:]): assert y["a"] > x["a"], (x["a"], y["a"])
IMP = [5.7, 9.8, 45.9, 57.0, 85.4, 123.6, 145.3, 151.2, 174.2, 187.9, 198.0, 235.6, 248.7, 269.9, 278.7, 287.2, 307.7, 329.3, 344.8, 363.5, 368.0, 379.0, 394.4, 417.5, 421.0, 429.7, 433.9, 456.7]
json.dump(dict(total=TOTAL, planos=planos, titulos=T, perdas=PERDAS, placar=PLACAR, impactos=IMP, partes=V["partes"]), open(f"{S}/plano.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# legendas: até 5 palavras, no máximo 26 letras
NUM = [("mil e quinhentos", "1.500"), ("duzentos e quarenta", "240"), ("trinta e oito", "38"), ("quarenta e nove", "49"), ("Vinte e sete", "27")]
w = [dict(x) for x in V["palavras"]]; i = 0
while i < len(w):
    for frase, n in NUM:
        k = len(frase.split()); tx = " ".join(x["w"] for x in w[i:i + k])
        if re.sub(r"[.,!?:]", "", tx) == frase:
            w[i:i + k] = [dict(w[i], w=n + (tx[-1] if tx[-1] in ".,!?:" else ""), e=w[i + k - 1]["e"])]; break
    i += 1
L, gr = [], []
def fecha():
    global gr
    if gr: L.append(dict(x=[[re.sub(r"[.,:]+(?=$)", "", x["w"]).upper(), x["s"]] for x in gr], a=round(gr[0]["s"] - .04, 2), b=round(gr[-1]["e"] + .12, 2)))
    gr = []
for i, x in enumerate(w):
    if gr and (len(gr) >= 5 or sum(len(y["w"]) + 1 for y in gr) + len(x["w"]) > 26): fecha()
    gr.append(x)
    if re.search(r"[.,?!:]$", x["w"]) or (i + 1 < len(w) and w[i + 1]["s"] - x["e"] > .3): fecha()
fecha()
for a, b in zip(L, L[1:]): a["b"] = b["a"] if b["a"] - a["b"] < .25 else a["b"]
json.dump(L, open(f"{S}/legendas.json", "w", encoding="utf-8"), ensure_ascii=False)
dur = sorted(p["b"] - p["a"] for p in planos)
print(len(planos), "cenas, plano médio", round(dur[len(dur) // 2], 1), "s, maior", round(dur[-1], 1), "s;", len(T), "títulos;", len(L), "legendas; total", TOTAL)
