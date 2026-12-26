from itertools import combinations

from graf import Graf, A, F, U

# Akademisyen — çalıştığı alan (ağırlıksız)
def akademisyen_alan_grafi(akademisyenler):
    g = Graf("Akademisyen-Alan")

    for a in akademisyenler:
        g.dugum_ekle(A(a.id))

        for alan in a.alanlar:
            g.kenar_ekle(A(a.id), F(alan))

    return g

# Ortak alanı olan iki akademisyen. ağırlık = Jaccard benzerliği
def akademisyen_benzerlik_grafi(akademisyenler, skorlar):
    g = Graf("Akademisyen-Benzerlik")

    for a in akademisyenler:                 # ortak alanı olmayanlar da düğüm olsun
        g.dugum_ekle(A(a.id))

    for (i, j), (ortak, jac) in skorlar.items():
        g.kenar_ekle(A(i), A(j), jac)

    return g

# Aynı akademisyende birlikte görülen alanlar. ağırlık = birlikte görülme sayısı
def alan_grafi(akademisyenler):
    g = Graf("Alan")

    for a in akademisyenler:
        for alan in a.alanlar:
            g.dugum_ekle(F(alan))

        for x, y in combinations(sorted(a.alanlar), 2):
            g.kenar_artir(F(x), F(y))

    return g

# Üniversite — alan. ağırlık = o alanda çalışan akademisyen sayısı
def universite_alan_grafi(akademisyenler):
    g = Graf("Universite-Alan")

    for a in akademisyenler:
        for alan in a.alanlar:
            g.kenar_artir(U(a.universite), F(alan))
            
    return g
