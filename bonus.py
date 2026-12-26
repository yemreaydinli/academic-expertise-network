import json
from collections import deque

import networkx as nx
from networkx.algorithms import community

from data_loader import alan_normalle
from gorsellestirme import _nx_graf

# Üst-orta seviye Bilgisayar Mühendisliği alan taksonomisi
UST_HIYERARSI = {
    "artificial intelligence": [
        "machine learning",
        "natural language processing",
        "computer vision",
        "robotics and autonomous systems",
    ],
    "machine learning": [
        "deep learning",
        "reinforcement learning",
        "recommender systems",
    ],
    "computer vision": [
        "image processing",
        "video processing and coding",
    ],
    "data science": [
        "data mining",
        "database systems",
        "information retrieval",
        "big data analytics",
    ],
    "computer networks and security": [
        "cybersecurity",
        "wireless and mobile networks",
        "internet of things",
        "cloud and edge computing",
    ],
    "software and systems": [
        "software engineering",
        "distributed and parallel systems",
        "computer architecture and embedded systems",
    ],
    "theoretical computer science": [
        "algorithms and graph theory",
        "optimization and evolutionary computation",
    ],
    "human-computer interaction": [
        "usability and accessibility",
    ],
}

# OpenAlex alt başlıklarını ilgili orta seviye alana bağlayan anahtar kelime kuralları
ALT_ALAN_KURALLARI = [
    ("deep learning", ("neural network", "deep learning", "convolutional", "transformer", "gan")),
    ("reinforcement learning", ("reinforcement learning", "markov decision", "multi-agent")),
    ("natural language processing", ("natural language", "sentiment", "topic modeling", "text mining", "speech", "translation")),
    ("image processing", ("image processing", "image retrieval", "medical image", "segmentation", "face recognition")),
    ("video processing and coding", ("video coding", "video surveillance", "video quality", "tracking")),
    ("computer vision", ("vision", "3d reconstruction", "object detection", "remote sensing")),
    ("recommender systems", ("recommender", "collaborative filtering")),
    ("machine learning", ("machine learning", "classification", "ensemble", "feature selection", "anomaly detection", "pattern recognition")),
    ("robotics and autonomous systems", ("robot", "autonomous vehicle", "uav", "slam")),
    ("data mining", ("data mining", "association rule", "clustering", "time series")),
    ("database systems", ("database", "sql", "query optimization", "data warehouse")),
    ("information retrieval", ("information retrieval", "web search", "semantic web", "ontology")),
    ("big data analytics", ("big data", "stream processing", "hadoop", "spark")),
    ("cybersecurity", ("security", "cryptography", "intrusion detection", "malware", "privacy", "blockchain", "authentication")),
    ("internet of things", ("internet of things", "iot", "sensor network", "rfid", "smart grid", "smart home")),
    ("cloud and edge computing", ("cloud computing", "fog computing", "edge computing", "virtualization", "microservice")),
    ("wireless and mobile networks", ("5g", "wireless", "vehicular", "routing", "network traffic", "sdn", "optical network")),
    ("software engineering", ("software", "testing", "agile", "code smell", "bug", "requirements engineering")),
    ("distributed and parallel systems", ("distributed", "parallel", "gpu", "high-performance", "scheduling")),
    ("computer architecture and embedded systems", ("fpga", "vlsi", "embedded", "hardware", "microprocessor", "memory")),
    ("algorithms and graph theory", ("graph", "combinatorial", "automata", "complexity", "coding theory")),
    ("optimization and evolutionary computation", ("optimization", "genetic algorithm", "metaheuristic", "swarm", "fuzzy")),
    ("usability and accessibility", ("usability", "user interface", "gaze", "assistive", "virtual reality", "augmented reality", "human-computer")),
]


class AlanHiyerarsisi:
    """Alanlar arası üst-alt (parent-child) ağacını kurar ve hiyerarşik yakınlık hesaplar."""

    def __init__(self, veri_alanlari=()):
        self.altlar = {}
        self.ustler = {}

        for ust, cocuklar in UST_HIYERARSI.items():
            for alt in cocuklar:
                self.bagla(ust, alt)

        for alan in veri_alanlari:
            if alan in self.ustler or alan in self.altlar:
                continue
            for hedef, anahtarlar in ALT_ALAN_KURALLARI:
                if any(k in alan for k in anahtarlar):
                    self.bagla(hedef, alan)
                    break

    def bagla(self, ust, alt):
        ust, alt = alan_normalle(ust), alan_normalle(alt)
        if ust == alt:
            return
        self.altlar.setdefault(ust, set()).add(alt)
        self.ustler.setdefault(alt, set()).add(ust)

    def tum_dugumler(self):
        return set(self.altlar) | set(self.ustler)

    def kokler(self):
        return sorted(d for d in self.altlar if d not in self.ustler)

    def iliskili_alanlar(self, sorgu_alani, maks_adim=3):
        """Sorgu alanına hiyerarşik olarak bağlı alanları yakınlık ağırlığıyla döndürür."""
        sorgu = alan_normalle(sorgu_alani)
        eslesen_kokler = [d for d in self.tum_dugumler() if d == sorgu]
        if not eslesen_kokler:
            eslesen_kokler = [d for d in self.tum_dugumler() if sorgu in d]

        agirliklar = {}
        for baslangic in eslesen_kokler:
            agirliklar[baslangic] = 1.0
            # Alt dallara doğru inerken daha yüksek ağırlık (genel kavram -> alt uzmanlık)
            kuyruk = deque([(baslangic, 0, "alt")])
            while kuyruk:
                mevcut, adim, yon = kuyruk.popleft()
                if adim >= maks_adim:
                    continue
                if yon in ("alt", "her_iki"):
                    for alt in self.altlar.get(mevcut, ()):
                        yeni_agirlik = round(0.8 ** (adim + 1), 3)
                        if yeni_agirlik > agirliklar.get(alt, 0):
                            agirliklar[alt] = yeni_agirlik
                            kuyruk.append((alt, adim + 1, "alt"))
                # Üst dala 1 adım çıkıp kardeş alt alanları daha düşük ağırlıkla dahil et
                if adim == 0:
                    for ust in self.ustler.get(mevcut, ()):
                        if 0.55 > agirliklar.get(ust, 0):
                            agirliklar[ust] = 0.55
                        for kardes in self.altlar.get(ust, ()):
                            if kardes != mevcut and 0.4 > agirliklar.get(kardes, 0):
                                agirliklar[kardes] = 0.4
                                for kardes_alt in self.altlar.get(kardes, ()):
                                    if 0.32 > agirliklar.get(kardes_alt, 0):
                                        agirliklar[kardes_alt] = 0.32
        return agirliklar


# Toplulukları bulur ve üniversite sınırlarını aşıp aşmadığını inceler. [(boyut, üniversite_sayısı, en_sık_alanlar)]
def topluluk_tespiti(sistem, en_fazla=8):
    G = _nx_graf(sistem.sim_graf)
    G.remove_nodes_from(list(nx.isolates(G)))
    if G.number_of_nodes() == 0 or G.number_of_edges() == 0:
        return []
    topluluklar = community.greedy_modularity_communities(G, weight="weight")
    sonuc = []

    for t in sorted(topluluklar, key=len, reverse=True)[:en_fazla]:
        kisiler = [sistem.sozluk[d[1]] for d in t]
        unis = {k.universite for k in kisiler}
        sayac = {}

        for k in kisiler:
            for al in k.alanlar:
                sayac[al] = sayac.get(al, 0) + 1
        top_alan = [a for a, _ in sorted(sayac.items(), key=lambda x: -x[1])[:3]]
        sonuc.append((len(kisiler), len(unis), top_alan))

    return sonuc


def hiyerarsi_ozeti(sistem):
    """Verideki alanların üst-alt ağaç yapısındaki dağılım özeti."""
    h = AlanHiyerarsisi(sistem.alanlar)
    veri_alan_kumesi = set(sistem.alanlar)
    satirlar = []

    for kok in h.kokler():
        iliskili = set(h.iliskili_alanlar(kok).keys()) & veri_alan_kumesi
        kisi_sayisi = sum(1 for a in sistem.akademisyenler if a.alanlar & iliskili)
        orta_dallar = sorted(h.altlar.get(kok, ()))
        satirlar.append((kok, orta_dallar, len(iliskili), kisi_sayisi))

    return satirlar


def hiyerarsik_danisman_oner(sistem, ilgi_alanlari, k=5, uni=None):
    """Alan hiyerarşisini (üst-alt ilişkilerini) kullanarak ağırlıklı danışman önerir."""
    h = AlanHiyerarsisi(sistem.alanlar)
    birlesik_agirlik = {}

    for metin in ilgi_alanlari:
        temiz = alan_normalle(metin)
        if not temiz:
            continue
        # Doğrudan veride geçen alanlar
        for tam in sistem.alan_bul(temiz):
            birlesik_agirlik[tam] = max(birlesik_agirlik.get(tam, 0.0), 1.0)
        # Hiyerarşi üzerinden genişletilen üst/alt alanlar
        for alan, w in h.iliskili_alanlar(temiz).items():
            if alan in sistem.aa_graf.komsu or alan in set(sistem.alanlar):
                birlesik_agirlik[alan] = max(birlesik_agirlik.get(alan, 0.0), w)

    if not birlesik_agirlik:
        return {}, []

    adaylar = []
    for a in sistem.akademisyenler:
        if uni and a.universite != uni:
            continue
        eslesen_alanlar = [al for al in a.alanlar if al in birlesik_agirlik]
        if not eslesen_alanlar:
            continue
        agirlikli_toplam = sum(birlesik_agirlik[al] for al in eslesen_alanlar)
        tam_eslesme = sum(1 for al in eslesen_alanlar if birlesik_agirlik[al] >= 0.99)
        # Normalize edilmiş hiyerarşik uyum skoru
        payda = len(ilgi_alanlari) + 0.25 * max(0, len(a.alanlar) - len(eslesen_alanlar))
        skor = round(agirlikli_toplam / max(1.0, payda), 3)
        adaylar.append((a, skor, tam_eslesme, len(eslesen_alanlar)))

    adaylar.sort(key=lambda x: (x[1], x[2], x[3]), reverse=True)
    return birlesik_agirlik, adaylar[:k]


def etkilesimli_graf_olustur(sistem, graf, dosya="ciktilar/etkilesimli_ag.html",
                             baslik="Akademik Uzmanlık Ağı", maks_dugum=120):
    """Tarayıcıda açılan, yakınlaştırılabilir ve düğümlerine tıklanabilen etkileşimli HTML graf üretir."""
    dereceli = sorted(graf.dugumler(), key=lambda d: graf.derece(d), reverse=True)[:maks_dugum]
    secili = set(dereceli)

    renk_haritasi = {"A": "#3b82f6", "F": "#f59e0b", "U": "#10b981"}
    tur_adi = {"A": "Akademisyen", "F": "Çalışma Alanı", "U": "Üniversite"}

    dugum_listesi = []
    for idx, d in enumerate(dereceli, start=1):
        etiket = sistem.etiket(d)
        derece = graf.derece(d)
        if d[0] == "A":
            ak = sistem.sozluk[d[1]]
            detay = f"{ak.ad} | {ak.universite} | Alanlar: {', '.join(sorted(ak.alanlar)[:5])}"
        else:
            detay = f"{tur_adi.get(d[0], 'Düğüm')}: {etiket} (Bağlantı derecesi: {derece})"

        dugum_listesi.append({
            "id": f"{d[0]}:{d[1]}",
            "label": etiket if len(etiket) <= 28 else etiket[:25] + "...",
            "title": detay,
            "color": renk_haritasi.get(d[0], "#64748b"),
            "value": max(1, derece),
            "group": tur_adi.get(d[0], "Diğer"),
        })

    kenar_listesi = []
    for a, b, w in graf.kenarlar():
        if a in secili and b in secili:
            kenar_listesi.append({
                "from": f"{a[0]}:{a[1]}",
                "to": f"{b[0]}:{b[1]}",
                "value": round(float(w), 3),
                "title": f"Ağırlık: {w:.3f}" if isinstance(w, float) else f"Ağırlık: {w}",
            })

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <title>{baslik} - Etkileşimli Ağ</title>
  <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <style>
    body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; }}
    header {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
              padding: 12px 20px; background: #1e293b; border-bottom: 1px solid #334155; }}
    h1 {{ font-size: 1.05rem; margin: 0; }}
    .controls {{ display: flex; gap: 10px; align-items: center; }}
    input {{ padding: 6px 10px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; }}
    .legend span {{ display: inline-block; margin-left: 10px; font-size: 0.85rem; }}
    .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 4px; }}
    #network {{ width: 100vw; height: calc(100vh - 96px); }}
    #info {{ padding: 8px 20px; font-size: 0.85rem; background: #1e293b; border-top: 1px solid #334155; }}
  </style>
</head>
<body>
  <header>
    <h1>{baslik} ({len(dugum_listesi)} düğüm, {len(kenar_listesi)} kenar)</h1>
    <div class="controls">
      <input id="searchBox" type="text" placeholder="Düğüm ara ve odaklan..." />
      <div class="legend">
        <span><i class="dot" style="background:#3b82f6"></i>Akademisyen</span>
        <span><i class="dot" style="background:#f59e0b"></i>Alan</span>
        <span><i class="dot" style="background:#10b981"></i>Üniversite</span>
      </div>
    </div>
  </header>
  <div id="network"></div>
  <div id="info">Bir düğüme tıklayarak detaylarını görüntüleyebilir, fare tekerleğiyle yakınlaştırabilirsiniz.</div>
  <script>
    const nodesData = {json.dumps(dugum_listesi, ensure_ascii=False)};
    const edgesData = {json.dumps(kenar_listesi, ensure_ascii=False)};
    const nodes = new vis.DataSet(nodesData);
    const edges = new vis.DataSet(edgesData);
    const container = document.getElementById("network");
    const network = new vis.Network(container, {{ nodes, edges }}, {{
      nodes: {{ shape: "dot", scaling: {{ min: 10, max: 34 }}, font: {{ color: "#f1f5f9", size: 12 }} }},
      edges: {{ color: {{ color: "#475569", highlight: "#38bdf8" }}, smooth: {{ type: "continuous" }} }},
      physics: {{ stabilization: {{ iterations: 150 }}, barnesHut: {{ gravitationalConstant: -3500 }} }},
      interaction: {{ hover: true, tooltipDelay: 120 }}
    }});
    network.on("click", (params) => {{
      if (params.nodes.length > 0) {{
        const n = nodes.get(params.nodes[0]);
        document.getElementById("info").textContent = n.title;
      }}
    }});
    document.getElementById("searchBox").addEventListener("input", (e) => {{
      const q = e.target.value.trim().toLowerCase();
      if (!q) return;
      const hit = nodesData.find(n => n.label.toLowerCase().includes(q) || n.title.toLowerCase().includes(q));
      if (hit) {{
        network.selectNodes([hit.id]);
        network.focus(hit.id, {{ scale: 1.25, animation: true }});
        document.getElementById("info").textContent = hit.title;
      }}
    }});
  </script>
</body>
</html>
"""
    with open(dosya, "w", encoding="utf-8") as f:
        f.write(html)
    return dosya
