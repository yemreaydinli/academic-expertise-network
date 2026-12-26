import csv
import glob
import json
import os
import sys

# Ana proje dizinindeki data_loader modülünü içeri aktarabilmek için
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data_loader import _satir_isle, tr_kucuk


def main():
    birlesik, hatali = {}, 0

    # data klasöründeki tüm ham_*.json dosyalarını sırayla okuyoruz
    for dosya in sorted(glob.glob("data/ham_*.json")):
        with open(dosya, encoding="utf-8") as f:
            for no, satir in enumerate(json.load(f), 1):
                kayit, hata = _satir_isle(satir, no)

                if hata:
                    hatali += 1
                    continue

                kayit["kaynak"] = satir.get("kaynak", "")

                # Aynı kişiyi farklı dosyalardan yakalamak için (ad, üniversite) ikilisini anahtar yapıyoruz
                anahtar = (tr_kucuk(kayit["ad"]), tr_kucuk(kayit["universite"]))
                
                if anahtar in birlesik:
                    # Kişi zaten varsa yeni çalışma alanlarını ve varsa unvanını mevcut kayda ekle
                    mevcut = birlesik[anahtar]
                    mevcut["alanlar"] += [a for a in kayit["alanlar"] if a not in mevcut["alanlar"]]
                    mevcut["unvan"] = mevcut["unvan"] or kayit["unvan"]
                else:
                    birlesik[anahtar] = kayit

    liste = list(birlesik.values())

    with open("data/akademisyenler.json", "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)

    with open("data/akademisyenler.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ad", "unvan", "universite", "bolum", "alanlar", "kaynak"])
        
        for k in liste:
            w.writerow([k["ad"], k["unvan"], k["universite"], k["bolum"], "; ".join(k["alanlar"]), k["kaynak"]])

    print(f"{len(liste)} kayıt yazıldı ({hatali} hatalı kayıt atlandı).")
    print("Üniversite sayısı:", len({k['universite'] for k in liste}))


if __name__ == "__main__":
    main()
