import json
import os
import sys
import time

import requests

BASE = "https://api.openalex.org"
API_KEY = os.environ.get("OPENALEX_API_KEY", "")

BILGISAYAR_BILIMI_FIELD_ID = 17      # OpenAlex'te "Computer Science" alanının numarası
YAZAR_BASINA_EN_FAZLA = 300          # her üniversiteden en fazla kaç yazar çekilsin

# 50 üniversite
UNIVERSITELER = [
    "Middle East Technical University", "Bilkent University", "Hacettepe University",
    "Istanbul Technical University", "Bogazici University", "Koc University",
    "Sabanci University", "Ege University", "Dokuz Eylul University", "Gazi University",
    "Yildiz Technical University", "Marmara University", "Bursa Technical University",
    "Bursa Uludag University", "Ataturk University", "Karadeniz Technical University",
    "Selcuk University", "Erciyes University", "Akdeniz University", "Pamukkale University",
    "Gebze Technical University", "Izmir Institute of Technology", "Ankara University",
    "TOBB University of Economics and Technology", "Baskent University", "Cankaya University",
    "Atilim University", "Sakarya University", "Kocaeli University", "Firat University",
    "Inonu University", "Cukurova University", "Trakya University", "Anadolu University",
    "Eskisehir Technical University", "Ozyegin University", "Bahcesehir University",
    "Kadir Has University", "Izmir University of Economics", "Yasar University",
    "Istanbul University", "Mugla Sitki Kocman University", "Suleyman Demirel University",
    "Manisa Celal Bayar University", "Balikesir University", "Kirikkale University",
    "Necmettin Erbakan University", "Duzce University", "Ondokuz Mayis University",
    "Kastamonu University",
]


class ButceBitti(Exception):
    """API günlük kullanım hakkı bitti."""


def get_json(url, params):
    params = dict(params, api_key=API_KEY)

    for deneme in range(3):
        try:
            r = requests.get(url, params=params, timeout=30)

        except requests.RequestException as e:
            print("  bağlantı hatası:", e)
            time.sleep(2)
            continue

        # kalan kullanım hakkı
        kalan = r.headers.get("X-RateLimit-Remaining-USD")

        if r.status_code == 200:
            if kalan is not None:
                get_json.kalan = kalan

            return r.json()
        
        if r.status_code == 429:
            raise ButceBitti()
        
        if r.status_code in (401, 403):
            print("  Yetki hatası: API anahtarını kontrol edin.", r.text[:200])
            raise SystemExit(1)
        
        print("  HTTP", r.status_code, r.text[:200])
        time.sleep(2)

    return None


get_json.kalan = "?"

# Üniversite adını aratıp kurum id ve resmi adını döndürür
def kurum_bul(isim):
    veri = get_json(f"{BASE}/institutions", {"search": isim, "filter": "country_code:TR", "per_page": 1})

    if veri and veri.get("results"):
        k = veri["results"][0]
        return k["id"], k["display_name"]
    
    return None, None

# Kurumdaki, en önemli konuları Computer Science olan yazarları getirir
def yazarlari_cek(kurum_id):
    sonuc, sayfa = [], 1

    filtre = (f"last_known_institutions.id:{kurum_id},"f"topics.field.id:{BILGISAYAR_BILIMI_FIELD_ID},works_count:>10")

    while len(sonuc) < YAZAR_BASINA_EN_FAZLA:
        veri = get_json(f"{BASE}/authors", {"filter": filtre, "per_page": 100, "page": sayfa, "sort": "works_count:desc"})

        if not veri or not veri.get("results"):
            break

        sonuc += veri["results"]
        sayfa += 1
        time.sleep(0.2)

    return sonuc

# ilk 10 konunun en az %60'ı Computer Science mı?
def bilgisayar_bilimi_mi(yazar, esik=0.6):
    konular = (yazar.get("topics") or [])[:10]

    if not konular:
        return False
    
    cs = sum(1 for t in konular if (t.get("field") or {}).get("display_name") == "Computer Science")

    return cs / len(konular) >= esik

# toplanan verileri data klasörü altına JSON olarak kaydeder
def kaydet(kayitlar):
    os.makedirs("data", exist_ok=True)

    with open("data/ham_openalex.json", "w", encoding="utf-8") as f:
        json.dump(kayitlar, f, ensure_ascii=False, indent=2)


def main():
    if not API_KEY:
        print("OPENALEX_API_KEY tanımlı değil.")
        return
    
    kayitlar, eslesmeyen = [], []

    try:
        for isim in UNIVERSITELER:
            kid, ad = kurum_bul(isim)
            if not kid:
                eslesmeyen.append(isim)
                print(f"[YOK] {isim}")
                continue

            yazarlar = yazarlari_cek(kid)
            sayac = 0

            for y in yazarlar:
                if not bilgisayar_bilimi_mi(y):
                    continue

                # Yalnızca bilgisayar bilimi konularını alan olarak tut
                cs_konular = [t["display_name"] for t in (y.get("topics") or []) if (t.get("field") or {}).get("display_name") == "Computer Science"]

                if len(cs_konular) < 2:      # yeterli bilgisayar bilimi bilgisi yoksa atla
                    continue

                alanlar = cs_konular[:8]
                kayitlar.append({"ad": y["display_name"], "unvan": "", "universite": ad,
                                 "bolum": "Computer Science", "alanlar": alanlar,
                                 "kaynak": "openalex"})
                sayac += 1

            print(f"{isim}  ->  {ad}: {len(yazarlar)} yazar, {sayac} kayıt "
                  f"(kalan bütçe: ${get_json.kalan})")
            
            kaydet(kayitlar)

    except ButceBitti:
        print("\nGünlük API hakkı doldu")

    kaydet(kayitlar)
    print(f"\nToplam {len(kayitlar)} kayıt, {len({k['universite'] for k in kayitlar})} üniversite "
          f"-> data/ham_openalex.json")
    
    if eslesmeyen:
        print("Bulunamayanlar:", ", ".join(eslesmeyen))


if __name__ == "__main__":
    main()
