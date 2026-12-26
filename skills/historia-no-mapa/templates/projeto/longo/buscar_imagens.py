"""Procura imagens livres no Wikimedia Commons (só lista: nome, tamanho, licença). Uso: python3 buscar_imagens.py"""
import json, time, urllib.parse, urllib.request
BUSCAS = ["Karl V Orley", "Sevilla Alonso Sánchez Coello", "Patagonian giants", "Magellan 1521 Mactan", "Pigafetta Cebu", "scurvy illustration", "black rat engraving", "Magellan strait painting ships", "Elcano painting"]
for b in BUSCAS:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{b} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 7,
                                "prop": "imageinfo", "iiprop": "size|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist|DateTimeOriginal"})
    r = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": "Mozilla/5.0 (compatible; image-fetch/1.0)"})
    try:
        d = json.load(urllib.request.urlopen(r, timeout=40))
    except Exception as e:
        print("FALHA", b, e); time.sleep(10); continue
    print("##", b)
    for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
        i = p["imageinfo"][0]; m = i.get("extmetadata", {})
        print("  ", p["title"][5:110], f"{i['width']}x{i['height']}", m.get("LicenseShortName", {}).get("value"))
    time.sleep(5)
