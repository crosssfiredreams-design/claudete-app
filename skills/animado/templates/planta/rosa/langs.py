# "eu te amo" em vários idiomas (nome do idioma em português, frase)
LANGS = [
    ("Português", "Eu te amo"), ("Inglês", "I love you"), ("Espanhol", "Te quiero"), ("Francês", "Je t'aime"),
    ("Italiano", "Ti amo"), ("Alemão", "Ich liebe dich"), ("Holandês", "Ik hou van jou"), ("Africâner", "Ek het jou lief"),
    ("Sueco", "Jag älskar dig"), ("Norueguês", "Jeg elsker deg"), ("Dinamarquês", "Jeg elsker dig"),
    ("Islandês", "Ég elska þig"), ("Finlandês", "Minä rakastan sinua"), ("Estoniano", "Ma armastan sind"),
    ("Letão", "Es tevi mīlu"), ("Lituano", "Aš tave myliu"), ("Polonês", "Kocham cię"), ("Tcheco", "Miluji tě"),
    ("Eslovaco", "Ľúbim ťa"), ("Húngaro", "Szeretlek"), ("Romeno", "Te iubesc"), ("Búlgaro", "Обичам те"),
    ("Russo", "Я тебя люблю"), ("Ucraniano", "Я тебе кохаю"), ("Bielorrusso", "Я цябе кахаю"),
    ("Sérvio", "Волим те"), ("Croata", "Volim te"), ("Esloveno", "Ljubim te"), ("Macedônio", "Те сакам"),
    ("Albanês", "Të dua"), ("Grego", "Σ' αγαπώ"), ("Turco", "Seni seviyorum"), ("Azerbaijano", "Səni sevirəm"),
    ("Cazaque", "Мен сені сүйемін"), ("Uzbeque", "Men seni sevaman"), ("Quirguiz", "Мен сени сүйөм"),
    ("Turcomeno", "Men seni söýýärin"), ("Mongol", "Би чамд хайртай"), ("Georgiano", "მიყვარხარ"),
    ("Armênio", "Ես քեզ սիրում եմ"), ("Hebraico", "אני אוהב אותך"), ("Árabe", "أحبك"), ("Persa", "دوستت دارم"),
    ("Urdu", "میں تم سے محبت کرتا ہوں"), ("Curdo", "Ez ji te hez dikim"), ("Hindi", "मैं तुमसे प्यार करता हूँ"),
    ("Bengali", "আমি তোমাকে ভালোবাসি"), ("Punjabi", "ਮੈਂ ਤੁਹਾਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ"), ("Guzerate", "હું તને પ્રેમ કરું છું"),
    ("Marati", "मी तुझ्यावर प्रेम करतो"), ("Nepalês", "म तिमीलाई माया गर्छु"), ("Tâmil", "நான் உன்னை காதலிக்கிறேன்"),
    ("Telugo", "నేను నిన్ను ప్రేమిస్తున్నాను"), ("Canarês", "ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ"),
    ("Malaiala", "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു"), ("Cingalês", "මම ඔයාට ආදරෙයි"), ("Tailandês", "ฉันรักคุณ"),
    ("Laosiano", "ຂ້ອຍຮັກເຈົ້າ"), ("Khmer", "ខ្ញុំស្រលាញ់អ្នក"), ("Birmanês", "ငါ မင်းကို ချစ်တယ်"),
    ("Vietnamita", "Anh yêu em"), ("Chinês", "我爱你"), ("Japonês", "愛してる"), ("Coreano", "사랑해요"),
    ("Indonésio", "Aku cinta kamu"), ("Malaio", "Saya cintakan awak"), ("Filipino", "Mahal kita"),
    ("Javanês", "Aku tresna marang kowe"), ("Sundanês", "Abdi bogoh ka anjeun"), ("Cebuano", "Gihigugma tika"),
    ("Havaiano", "Aloha au iā ʻoe"), ("Maori", "Kei te aroha au ki a koe"), ("Samoano", "Ou te alofa ia te oe"),
    ("Fijiano", "Au domoni iko"), ("Suaíli", "Nakupenda"), ("Zulu", "Ngiyakuthanda"), ("Xhosa", "Ndiyakuthanda"),
    ("Iorubá", "Mo nifẹ rẹ"), ("Igbo", "A hụrụ m gị n'anya"), ("Hauçá", "Ina son ka"), ("Amárico", "እወድሃለሁ"),
    ("Somali", "Waan ku jeclahay"), ("Malgaxe", "Tiako ianao"), ("Shona", "Ndinokuda"),
    ("Quiniaruanda", "Ndagukunda"), ("Lingala", "Nalingi yo"), ("Latim", "Te amo"), ("Esperanto", "Mi amas vin"),
    ("Galego", "Quérote"), ("Catalão", "T'estimo"), ("Basco", "Maite zaitut"), ("Irlandês", "Is breá liom thú"),
    ("Galês", "Rwy'n dy garu di"), ("Gaélico", "Tha gaol agam ort"), ("Bretão", "Da garout a ran"),
    ("Luxemburguês", "Ech hunn dech gär"), ("Maltês", "Inħobbok"), ("Feroês", "Eg elski teg"),
    ("Iídiche", "איך האָב דיך ליב"), ("Tártaro", "Мин сине яратам"), ("Tadjique", "Ман туро дӯст медорам"),
    ("Crioulo haitiano", "Mwen renmen ou"), ("Quíchua", "Munakuyki"), ("Guarani", "Rohayhu"),
    ("Corso", "Ti tengu caru"), ("Frísio", "Ik hâld fan dy"),
]
N = '/usr/share/fonts/truetype/noto/'
CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
RANGES = [((0x0590, 0x05FF), 'NotoSansHebrew-Regular.ttf'), ((0x0600, 0x06FF), 'NotoSansArabic-Regular.ttf'),
          ((0x0900, 0x097F), 'NotoSansDevanagari-Regular.ttf'), ((0x0980, 0x09FF), 'NotoSansBengali-Regular.ttf'),
          ((0x0A00, 0x0A7F), 'NotoSansGurmukhi-Regular.ttf'), ((0x0A80, 0x0AFF), 'NotoSansGujarati-Regular.ttf'),
          ((0x0B80, 0x0BFF), 'NotoSansTamil-Regular.ttf'), ((0x0C00, 0x0C7F), 'NotoSansTelugu-Regular.ttf'),
          ((0x0C80, 0x0CFF), 'NotoSansKannada-Regular.ttf'), ((0x0D00, 0x0D7F), 'NotoSansMalayalam-Regular.ttf'),
          ((0x0D80, 0x0DFF), 'NotoSansSinhala-Regular.ttf'), ((0x0E00, 0x0E7F), 'NotoSansThai-Regular.ttf'),
          ((0x0E80, 0x0EFF), 'NotoSansLao-Regular.ttf'), ((0x1000, 0x109F), 'NotoSansMyanmar-Regular.ttf'),
          ((0x10A0, 0x10FF), 'NotoSansGeorgian-Regular.ttf'), ((0x0530, 0x058F), 'NotoSansArmenian-Regular.ttf'),
          ((0x1200, 0x139F), 'NotoSansEthiopic-Regular.ttf'), ((0x1780, 0x17FF), 'NotoSansKhmer-Regular.ttf'),
          ((0x3000, 0x9FFF), CJK), ((0xAC00, 0xD7AF), CJK)]
def font_for(text, serif=False):
    for ch in text:
        o = ord(ch)
        for (a, b), f in RANGES:
            if a <= o <= b:
                return f if f.startswith('/') else N + f
    return N + ('NotoSerif-Regular.ttf' if serif else 'NotoSans-Regular.ttf')
