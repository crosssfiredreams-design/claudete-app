from PIL import Image, ImageDraw, ImageFont
from langs import font_for
W, H = 2400, 1800
ROWS = [([("Kocham cię", 0), ("Te iubesc", 0), ("Nakupenda", 0)], 70),
        ([("Aku cinta kamu", 0), ("Ljubim te", 0)], 74),
        ([("Te quiero", 0), ("사랑해요", 0), ("Ti amo", 0)], 78),
        ([("Je t'aime", 0), ("Ich liebe dich", 0)], 92),
        ([("Eu te amo", 1)], 190),
        ([("I love you", 1)], 160),
        ([("Я тебя люблю", 0), ("愛してる", 0)], 90),
        ([("Seni seviyorum", 0), ("أحبك", 0), ("Mahal kita", 0)], 78),
        ([("मैं तुमसे प्यार करता हूँ", 0), ("Σ' αγαπώ", 0)], 74),
        ([("Jag älskar dig", 0), ("我爱你", 0), ("Szeretlek", 0)], 72),
        ([("Ngiyakuthanda", 0), ("Ik hou van jou", 0)], 68)]
base = Image.new('L', (W, H), 0); hi = Image.new('L', (W, H), 0)
db, dh = ImageDraw.Draw(base), ImageDraw.Draw(hi)
tot = sum(s * 1.38 for _, s in ROWS); y = (H - tot) / 2
for items, s in ROWS:
    fs = [ImageFont.truetype(font_for(t, True), s, layout_engine=ImageFont.Layout.RAQM) for t, _ in items]
    ws = [f.getlength(t) for f, (t, _) in zip(fs, items)]; gap = s * .9
    x = (W - sum(ws) - gap * (len(ws) - 1)) / 2
    for f, (t, h), w in zip(fs, items, ws):
        (dh if h else db).text((x, y), t, font=f, fill=255)
        x += w + gap
    y += s * 1.38
base.save('heroB.png'); hi.save('heroH.png')
