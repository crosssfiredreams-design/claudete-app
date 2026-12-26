"""Baixa versões reduzidas (1920) das imagens livres e anota autor e licença em FONTES.md. Uso: python3 baixar_imagens.py"""
import json, os, re, time, urllib.parse, urllib.request
P = os.path.dirname(os.path.abspath(__file__)); D = f"{os.path.dirname(P)}/public/longo"; os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (compatible; image-fetch/1.0)"}
ITENS = {
    "mactan": "Magellans Ermordung.jpg", "manuel": "Portrait of King Manuel I, Belem Collection.JPG", "pigafetta": "The First Map of the Strait of Magellan, 1520 WDL3972.png",
    "americas": "Map of South America, 1593.jpg", "molucas": "B26056010I - Molvccae insvlae celeberrimae.jpg", "caboverde": "Maio, Santiago, Ribeira Grande e porto da Praia, Cabo Verde, Leipzig, 1748, vol. II, n.º 8.jpg",
    "elcano2": "Juan Sebastián Elcano, anonymous 19th century painting.jpg", "carlos": "Barend van Orley - Portrait of Charles V - Google Art Project.jpg", "cravo": "Syzygium aromaticum - Köhler–s Medizinal-Pflanzen-030.jpg",
}
def api(**k):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920, **k})
    return json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=40))["query"]["pages"].values()
pag = {p["title"][5:]: p["imageinfo"][0] for p in api(titles="|".join("File:" + x for x in ITENS.values())) if "imageinfo" in p}
time.sleep(4)
for termo, nome in (("Charles V Holy Roman Emperor portrait 1519", "carlos"), ("Medizinal-Pflanzen Plate 125", "cravo")):  # reserva: primeira imagem em domínio público
    if ITENS[nome] in pag and pag[ITENS[nome]]["width"] > 700: continue
    try: achou = sorted(api(generator="search", gsrsearch=termo + " filetype:bitmap", gsrnamespace=6, gsrlimit=8), key=lambda p: p["index"])
    except Exception as e: print("busca", nome, e); continue
    for p in achou: print("  opção", nome, p["title"], p["imageinfo"][0]["width"])
    if achou: ITENS[nome] = achou[0]["title"][5:]; pag[ITENS[nome]] = achou[0]["imageinfo"][0]
    time.sleep(4)
linhas = ["# Fontes das imagens do vídeo longo", "", "As imagens do piloto estão em ../FONTES.md.", ""]
for nome, t in ITENS.items():
    i = pag.get(t)
    if not i: print("não achei", nome, t); continue
    m = i["extmetadata"]; lic = m.get("LicenseShortName", {}).get("value", "?"); autor = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "desconhecido")).strip()[:120]
    f = f"{D}/{nome}.{'png' if t.lower().endswith('png') else 'jpg'}"
    if not os.path.exists(f):
        try: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(i.get("thumburl") or i["url"], headers=UA), timeout=60).read())
        except Exception as e:
            print("FALHA", nome, e); os.path.exists(f) and os.path.getsize(f) == 0 and os.remove(f); time.sleep(8); continue
        time.sleep(4)
    print("ok", nome, i["width"], "x", i["height"], lic)
    linhas.append(f"- **{nome}**: {autor}. {lic}. {i['descriptionurl']}")
open(f"{P}/FONTES.md", "w", encoding="utf-8").write("\n".join(linhas) + "\n")
