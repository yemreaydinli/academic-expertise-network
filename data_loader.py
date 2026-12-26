import csv
import json
import os
import re

from models import Akademisyen

# Aynı alanın farklı yazılışlarını tek biçime indirmek için
ALAN_ESLEME = {
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "cv": "computer vision",
    "iot": "internet of things",
    "hci": "human-computer interaction",
    "yapay zeka": "artificial intelligence",
    "makine öğrenmesi": "machine learning",
    "derin öğrenme": "deep learning",
    "siber güvenlik": "cybersecurity",
    "veri madenciliği": "data mining",
    "görüntü işleme": "image processing",
}


def bosluk_temizle(s):
    s = str(s).replace("\u0307", "")
    return re.sub(r"\s+", " ", s).strip()

# Küçük harfe çevirme
def tr_kucuk(s):
    return bosluk_temizle(s).replace("İ", "i").replace("I", "ı").lower()

# normalizasyon
def alan_normalle(alan):
    a = bosluk_temizle(alan).replace("İ", "i").lower()
    return ALAN_ESLEME.get(a, a)


def _alanlari_ayir(ham):
    # veri JSON dan geliyorsa
    if isinstance(ham, list):
        parcalar = ham
    else:
        parcalar = re.split(r"[;|]", str(ham or "")) # veri CSV den geliyorsa
    sonuc = []
    for p in parcalar:
        p = alan_normalle(p)
        if p and p not in sonuc:
            sonuc.append(p)
    return sonuc


def _satir_isle(satir, no):
    # JSON daki öğe sözlük değilse
    if not isinstance(satir, dict):
        return None, f"Kayıt {no}: sözlük biçiminde değil"
    
    ad = bosluk_temizle(satir.get("ad", ""))
    uni = bosluk_temizle(satir.get("universite", ""))
    alanlar = _alanlari_ayir(satir.get("alanlar", ""))

    if not ad:
        return None, f"Kayıt {no}: ad boş"
    if not uni:
        return None, f"Kayıt {no} ({ad}): üniversite boş"
    if not alanlar:
        return None, f"Kayıt {no} ({ad}): çalışma alanı yok"
    return {
        "ad": ad,
        "unvan": bosluk_temizle(satir.get("unvan", "")),
        "universite": uni,
        "bolum": bosluk_temizle(satir.get("bolum", "")),
        "alanlar": alanlar,
    }, None  # hata yoksa yanında None döndür


def _dosyayi_oku(yol):
    uzanti = os.path.splitext(yol)[1].lower()

    if uzanti == ".json":
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
        
    if uzanti == ".csv":
        with open(yol, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
        
    raise ValueError("Yalnızca .json veya .csv dosyası desteklenir.")

# Dosyayı okur. (akademisyen_listesi, hata_listesi) döndürür
def yukle(yol):
    hatalar = []

    try:
        ham = _dosyayi_oku(yol) # ham veri
    except FileNotFoundError:
        return [], [f"Dosya bulunamadı: {yol}"]
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError) as e:
        return [], [f"Dosya okunamadı: {e}"]

    birlesik = {}    # (ad, üniversite) -> kayıt  (tekrarları birleştirir)

    for no, satir in enumerate(ham, start=1):
        kayit, hata = _satir_isle(satir, no)
        if hata:
            hatalar.append(hata)
            continue

        anahtar = (tr_kucuk(kayit["ad"]), tr_kucuk(kayit["universite"]))
        
        if anahtar in birlesik:       # aynı kişi tekrar geldiyse alanları birleştir
            for alan in kayit["alanlar"]:
                if alan not in birlesik[anahtar]["alanlar"]:
                    birlesik[anahtar]["alanlar"].append(alan)
            hatalar.append(f"Kayıt {no} ({kayit['ad']}): tekrar eden kayıt birleştirildi")
        else:
            birlesik[anahtar] = kayit

    akademisyenler = [
        Akademisyen(i, k["ad"], k["unvan"], k["universite"], k["bolum"], k["alanlar"])
        for i, k in enumerate(birlesik.values(), start=1)
    ]

    return akademisyenler, hatalar


def hata_raporu_yazdir(hatalar, en_fazla=10):
    if not hatalar:
        print("Veri kontrolü: hatalı kayıt yok.")
        return
    print(f"Veri kontrolü: {len(hatalar)} sorunlu kayıt bulundu:")
    for h in hatalar[:en_fazla]:
        print("  !", h)
    if len(hatalar) > en_fazla:
        print(f"  ... ve {len(hatalar) - en_fazla} tane daha (menü 16)")
