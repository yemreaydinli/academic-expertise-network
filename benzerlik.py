"""Akademisyen benzerliği: iki yöntem (kaba kuvvet ve inverted index).
Her ikisi de {(id1, id2): (ortak_sayisi, jaccard)} sözlüğü döndürür (id1 < id2)."""


def jaccard(ortak, n1, n2):
    return ortak / (n1 + n2 - ortak)

# Tüm akademisyen çiftlerini tek tek karşılaştırır
def benzerlik_kaba_kuvvet(akademisyenler):
    skorlar = {}
    n = len(akademisyenler)

    for i in range(n):
        a = akademisyenler[i]
        for j in range(i + 1, n):
            b = akademisyenler[j]
            ortak = len(a.alanlar & b.alanlar)
            if ortak > 0:
                anahtar = (a.id, b.id) if a.id < b.id else (b.id, a.id)
                skorlar[anahtar] = (ortak, jaccard(ortak, len(a.alanlar), len(b.alanlar)))
    
    return skorlar

# alan -> o alanda çalışan akademisyenler sözlüğü kurar ve aynı alanı paylaşan çiftleri sayar
def benzerlik_inverted_index(akademisyenler):
    indeks = {}

    for a in akademisyenler:
        for alan in a.alanlar:
            indeks.setdefault(alan, []).append(a.id)

    ortak_sayac = {}
    for idler in indeks.values():
        for x in range(len(idler)):
            for y in range(x + 1, len(idler)):
                i, j = idler[x], idler[y]
                anahtar = (i, j) if i < j else (j, i)
                ortak_sayac[anahtar] = ortak_sayac.get(anahtar, 0) + 1

    alan_sayisi = {a.id: len(a.alanlar) for a in akademisyenler}
    return {
        (i, j): (ortak, jaccard(ortak, alan_sayisi[i], alan_sayisi[j]))
        for (i, j), ortak in ortak_sayac.items()
    }
