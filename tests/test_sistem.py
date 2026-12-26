import json
import os
import tempfile
import unittest

import bonus
from benzerlik import benzerlik_inverted_index, benzerlik_kaba_kuvvet
from data_loader import yukle
from models import Akademisyen
from sistem import Sistem


class AkademikUzmanlikAgiTest(unittest.TestCase):
    def setUp(self):
        self.ornek_veri = [
            Akademisyen(1, "Ayşe Yılmaz", "Prof. Dr.", "BTÜ", "CENG",
                        ["machine learning", "deep learning", "computer vision"]),
            Akademisyen(2, "Can Demir", "Doç. Dr.", "ODTÜ", "CENG",
                        ["computer vision", "robotics and autonomous systems"]),
            Akademisyen(3, "Elif Kaya", "Dr. Öğr. Üyesi", "İTÜ", "CENG",
                        ["cybersecurity", "internet of things"]),
            Akademisyen(4, "Mehmet Arslan", "Prof. Dr.", "BTÜ", "CENG",
                        ["advanced neural network applications", "sentiment analysis and opinion mining"]),
        ]
        self.sistem = Sistem(self.ornek_veri)

    def test_benzerlik_yontemleri_ayni_sonucu_verir(self):
        ters_sira = list(reversed(self.ornek_veri))
        kaba = benzerlik_kaba_kuvvet(ters_sira)
        indeks = benzerlik_inverted_index(ters_sira)
        self.assertEqual(kaba, indeks)
        for id1, id2 in indeks:
            self.assertLess(id1, id2)

    def test_bfs_en_kisa_yol_ve_bilesenler(self):
        yol = self.sistem.en_kisa_yol(self.ornek_veri[0], self.ornek_veri[1])
        self.assertEqual(yol, ["Ayşe Yılmaz", "computer vision", "Can Demir"])
        self.assertIsNone(self.sistem.en_kisa_yol(self.ornek_veri[0], self.ornek_veri[2]))
        bilesenler = self.sistem.bilesenler()
        self.assertEqual(len(bilesenler), 3)

    def test_veri_yukleme_ve_hata_raporlama(self):
        ham = [
            {"ad": "Ali Veli", "universite": "BTÜ", "alanlar": ["ML", "AI"]},
            {"ad": "", "universite": "BTÜ", "alanlar": ["ML"]},
            {"ad": "Ali Veli", "universite": "BTÜ", "alanlar": ["DL"]},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as f:
            json.dump(ham, f, ensure_ascii=False)
            gecici_yol = f.name
        try:
            kayitlar, hatalar = yukle(gecici_yol)
            self.assertEqual(len(kayitlar), 1)
            self.assertEqual(len(hatalar), 2)
            self.assertIn("deep learning", kayitlar[0].alanlar)
            self.assertIn("machine learning", kayitlar[0].alanlar)
        finally:
            os.remove(gecici_yol)

    def test_bonus_hiyerarsik_danisman_ve_html(self):
        agirliklar, oneriler = bonus.hiyerarsik_danisman_oner(
            self.sistem, ["artificial intelligence"], k=5
        )
        self.assertIn("deep learning", agirliklar)
        self.assertIn("advanced neural network applications", agirliklar)
        bulunan_isimler = [a.ad for a, _, _, _ in oneriler]
        self.assertIn("Ayşe Yılmaz", bulunan_isimler)
        self.assertIn("Mehmet Arslan", bulunan_isimler)

        with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as f:
            html_yol = f.name
        try:
            bonus.etkilesimli_graf_olustur(self.sistem, self.sistem.aa_graf, html_yol)
            with open(html_yol, encoding="utf-8") as f:
                icerik = f.read()
            self.assertIn("vis.Network", icerik)
            self.assertIn("Ayşe Yılmaz", icerik)
        finally:
            os.remove(html_yol)


if __name__ == "__main__":
    unittest.main()
