# düğümlerin türlerini ayırt etmek için yardımcı fonksiyonlar
def A(i):
    return ("A", i)


def F(alan):
    return ("F", alan)


def U(uni):
    return ("U", uni)


class Graf:
    def __init__(self, ad=""):
        self.ad = ad
        self.komsu = {}          # düğüm -> {komşu: ağırlık}

    def dugum_ekle(self, d):
        if d not in self.komsu:
            self.komsu[d] = {}

    def kenar_ekle(self, a, b, agirlik=1):
        if a == b:
            return
        
        self.dugum_ekle(a)
        self.dugum_ekle(b)
        self.komsu[a][b] = agirlik # iki düğüm de birbirinin komşusu olur
        self.komsu[b][a] = agirlik

    # Kenar ağırlığını miktar kadar artırır (yoksa oluşturur)
    def kenar_artir(self, a, b, miktar=1):
        self.kenar_ekle(a, b, self.agirlik(a, b) + miktar)

    def agirlik(self, a, b):
        return self.komsu.get(a, {}).get(b, 0)

    def komsular(self, d):
        return self.komsu.get(d, {})

    def derece(self, d):
        return len(self.komsular(d))

    def dugumler(self, tur=None):
        return [d for d in self.komsu if tur is None or d[0] == tur]

    # Her kenarı bir kez (a, b, ağırlık) olarak verir
    def kenarlar(self):
        for a, komsular in self.komsu.items():
            for b, w in komsular.items():
                if a < b:
                    yield a, b, w

    def dugum_sayisi(self):
        return len(self.komsu)

    def kenar_sayisi(self):
        return sum(len(k) for k in self.komsu.values()) // 2
