from collections import deque

# İki düğüm arasındaki en kısa yolu BFS ile bulur
def bfs_en_kisa_yol(graf, baslangic, hedef):
    if baslangic not in graf.komsu or hedef not in graf.komsu:
        return None
    
    if baslangic == hedef:
        return [baslangic]
    
    ebeveyn = {baslangic: None}
    kuyruk = deque([baslangic])

    while kuyruk:
        d = kuyruk.popleft()

        for k in graf.komsular(d):
            if k in ebeveyn:
                continue

            ebeveyn[k] = d

            if k == hedef: # yolu geriye doğru kur
                yol = [k]

                while ebeveyn[yol[-1]] is not None:
                    yol.append(ebeveyn[yol[-1]])

                return yol[::-1]
            
            kuyruk.append(k)

    return None

# Bağlantılı bileşenleri büyükten küçüğe döndürür
def bagli_bilesenler(graf):
    ziyaret = set()
    bilesenler = []

    for baslangic in graf.dugumler():
        if baslangic in ziyaret:
            continue

        bilesen = []
        kuyruk = deque([baslangic])
        ziyaret.add(baslangic)

        while kuyruk:
            d = kuyruk.popleft()
            bilesen.append(d)

            for k in graf.komsular(d):
                if k not in ziyaret:
                    ziyaret.add(k)
                    kuyruk.append(k)

        bilesenler.append(bilesen)

    bilesenler.sort(key=len, reverse=True)

    return bilesenler

# Belirtilen türdeki düğümleri dereceye göre sıralar: [(düğüm, derece)]
def en_yuksek_dereceler(graf, tur, n=10):
    liste = [(d, graf.derece(d)) for d in graf.dugumler(tur)]
    liste.sort(key=lambda x: x[1], reverse=True)

    return liste[:n]

# İki sözlük-vektör arasındaki kosinüs benzerliği
def kosinus_benzerligi(v1, v2):
    ortak = set(v1) & set(v2)
    pay = sum(v1[k] * v2[k] for k in ortak)
    n1 = sum(x * x for x in v1.values()) ** 0.5
    n2 = sum(x * x for x in v2.values()) ** 0.5
    
    return pay / (n1 * n2) if n1 and n2 else 0.0
