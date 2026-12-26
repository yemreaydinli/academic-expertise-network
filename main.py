import os
import sys

import bonus
import gorsellestirme as gor
import performans
from data_loader import yukle, hata_raporu_yazdir
from graf import A, F, U
from sistem import Sistem

VARSAYILAN_VERI = "data/akademisyenler.json"
CIKTI = "ciktilar"
LISTE_SINIRI = 40


# --- girdi yardımcıları (hatalı girişte program çökmez) ---
def sec_listeden(secenekler, yazdir, baslik="Birden fazla eşleşme var"): # Birden çok eşleşmede kullanıcıya numara seçtirir
    
    if len(secenekler) == 1:
        return secenekler[0]
    
    print(baslik + ":")

    for i, s in enumerate(secenekler[:15], 1):
        print(f"  {i}) {yazdir(s)}")

    if len(secenekler) > 15:
        print(f"  ... {len(secenekler) - 15} eşleşme daha var; daha uzun yazarak daraltın.")
        return None
    
    cevap = input("Numara (boş = vazgeç): ").strip()

    if cevap.isdigit() and 1 <= int(cevap) <= len(secenekler):
        return secenekler[int(cevap) - 1]
    
    print("Geçersiz seçim.")

    return None


def akademisyen_sec(s, mesaj="Akademisyen adı: "):
    eslesen = s.akademisyen_bul(input(mesaj))

    if not eslesen:
        print("Bu isimde bir akademisyen bulunamadı.")
        return None
    
    return sec_listeden(eslesen, lambda a: f"{a.ad} ({a.universite})")


def alan_sec(s, mesaj="Alan adı: "):
    eslesen = s.alan_bul(input(mesaj))

    if not eslesen:
        print("Bu alan bulunamadı. (Örnek alanlar: " + ", ".join(s.alanlar[:5]) + " ...)")
        return None
    
    return sec_listeden(eslesen, str)


def universite_sec(s, mesaj="Üniversite adı: "):
    eslesen = s.universite_bul(input(mesaj))

    if not eslesen:
        print("Bu üniversite bulunamadı.")
        return None
    
    return sec_listeden(eslesen, str)


def sinirli_yazdir(satirlar):
    for satir in satirlar[:LISTE_SINIRI]:
        print("  -", satir)

    if len(satirlar) > LISTE_SINIRI:
        print(f"  ... {len(satirlar) - LISTE_SINIRI} kayıt daha")


# ---menü işlevleri ---
def m_alandakiler(s):
    alan = alan_sec(s)

    if alan:
        liste = s.alandaki_akademisyenler(alan)
        print(f"'{alan}' alanında {len(liste)} akademisyen:")
        sinirli_yazdir([f"{a.ad} ({a.universite})" for a in liste])


def m_alanlari(s):
    a = akademisyen_sec(s)
    if a:
        print(f"{a.ad} ({a.universite}) alanları: " + ", ".join(s.akademisyen_alanlari(a)))


def m_universitedekiler(s):
    u = universite_sec(s)
    if u:
        liste = s.universitedeki_akademisyenler(u)
        print(f"{u}: {len(liste)} akademisyen")
        sinirli_yazdir([f"{a.ad} - {a.unvan}" if a.unvan else a.ad for a in liste])


def m_en_kisa_yol(s):
    a = akademisyen_sec(s, "1. akademisyen: ")
    b = akademisyen_sec(s, "2. akademisyen: ") if a else None
    if not (a and b):
        return
    yol = s.en_kisa_yol(a, b)
    if yol is None:
        print("Bu iki akademisyen arasında bağlantı yolu yok.")
    else:
        print(" → ".join(yol))
        print(f"(yol uzunluğu: {len(yol) - 1} kenar)")


def m_merkezi(s):
    print("En çok alanda çalışan akademisyenler:")
    for a, k in s.merkezi_akademisyenler(10):
        print(f"  - {a.ad} ({a.universite}): {k} alan")
    print("En çok akademisyenin çalıştığı alanlar:")
    for alan, k in s.merkezi_alanlar(10):
        print(f"  - {alan}: {k} akademisyen")


def m_bilesenler(s):
    b = s.bilesenler()
    tek = sum(1 for x in b if len(x) == 1)
    print(f"Bileşen sayısı: {len(b)}")
    print(f"En büyük bileşen: {len(b[0])} akademisyen")
    print(f"Tek başına kalan (hiç bağlantısı olmayan) akademisyen: {tek}")


def m_benzer(s):
    a = akademisyen_sec(s)
    if a:
        sonuc = s.benzer_akademisyenler(a, 5)
        if not sonuc:
            print("Bu akademisyenle ortak alanı olan kimse yok.")
        for x, w in sonuc:
            print(f"  - {x.ad} ({x.universite})  Jaccard={w:.2f}")


def m_guclu_alanlar(s):
    u = universite_sec(s)
    if u:
        for alan, k in s.universite_guclu_alanlar(u, 5):
            print(f"  - {alan}: {k} akademisyen")


def m_benzer_uni(s):
    for c, u1, u2 in s.benzer_universiteler(10):
        print(f"  - {u1} ↔ {u2}  (kosinüs={c:.2f})")


def m_isbirligi(s):
    for jac, ortak, a, b in s.isbirligi_onerileri(10):
        print(f"  - {a.ad} ({a.universite}) ↔ {b.ad} ({b.universite})  "
              f"Jaccard={jac:.2f}, ortak alan={ortak}")


def m_nadir(s):
    liste = s.nadir_alanlar(2)
    print(f"Yalnızca 1-2 üniversitede çalışılan {len(liste)} alan:")
    sinirli_yazdir([f"{alan}  →  {', '.join(u)}" for alan, u in liste])


def m_danisman(s):
    metin = input("İlgi alanlarınız (virgülle ayırın): ")
    ilgi = [x for x in metin.split(",") if x.strip()]

    if not ilgi:
        print("En az bir ilgi alanı girmelisiniz.")
        return
    
    uni = None
    if input("Tek bir üniversiteyle sınırlansın mı? (e/h): ").strip().lower() == "e":
        uni = universite_sec(s)
        if uni is None:
            return
        
    eslesen, sonuc = s.danisman_oner(ilgi, 5, uni)

    if not eslesen:
        print("Girdiğiniz alanlar veride bulunamadı.")
        return
    
    print("Eşleşen alanlar: " + ", ".join(sorted(eslesen)))

    if not sonuc:
        print("Bu alanlarda çalışan akademisyen bulunamadı.")

    for a, skor, ortak in sonuc:
        print(f"  - {a.ad} ({a.universite})  skor={skor:.2f}, ortak alan={ortak}")


def m_performans(s):
    print("Ölçüm yapılıyor...")
    satirlar = performans.olc(s.akademisyenler)
    performans.tablo_yazdir(satirlar)
    csv_yol, png_yol = performans.kaydet(satirlar)
    print(f"Kaydedildi: {csv_yol}, {png_yol}")


def m_gorsel(s):
    print("1) Genel görünüm  2) Akademisyen çevresi  3) Alan çevresi  4) Üniversite çevresi")
    secim = input("Seçim: ").strip()
    if secim == "1":
        graflar = {"1": ("Akademisyen–Alan", s.aa_graf), "2": ("Akademisyen benzerlik", s.sim_graf),
                   "3": ("Alan", s.alan_graf), "4": ("Üniversite–Alan", s.ua_graf)}
        print("Hangi graf? 1) Akademisyen–Alan 2) Benzerlik 3) Alan 4) Üniversite–Alan")
        g = graflar.get(input("Seçim: ").strip())
        if g is None:
            print("Geçersiz seçim.")
            return
        dosya = os.path.join(CIKTI, f"genel_{g[0].replace(' ', '_').replace('–', '-')}.png")
        gor.genel_gorunum(s, g[1], dosya, g[0])
    elif secim == "2":
        a = akademisyen_sec(s)
        if not a:
            return
        dosya = os.path.join(CIKTI, "alt_akademisyen.png")
        gor.alt_graf_ciz(s, s.sim_graf, A(a.id), dosya, f"{a.ad}: en benzer akademisyenler (Jaccard)")
    elif secim == "3":
        alan = alan_sec(s)
        if not alan:
            return
        dosya = os.path.join(CIKTI, "alt_alan.png")
        gor.alt_graf_ciz(s, s.alan_graf, F(alan), dosya, f"'{alan}' ile birlikte görülen alanlar")
    elif secim == "4":
        u = universite_sec(s)
        if not u:
            return
        dosya = os.path.join(CIKTI, "alt_universite.png")
        gor.alt_graf_ciz(s, s.ua_graf, U(u), dosya, f"{u}: en güçlü alanlar")
    else:
        print("Geçersiz seçim.")
        return
    print(f"Görsel kaydedildi: {dosya}")


def m_topluluk(s):
    print("Topluluklar:")
    for boyut, uni_sayisi, alanlar in bonus.topluluk_tespiti(s):
        durum = "üniversite sınırlarını aşıyor" if uni_sayisi > 1 else "tek üniversite"
        print(f"  - {boyut} kişi, {uni_sayisi} üniversite ({durum}); baskın alanlar: {', '.join(alanlar)}")


def m_hiyerarsi(s):
    print("1) Alan hiyerarşisi özeti  2) Hiyerarşik danışman önerisi")
    alt_secim = input("Seçim: ").strip()
    if alt_secim == "1":
        for kok, orta_dallar, alan_sayisi, kisi_sayisi in bonus.hiyerarsi_ozeti(s):
            print(f"  - {kok} ({alan_sayisi} alt alan, {kisi_sayisi} akademisyen)")
            print(f"      Alt dallar: {', '.join(orta_dallar)}")
    elif alt_secim == "2":
        metin = input("İlgi alanlarınız (ör. artificial intelligence, cybersecurity): ")
        ilgi = [x for x in metin.split(",") if x.strip()]
        if not ilgi:
            print("En az bir ilgi alanı girmelisiniz.")
            return
        uni = None
        if input("Tek bir üniversiteyle sınırlansın mı? (e/h): ").strip().lower() == "e":
            uni = universite_sec(s)
            if uni is None:
                return
        agirliklar, sonuc = bonus.hiyerarsik_danisman_oner(s, ilgi, 5, uni)
        if not agirliklar:
            print("Girdiğiniz alanlara karşılık gelen hiyerarşik dal bulunamadı.")
            return
        print(f"Hiyerarşi ile genişletilen ilişkili alan sayısı: {len(agirliklar)}")
        for a, skor, tam, toplam in sonuc:
            print(f"  - {a.ad} ({a.universite})  hiyerarşik skor={skor:.3f}, "
                  f"tam eşleşme={tam}, ilişkili alan={toplam}")
    else:
        print("Geçersiz seçim.")


def m_etkilesimli(s):
    graflar = {
        "1": ("Akademisyen–Alan Ağı", s.aa_graf),
        "2": ("Akademisyen Benzerlik Ağı", s.sim_graf),
        "3": ("Alan İlişki Ağı", s.alan_graf),
        "4": ("Üniversite–Alan Ağı", s.ua_graf),
    }
    print("Hangi graf? 1) Akademisyen–Alan  2) Benzerlik  3) Alan  4) Üniversite–Alan")
    g = graflar.get(input("Seçim: ").strip())
    if g is None:
        print("Geçersiz seçim.")
        return
    dosya = os.path.join(CIKTI, "etkilesimli_ag.html")
    bonus.etkilesimli_graf_olustur(s, g[1], dosya, g[0])
    print(f"Etkileşimli HTML ağ görünümü kaydedildi: {dosya}")


def main():
    yol = sys.argv[1] if len(sys.argv) > 1 else VARSAYILAN_VERI
    akademisyenler, hatalar = yukle(yol)
    print(f"Veri dosyası: {yol}")
    hata_raporu_yazdir(hatalar)

    if not akademisyenler:
        print("Geçerli kayıt yok, program kapatılıyor.")
        return
    
    os.makedirs(CIKTI, exist_ok=True)
    s = Sistem(akademisyenler)
    print(f"{len(akademisyenler)} akademisyen, {len(s.universiteler)} üniversite, "
          f"{len(s.alanlar)} alan yüklendi.\n")

    menu = {
        "1": ("Bir alanda çalışan akademisyenler", m_alandakiler),
        "2": ("Bir akademisyenin alanları", m_alanlari),
        "3": ("Bir üniversitedeki akademisyenler", m_universitedekiler),
        "4": ("İki akademisyen arası en kısa yol (BFS)", m_en_kisa_yol),
        "5": ("Merkezi düğümler (derece)", m_merkezi),
        "6": ("Bağlantılı bileşenler", m_bilesenler),
        "7": ("Bir akademisyene en benzer 5 kişi", m_benzer),
        "8": ("Üniversitenin güçlü olduğu 5 alan", m_guclu_alanlar),
        "9": ("Benzer üniversiteler", m_benzer_uni),
        "10": ("Üniversiteler arası işbirliği önerisi", m_isbirligi),
        "11": ("Nadir alanlar", m_nadir),
        "12": ("Danışman önerisi", m_danisman),
        "13": ("Performans ölçümü (iki yöntem)", m_performans),
        "14": ("Görselleştirme", m_gorsel),
        "15": ("Bonus: topluluk tespiti", m_topluluk),
        "16": ("Bonus: alan hiyerarşisi ve hiyerarşik danışman önerisi", m_hiyerarsi),
        "17": ("Bonus: etkileşimli ağ görünümü (tarayıcı HTML)", m_etkilesimli),
        "18": ("Veri hata raporunun tamamı", lambda _s: [print("  !", h) for h in hatalar] or (not hatalar and print("Hata yok."))),
        "0": ("Çıkış", None),
    }

    while True:
        print("\n--- AKADEMİK UZMANLIK AĞI ---")

        for k, (ad, _) in menu.items():
            print(f"{k:>3}) {ad}")
            
        try:
            secim = input("Seçiminiz: ").strip()

            if secim == "0":
                print("Güle güle!")
                break

            if secim not in menu:
                print("Geçersiz seçim, menüdeki numaralardan birini girin.")
                continue

            menu[secim][1](s)

        except (KeyboardInterrupt, EOFError):
            print("\nÇıkılıyor.")
            break

        except Exception as e:      # beklenmeyen hata programı çökertmesin
            print(f"Beklenmeyen bir hata oluştu: {e}")


if __name__ == "__main__":
    main()
