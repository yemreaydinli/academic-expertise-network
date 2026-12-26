import csv
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from benzerlik import benzerlik_kaba_kuvvet, benzerlik_inverted_index


def _sure(fonk, veri, tekrar):
    en_iyi = None
    sonuc = None

    for _ in range(tekrar):
        t0 = time.perf_counter()
        sonuc = fonk(veri)
        gecen = time.perf_counter() - t0
        en_iyi = gecen if en_iyi is None else min(en_iyi, gecen)

    return en_iyi, sonuc

# Verinin farklı büyüklükteki parçaları üzerinde iki yöntemi ölçer
def olc(akademisyenler, tekrar=3, oranlar=(0.25, 0.5, 0.75, 1.0)):
    satirlar = []

    for oran in oranlar:
        alt = akademisyenler[: max(2, int(len(akademisyenler) * oran))]
        t_kaba, s_kaba = _sure(benzerlik_kaba_kuvvet, alt, tekrar)
        t_idx, s_idx = _sure(benzerlik_inverted_index, alt, tekrar)
        ayni = s_kaba == s_idx          # iki yöntem aynı sonucu vermeli
        n = len(alt)
        satirlar.append({
            "akademisyen_sayisi": n,
            "tum_cift_sayisi": n * (n - 1) // 2,
            "benzer_cift_sayisi": len(s_idx),
            "kaba_kuvvet_sn": round(t_kaba, 5),
            "inverted_index_sn": round(t_idx, 5),
            "hizlanma_kat": round(t_kaba / t_idx, 1) if t_idx else 0,
            "sonuclar_ayni": ayni,
        })
        
    return satirlar


def tablo_yazdir(satirlar):
    print(f"{'N':>6} {'Tüm çift':>10} {'Benzer çift':>12} {'Kaba (sn)':>10} "
          f"{'Index (sn)':>11} {'Kat':>6} {'Aynı?':>6}")
    for s in satirlar:
        print(f"{s['akademisyen_sayisi']:>6} {s['tum_cift_sayisi']:>10} "
              f"{s['benzer_cift_sayisi']:>12} {s['kaba_kuvvet_sn']:>10} "
              f"{s['inverted_index_sn']:>11} {s['hizlanma_kat']:>6} "
              f"{'evet' if s['sonuclar_ayni'] else 'HAYIR':>6}")


def kaydet(satirlar, csv_yol="ciktilar/performans.csv", png_yol="ciktilar/performans.png"):
    with open(csv_yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        w.writerows(satirlar)
    n = [s["akademisyen_sayisi"] for s in satirlar]
    plt.figure(figsize=(6, 4))
    plt.plot(n, [s["kaba_kuvvet_sn"] for s in satirlar], "o-", label="Tüm çiftler (kaba kuvvet)")
    plt.plot(n, [s["inverted_index_sn"] for s in satirlar], "s-", label="Inverted index")
    plt.xlabel("Akademisyen sayısı")
    plt.ylabel("Süre (sn)")
    plt.title("Benzerlik hesabı süre karşılaştırması")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(png_yol, dpi=150)
    plt.close()
    return csv_yol, png_yol
