# Akademisyen Sınıfı
class Akademisyen:
    def __init__(self, id, ad, unvan, universite, bolum, alanlar):
        self.id = id
        self.ad = ad
        self.unvan = unvan
        self.universite = universite
        self.bolum = bolum
        self.alanlar = set(alanlar)   # alanlar tekrarsız olmalı

    def __repr__(self): # print edildiğinde okunabilir çıktı için
        return f"Akademisyen({self.id}, {self.ad}, {self.universite})"
