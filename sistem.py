from benzerlik import benzerlik_inverted_index, jaccard
from data_loader import tr_kucuk, alan_normalle
from graf import A, F, U
from graf_algoritmalari import (bfs_en_kisa_yol, bagli_bilesenler, en_yuksek_dereceler, kosinus_benzerligi)
from graf_olustur import (akademisyen_alan_grafi, akademisyen_benzerlik_grafi, alan_grafi, universite_alan_grafi)


class Sistem:
    def __init__(self, akademisyenler):
        self.akademisyenler = akademisyenler
        self.sozluk = {a.id: a for a in akademisyenler}
        self.aa_graf = akademisyen_alan_grafi(akademisyenler)
        self.skorlar = benzerlik_inverted_index(akademisyenler)
        self.sim_graf = akademisyen_benzerlik_grafi(akademisyenler, self.skorlar)
        self.alan_graf = alan_grafi(akademisyenler)
        self.ua_graf = universite_alan_grafi(akademisyenler)
        self.alanlar = sorted({al for a in akademisyenler for al in a.alanlar})
        self.universiteler = sorted({a.universite for a in akademisyenler})

    # --- yardımcılar ---
    def etiket(self, dugum): # Düğümün ekranda görünecek adı
        return self.sozluk[dugum[1]].ad if dugum[0] == "A" else dugum[1]


    def akademisyen_bul(self, metin):
        m = tr_kucuk(metin)

        if not m:
            return []
        
        tam = [a for a in self.akademisyenler if tr_kucuk(a.ad) == m]

        return tam or [a for a in self.akademisyenler if m in tr_kucuk(a.ad)]


    def alan_bul(self, metin):
        m = alan_normalle(metin)

        if not m:
            return []
        
        if m in self.alanlar:
            return [m]
        
        return [a for a in self.alanlar if m in a]


    def universite_bul(self, metin):
        m = tr_kucuk(metin)

        if not m:
            return []
        
        tam = [u for u in self.universiteler if tr_kucuk(u) == m]

        return tam or [u for u in self.universiteler if m in tr_kucuk(u)]


    # --- temel sorgular ---
    def alandaki_akademisyenler(self, alan):
        return sorted((self.sozluk[d[1]] for d in self.aa_graf.komsular(F(alan))), key=lambda a: a.ad)

    def akademisyen_alanlari(self, a):
        return sorted(a.alanlar)

    def universitedeki_akademisyenler(self, uni):
        return sorted((a for a in self.akademisyenler if a.universite == uni), key=lambda a: a.ad)

    # --- algoritmalar ---
    def en_kisa_yol(self, a, b):
        yol = bfs_en_kisa_yol(self.aa_graf, A(a.id), A(b.id))
        return None if yol is None else [self.etiket(d) for d in yol]

    def merkezi_akademisyenler(self, n=10):
        return [(self.sozluk[d[1]], k) for d, k in en_yuksek_dereceler(self.aa_graf, "A", n)]

    def merkezi_alanlar(self, n=10):
        return [(d[1], k) for d, k in en_yuksek_dereceler(self.aa_graf, "F", n)]

    def bilesenler(self):
        return bagli_bilesenler(self.sim_graf)

    def benzer_akademisyenler(self, a, k=5):
        komsular = self.sim_graf.komsular(A(a.id))
        sirali = sorted(komsular.items(), key=lambda x: x[1], reverse=True)[:k]
        return [(self.sozluk[d[1]], w) for d, w in sirali]

    def universite_guclu_alanlar(self, uni, k=5):
        komsular = self.ua_graf.komsular(U(uni))
        sirali = sorted(komsular.items(), key=lambda x: x[1], reverse=True)[:k]
        return [(d[1], w) for d, w in sirali]


    # Üniversitelerin alan profillerini kosinüs benzerliğiyle karşılaştırır
    def benzer_universiteler(self, k=10):
        vek = {u: {f[1]: w for f, w in self.ua_graf.komsular(U(u)).items()}
               for u in self.universiteler}
        sonuc = []
        for i, u1 in enumerate(self.universiteler):
            for u2 in self.universiteler[i + 1:]:
                sonuc.append((kosinus_benzerligi(vek[u1], vek[u2]), u1, u2))
        sonuc.sort(reverse=True)
        return sonuc[:k]


    # Farklı üniversitelerdeki en benzer akademisyen çiftleri
    def isbirligi_onerileri(self, k=10):
        adaylar = []

        for (i, j), (ortak, jac) in self.skorlar.items():
            a, b = self.sozluk[i], self.sozluk[j]

            if a.universite != b.universite:
                adaylar.append((jac, ortak, a, b))

        adaylar.sort(key=lambda x: (x[0], x[1]), reverse=True)

        return adaylar[:k]


    def nadir_alanlar(self, en_fazla_uni=2):
        sonuc = []

        for alan in self.alanlar:
            unis = {self.sozluk[d[1]].universite for d in self.aa_graf.komsular(F(alan))}

            if len(unis) <= en_fazla_uni:
                sonuc.append((alan, sorted(unis)))

        return sonuc


    def danisman_oner(self, ilgi_alanlari, k=5, uni=None):
        ilgi = set()

        for metin in ilgi_alanlari:
            ilgi.update(self.alan_bul(metin))

        if not ilgi:
            return set(), []
        
        sonuc = []

        for a in self.akademisyenler:
            if uni and a.universite != uni:
                continue

            ortak = len(ilgi & a.alanlar)

            if ortak:
                sonuc.append((a, jaccard(ortak, len(ilgi), len(a.alanlar)), ortak))

        sonuc.sort(key=lambda x: (x[1], x[2]), reverse=True)

        return ilgi, sonuc[:k]
