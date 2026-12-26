import matplotlib
matplotlib.use("Agg") # pencere açmadan dosyaya kaydet
import matplotlib.pyplot as plt
import networkx as nx

RENKLER = {"A": "#7fb3e6", "F": "#f4a261", "U": "#7bc47f"}


def _nx_graf(graf, dugumler=None):
    G = nx.Graph()
    secili = set(dugumler) if dugumler is not None else None

    for d in graf.dugumler():
        if secili is None or d in secili:
            G.add_node(d)
    for a, b, w in graf.kenarlar():
        if secili is None or (a in secili and b in secili):
            G.add_edge(a, b, weight=w)

    return G


def _kenar_kalinliklari(G, en_ince=0.3, en_kalin=3.0):
    agirliklar = [G[a][b]["weight"] for a, b in G.edges()]

    if not agirliklar:
        return []
    mx, mn = max(agirliklar), min(agirliklar)

    if mx == mn:
        return [1.0] * len(agirliklar)
    
    return [en_ince + (w - mn) / (mx - mn) * (en_kalin - en_ince) for w in agirliklar]


def genel_gorunum(sistem, graf, dosya, baslik, etiket_sayisi=25):
    G = _nx_graf(graf)

    if G.number_of_nodes() == 0:
        return None
    
    konum = nx.spring_layout(G, seed=42, k=0.6 / max(1, G.number_of_nodes()) ** 0.5)
    boyutlar = [20 + 12 * G.degree(d) for d in G.nodes()]
    renkler = [RENKLER[d[0]] for d in G.nodes()]
    en_buyukler = sorted(G.nodes(), key=lambda d: G.degree(d), reverse=True)[:etiket_sayisi]
    etiketler = {d: sistem.etiket(d) for d in en_buyukler}

    plt.figure(figsize=(12, 9))
    nx.draw_networkx_edges(G, konum, alpha=0.15, width=0.4)
    nx.draw_networkx_nodes(G, konum, node_size=boyutlar, node_color=renkler, linewidths=0)
    nx.draw_networkx_labels(G, konum, labels=etiketler, font_size=7)
    plt.title(f"{baslik}  ({G.number_of_nodes()} düğüm, {G.number_of_edges()} kenar)")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(dosya, dpi=150)
    plt.close()
    
    return dosya

# Merkez düğüm ve ona en güçlü bağlı komşuları (yakın çevre)
def alt_graf_ciz(sistem, graf, merkez, dosya, baslik, max_komsu=15):
    if merkez not in graf.komsu:
        return None
    
    komsular = sorted(graf.komsular(merkez).items(), key=lambda x: x[1], reverse=True)
    secilen = [merkez] + [d for d, _ in komsular[:max_komsu]]
    G = _nx_graf(graf, secilen)
    konum = nx.spring_layout(G, seed=7, k=1.2)
    boyutlar = [1400 if d == merkez else 500 for d in G.nodes()]
    renkler = [RENKLER[d[0]] for d in G.nodes()]

    plt.figure(figsize=(10, 8))
    nx.draw_networkx_edges(G, konum, width=_kenar_kalinliklari(G), alpha=0.5)
    nx.draw_networkx_nodes(G, konum, node_size=boyutlar, node_color=renkler,
                           edgecolors="black", linewidths=0.5)
    nx.draw_networkx_labels(G, konum, labels={d: sistem.etiket(d) for d in G.nodes()},
                            font_size=8)
    # Kenar ağırlıklarını yalnızca merkezden çıkan kenarlara yaz
    etiket_kenar = {}
    for d, w in komsular[:max_komsu]:
        etiket_kenar[(merkez, d)] = f"{w:.2f}" if isinstance(w, float) else str(w)
    nx.draw_networkx_edge_labels(G, konum, edge_labels=etiket_kenar, font_size=7)
    plt.title(baslik)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(dosya, dpi=150)
    plt.close()

    return dosya
