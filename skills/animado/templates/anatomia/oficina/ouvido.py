"""Canal do ouvido reaproveitado do #28: orelha de fora e corte de dentro (canal, pelos, tímpano, ossinhos)."""
import v28_cotonete as C
from lote3 import *

XC, TY = C.XC, C.TY; ORE, OX, OY = C.ORE, C.BX, C.BY; meia, YM0 = C.meia, C.YM0
CAM_ORE = [(-4, (176, 280, 1.8)), (-2.8, (176, 276, 1.6)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (172, 286, 1.7)), (2.4, (OX, OY, 2.4))]


def orelha(te, verm=.7):
    im = ORE.copy(); v = rampa(te, .3, 1.6) if te > 0 else 0; q = np.hypot((FX_ - OX) / 74., (FY_ - OY) / 74.); m = np.hypot((FX_ - 180) / 88., (FY_ - 250) / 150.) < 1
    if v > 0 and verm: pintura(im, m & (q < 1), '#ff2030', np.clip(1.1 - q, 0, 1) * verm * v)
    return im


def canal(t, q=0., som=0., pelo=None, meio=None):
    """devolve (im, ym). q = empurrão no tímpano, som = vibração, pelo(y) = quanto deita, meio(im, ym) desenha antes do tímpano."""
    im = C.CAN.copy(); im[C.VAO] = np.clip(40 + 26 * (1 - np.minimum(YY[C.VAO, None], 420) / 420.) * np.array([.9, 1.4, 2.4]), 0, 255).astype(np.uint8); ym = YM0 + q * np.exp(-((X - XC) / 40.) ** 2) + som
    for l, y, L in C.PELOS: x0 = XC + l * meia(y); e = pelo(y) if pelo else -5; tubo(im, [(x0, y), (x0 - l * L * .6, y + e * .4), (x0 - l * L, y + e)], 3, '#2a1408', '#5a3418', None)
    meio and meio(im, ym); dx = som * .8; os = ['#b8a880', '#dccfa8', '#f4ecd0', '#ffffff']; al = np.zeros((H, W), bool); y0 = float(ym[XC]) + 6
    carne(im, al, [(XC + 3, y0 + 4, 8, XC - 26, y0 + 58 + dx, 11), (XC - 26, y0 + 58 + dx, 17, XC - 32, y0 + 70 + dx, 17)], k=4, tons=os, borda='#5a4a28'); carne(im, al, [(XC - 6, y0 + 76 + dx, 15, XC + 12, y0 + 98 + dx, 9), (XC + 12, y0 + 98 + dx, 8, XC + 30, y0 + 106 + dx, 7)], k=4, tons=os, borda='#5a4a28')
    for e, c in ((11, '#5a4a28'), (7, '#f4ecd0')): elp(im, XC + 54, y0 + 108 + dx, 19, 14, c, 0, e)
    tubo(im, [(XC + 76, y0 + 90 + dx), (XC + 76, y0 + 128 + dx)], 9, '#5a4a28', '#f4ecd0', '#ffffff')
    for l in (-1, 1): bol(im, XC + l * 76, YM0[XC + l * 76] + 5, 11, '#7a3048'); bol(im, XC + l * 76, YM0[XC + l * 76] + 5, 9, '#ffb8c4')
    m = (YY > ym) & (YY < ym + 9) & (np.abs(X - XC) < 72)[None]; im[m] = cor('#ffc8c4'); im[m & (YY < ym + 3)] = cor('#fff0e8'); im[m & (YY > ym + 7)] = cor('#a84a5a'); im[m & (XX % 11 < 1)] = cor('#e88a94'); return im, ym


def ondas(im, t, ate=370, c='#8af0ff'):
    for k in range(4): y = 40 + ((t * .9 + k / 4) % 1) * (ate - 40); cv2.ellipse(im, (XC, int(y - 20)), (54, 18), 0, 20, 160, cor(c).tolist(), 4)
def zumbido(im, t, cs='#ffe04a'): [cv2.polylines(im, [np.array([(XC - 120 + k * 60 + 16 * sen(v * 9 + t * 20), 480 + 18 * k % 40 + v * 60) for v in np.linspace(0, 1, 12)], np.int32)], False, cor(cs).tolist(), 3) for k in range(5) if int(t * 9 + k) % 2]
def irrita(im, t, f, y0=250, y1=400):
    """parede do canal vermelha e inchada."""
    if f > 0: d = np.abs(np.abs(XX - XC) - meia(YY.astype(float)) - 12); pintura(im, (d < 26) & (YY > y0) & (YY < y1), '#ff2030', np.clip(1.2 - d / 26., 0, 1) * .6 * f)
