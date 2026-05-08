"""
Bitcoin OTC Ağ Analizi - Streamlit Arayüzü
Interaktif sosyal ağ analizi platformu
"""

import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import base64
from pathlib import Path

warnings.filterwarnings("ignore")

# ============================================================================
# SAYFA YAPILANDI
# ============================================================================
st.set_page_config(
    page_title="Bitcoin OTC Ağ Analizi",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern tema CSS
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: #c9d1d9;
    }
    .stSidebar {
        background-color: #161b22;
    }
    h1, h2, h3 {
        color: #79c0ff;
    }
    .metric-card {
        background-color: #161b22;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #79c0ff;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# CACHE'DE VERİ TUTMA
# ============================================================================
@st.cache_resource
def load_graph_data(filepath):
    """CSV dosyasından ağ verisi yükle ve grafiği oluştur"""
    try:
        df = pd.read_csv(filepath, header=None, names=["source", "target", "rating", "time"])
        for col in ["source", "target", "rating", "time"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna(subset=["source", "target", "rating", "time"]).copy()
        df[["source", "target", "rating"]] = df[["source", "target", "rating"]].astype(int)
        
        # Grafı oluştur
        G = nx.DiGraph()
        for row in df.itertuples(index=False):
            G.add_edge(
                int(row.source),
                int(row.target),
                weight=int(row.rating),
                sign=1 if row.rating > 0 else -1,
            )
        
        return df, G
    except Exception as e:
        st.error(f"❌ Veri yükleme hatası: {e}")
        return None, None


def calculate_node_safety_scores(G):
    """Düğümler için güvenli / güvensiz puan dağılımını hesapla."""
    try:
        node_stats = {
            node: {
                "positive_strength": 0.0,
                "negative_strength": 0.0,
                "incident_edges": 0,
            }
            for node in G.nodes()
        }

        for source, target, data in G.edges(data=True):
            weight = float(data.get("weight", 0.0))
            magnitude = abs(weight)

            for node in (source, target):
                if node not in node_stats:
                    continue
                node_stats[node]["incident_edges"] += 1
                if weight > 0:
                    node_stats[node]["positive_strength"] += magnitude
                elif weight < 0:
                    node_stats[node]["negative_strength"] += magnitude

        rows = []
        for node, stats in node_stats.items():
            total_strength = stats["positive_strength"] + stats["negative_strength"]
            safe_score = stats["positive_strength"] / total_strength if total_strength > 0 else 0.0
            risk_score = stats["negative_strength"] / total_strength if total_strength > 0 else 0.0
            rows.append({
                "node": node,
                "safe_score": safe_score,
                "risk_score": risk_score,
                "positive_strength": stats["positive_strength"],
                "negative_strength": stats["negative_strength"],
                "total_strength": total_strength,
                "incident_edges": stats["incident_edges"],
            })

        return pd.DataFrame(rows).sort_values(["risk_score", "incident_edges"], ascending=[False, False])
    except Exception as e:
        st.error(f"❌ Güvenlik puanı hesaplama hatası: {e}")
        return pd.DataFrame(columns=["node", "safe_score", "risk_score", "positive_strength", "negative_strength", "total_strength", "incident_edges"])


def create_safety_distribution_fig(scores_df):
    """Güvenli / güvensiz puan dağılımı grafiği oluştur."""
    try:
        if scores_df is None or scores_df.empty:
            return None

        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=scores_df["safe_score"],
            nbinsx=24,
            name="Güvenli Puan",
            marker_color="#2ecc71",
            opacity=0.68,
        ))
        fig.add_trace(go.Histogram(
            x=scores_df["risk_score"],
            nbinsx=24,
            name="Güvensiz Puan",
            marker_color="#ff4d4d",
            opacity=0.68,
        ))

        fig.update_layout(
            title="<b>Düğüm Güvenli / Güvensiz Puan Dağılımı</b>",
            xaxis_title="Puan (0 = güvenli, 1 = güvensiz)",
            yaxis_title="Düğüm Sayısı",
            barmode="overlay",
            template="plotly_dark",
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        fig.update_xaxes(range=[0, 1])
        return fig
    except Exception as e:
        st.error(f"❌ Güvenlik dağılım grafiği hatası: {e}")
        return None


def calculate_centrality_metrics(G):
    """Merkezilik ölçütlerini hesapla - tüm düğümler için"""
    try:
        G_und = G.to_undirected()
        all_nodes = set(G.nodes())
        
        # 1. Degree centrality
        try:
            degree_centrality = nx.degree_centrality(G)
        except:
            degree_centrality = {n: 0.0 for n in all_nodes}
        
        # 2. In-degree centrality
        try:
            in_degree_centrality = nx.in_degree_centrality(G)
        except:
            in_degree_centrality = {n: 0.0 for n in all_nodes}
        
        # 3. Out-degree centrality
        try:
            out_degree_centrality = nx.out_degree_centrality(G)
        except:
            out_degree_centrality = {n: 0.0 for n in all_nodes}
        
        # 4. Betweenness (top 500 nodes only for speed)
        try:
            total_deg = dict(G.degree())
            top_nodes = [n for n, _ in sorted(total_deg.items(), key=lambda x: x[1], reverse=True)[:500]]
            G_lcc_und = G_und.subgraph(top_nodes)
            betweenness_partial = nx.betweenness_centrality(G_lcc_und, normalized=True, seed=42)
            # Fill missing nodes with 0
            betweenness = {n: betweenness_partial.get(n, 0.0) for n in all_nodes}
        except:
            betweenness = {n: 0.0 for n in all_nodes}
        
        # 5. Closeness (simple approximation)
        try:
            nodes = list(G_und.nodes())
            pivot_nodes = nodes[::max(1, len(nodes) // 150)][:150]
            distance_sum = {node: 0.0 for node in nodes}
            reach_count = {node: 0 for node in nodes}
            
            for pivot in pivot_nodes:
                try:
                    lengths = nx.single_source_shortest_path_length(G_und, pivot)
                    for node, dist in lengths.items():
                        if node != pivot:
                            distance_sum[node] += dist
                            reach_count[node] += 1
                except:
                    pass
            
            closeness = {}
            for node in nodes:
                if reach_count[node] > 0 and distance_sum[node] > 0:
                    closeness[node] = reach_count[node] / distance_sum[node]
                else:
                    closeness[node] = 0.0
        except:
            closeness = {n: 0.0 for n in all_nodes}
        
        # 6. Eigenvector (simple graph-based, no scipy/numpy arrays)
        try:
            eigenvector = {n: float(G_und.degree(n)) for n in G_und.nodes()}
            max_val = max(eigenvector.values()) if eigenvector else 1.0
            if max_val > 0:
                eigenvector = {n: v / max_val for n, v in eigenvector.items()}
            
            for _ in range(3):
                new_eig = {}
                for node in G_und.nodes():
                    neighbors = list(G_und.neighbors(node))
                    if neighbors:
                        neighbor_sum = sum(eigenvector.get(nbr, 0) for nbr in neighbors)
                        new_eig[node] = neighbor_sum / len(neighbors)
                    else:
                        new_eig[node] = eigenvector.get(node, 0.0)
                
                max_val = max(new_eig.values()) if new_eig else 1.0
                if max_val > 0:
                    eigenvector = {n: v / max_val for n, v in new_eig.items()}
                else:
                    break
        except:
            eigenvector = {n: 0.0 for n in all_nodes}
        
        # 7. PageRank (positive edges only)
        try:
            G_pos = nx.DiGraph(((u, v, d) for u, v, d in G.edges(data=True) if d["weight"] > 0))
            G_pos.add_nodes_from(G.nodes())
            pagerank = nx.pagerank(G_pos, alpha=0.85, max_iter=300, tol=1e-8)
        except:
            pagerank = {n: 0.0 for n in all_nodes}
        
        return {
            "degree": degree_centrality,
            "in_degree": in_degree_centrality,
            "out_degree": out_degree_centrality,
            "betweenness": betweenness,
            "closeness": closeness,
            "eigenvector": eigenvector,
            "pagerank": pagerank,
        }
    except Exception as e:
        st.error(f"❌ Merkezilik hesaplama hatası: {e}")
        return None


# ============================================================================
# VİZUALİZASYON FONKSİYONLARI
# ============================================================================
def create_general_network_viz(G, top_n=300, height=750, width=1000):
    """Genel ağ görselleştirmesi oluştur ve riskli düğümleri vurgula."""
    try:
        total_deg = dict(G.degree())
        top_nodes = [n for n, _ in sorted(total_deg.items(), key=lambda x: x[1], reverse=True)[:top_n]]
        
        G_vis = G.subgraph(top_nodes).copy()
        G_vis_und = G_vis.to_undirected()
        safety_scores = calculate_node_safety_scores(G_vis)
        safety_map = safety_scores.set_index("node").to_dict("index") if not safety_scores.empty else {}
        
        # Layout
        pos = nx.spring_layout(G_vis_und, seed=42, k=0.25, iterations=70)
        
        # Kenarlar
        edge_x, edge_y = [], []
        for u, v in G_vis_und.edges():
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y, mode="lines",
            line=dict(width=0.45, color="rgba(120,120,120,0.30)"),
            hoverinfo="none", showlegend=False
        )
        
        # Düğümler
        node_x, node_y, node_size, node_text = [], [], [], []
        max_deg = max(total_deg.values()) if total_deg else 1
        
        for node in G_vis_und.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            deg = total_deg.get(node, 0)
            node_size.append(6 + deg / max_deg * 35)
            node_text.append(
                f"<b>Düğüm: {node}</b><br>"
                f"Toplam degree: {total_deg.get(node, 0)}<br>"
                f"In-degree: {dict(G.in_degree()).get(node, 0)}<br>"
                f"Out-degree: {dict(G.out_degree()).get(node, 0)}<br>"
                f"Güvenli puan: {safety_map.get(node, {}).get('safe_score', 0.0):.2%}<br>"
                f"Güvensiz puan: {safety_map.get(node, {}).get('risk_score', 0.0):.2%}"
            )
        
        node_trace = go.Scatter(
            x=node_x, y=node_y, mode="markers",
            marker=dict(
                size=node_size, color=node_size, colorscale="Viridis",
                showscale=True, colorbar=dict(title="Bağlantı Yoğunluğu"),
                line=dict(width=0.7, color="white"), opacity=0.92
            ),
            text=node_text, hoverinfo="text", showlegend=False
        )

        risky_nodes = []
        risky_threshold = 0.60
        if not safety_scores.empty:
            risky_nodes = safety_scores[safety_scores["risk_score"] >= risky_threshold].head(12)["node"].tolist()
            if not risky_nodes:
                risky_nodes = safety_scores.head(10)["node"].tolist()

        risky_x, risky_y, risky_text, risky_sizes = [], [], [], []
        for node in risky_nodes:
            if node in pos:
                risky_x.append(pos[node][0])
                risky_y.append(pos[node][1])
                deg = total_deg.get(node, 0)
                risky_sizes.append(10 + deg / max_deg * 18 if max_deg > 0 else 18)
                risky_text.append(
                    f"<b>Riskli düğüm: {node}</b><br>"
                    f"Güvensiz puan: {safety_map.get(node, {}).get('risk_score', 0.0):.2%}<br>"
                    f"Güvenli puan: {safety_map.get(node, {}).get('safe_score', 0.0):.2%}"
                )

        risk_trace = go.Scatter(
            x=risky_x,
            y=risky_y,
            mode="markers+text",
            marker=dict(
                size=risky_sizes,
                color="#ff3b30",
                symbol="circle",
                line=dict(width=2.2, color="#ffffff"),
                opacity=0.95,
            ),
            text=["🔴"] * len(risky_x),
            textposition="top center",
            textfont=dict(size=16, color="#ff3b30"),
            hoverinfo="text",
            hovertext=risky_text,
            showlegend=False,
        )
        
        fig = go.Figure(data=[edge_trace, node_trace, risk_trace])
        fig.update_layout(
            title=f"<b>Genel Ağ Görselleştirmesi (İlk {top_n} Düğüm, Riskli Düğümler Kırmızı Işıkla)</b>",
            height=height, width=width, template="plotly_dark",
            showlegend=False, hovermode="closest"
        )
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        
        risk_dist_fig = create_safety_distribution_fig(safety_scores)
        return fig, risk_dist_fig, safety_scores
    except Exception as e:
        st.error(f"❌ Genel ağ görselleştirme hatası: {e}")
        return None, None, None


def create_centrality_grid(G, centrality_metrics, top_n=220, height=900, width=1250):
    """Merkezilik ölçütlerini dinamik olarak bir grid'de göster.
    Gösterilecek ölçütler: degree, in_degree, out_degree, betweenness, closeness, eigenvector, pagerank
    """
    try:
        total_deg = dict(G.degree())
        top_nodes = [n for n, _ in sorted(total_deg.items(), key=lambda x: x[1], reverse=True)[:top_n]]

        G_vis = G.subgraph(top_nodes).copy()
        G_vis_und = G_vis.to_undirected()
        pos = nx.spring_layout(G_vis_und, seed=42, k=0.28, iterations=70)

        metrics_map = {
            "Degree": centrality_metrics.get("degree", {}),
            "In-Degree": centrality_metrics.get("in_degree", {}),
            "Out-Degree": centrality_metrics.get("out_degree", {}),
            "Betweenness": centrality_metrics.get("betweenness", {}),
            "Closeness": centrality_metrics.get("closeness", {}),
            "Eigenvector": centrality_metrics.get("eigenvector", {}),
            "PageRank": centrality_metrics.get("pagerank", {}),
        }

        metric_names = [k for k, v in metrics_map.items() if v is not None]
        n_metrics = len(metric_names)
        cols = 3
        rows = (n_metrics + cols - 1) // cols

        fig = make_subplots(rows=rows, cols=cols, subplot_titles=metric_names,
                    horizontal_spacing=0.03, vertical_spacing=0.06)

        # Prepare tables for each metric
        tables = {}

        metric_idx = 0
        for r in range(1, rows + 1):
            for c in range(1, cols + 1):
                if metric_idx >= n_metrics:
                    break
                metric_name = metric_names[metric_idx]
                metric_values = metrics_map[metric_name]

                # Edges
                edge_x, edge_y = [], []
                for u, v in G_vis_und.edges():
                    if u in pos and v in pos:
                        x0, y0 = pos[u]
                        x1, y1 = pos[v]
                        edge_x.extend([x0, x1, None])
                        edge_y.extend([y0, y1, None])

                edge_trace = go.Scatter(
                    x=edge_x, y=edge_y, mode="lines",
                    line=dict(width=0.35, color="rgba(120,120,120,0.28)"),
                    hoverinfo="none", showlegend=False
                )

                # Nodes
                nodes = list(G_vis_und.nodes())
                values = np.array([metric_values.get(node, 0.0) for node in nodes], dtype=float)
                if len(values) > 0 and np.nanmax(values) > np.nanmin(values):
                    sizes = 7 + 34 * (values - np.nanmin(values)) / (np.nanmax(values) - np.nanmin(values))
                else:
                    sizes = np.full(len(values), 10)

                node_x = [pos[node][0] for node in nodes]
                node_y = [pos[node][1] for node in nodes]
                node_text = [
                    f"<b>Düğüm: {node}</b><br>{metric_name}: {metric_values.get(node, 0):.6f}<br>"
                    f"Toplam degree: {total_deg.get(node, 0)}"
                    for node in nodes
                ]

                node_trace = go.Scatter(
                    x=node_x, y=node_y, mode="markers",
                    marker=dict(size=sizes, color=values, colorscale="Viridis",
                                showscale=False, line=dict(width=0.6, color="white"), opacity=0.92),
                    text=node_text, hoverinfo="text", showlegend=False
                )

                # Top 5 labels for this metric
                top_nodes_metric = sorted(nodes, key=lambda n: metric_values.get(n, 0.0), reverse=True)[:5]
                label_x = [pos[node][0] for node in top_nodes_metric]
                label_y = [pos[node][1] for node in top_nodes_metric]
                labels = [str(node) for node in top_nodes_metric]

                label_trace = go.Scatter(
                    x=label_x, y=label_y, mode="text",
                    text=labels, textposition="top center",
                    textfont=dict(size=11, color="white"), hoverinfo="skip", showlegend=False
                )

                fig.add_trace(edge_trace, row=r, col=c)
                fig.add_trace(node_trace, row=r, col=c)
                fig.add_trace(label_trace, row=r, col=c)

                # Build top-k table for this metric
                top_k = 10
                rows_data = []
                for node, score in sorted(metric_values.items(), key=lambda x: x[1], reverse=True)[:top_k]:
                    rows_data.append({
                        "node": node,
                        "value": float(score),
                        "degree": int(total_deg.get(node, 0)),
                        "in_degree": int(dict(G.in_degree()).get(node, 0)),
                        "out_degree": int(dict(G.out_degree()).get(node, 0)),
                    })
                tables[metric_name] = pd.DataFrame(rows_data)

                metric_idx += 1

        fig.update_layout(title="<b>Merkezilik Ölçütleri Karşılaştırması (İlk 5 Düğüm Etiketli)</b>",
                          height=height, width=width, template="plotly_dark", showlegend=False)
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)

        return fig, tables
    except Exception as e:
        st.error(f"❌ Merkezilik grid oluşturma hatası: {e}")
        return None


def create_community_viz(G, top_n=300):
    """Topluluk analizi görselleştirmesi"""
    try:
        st.info("⏳ Topluluk analizi yapılıyor (Greedy Modularity)...")
        
        total_deg = dict(G.degree())
        top_nodes = [n for n, _ in sorted(total_deg.items(), key=lambda x: x[1], reverse=True)[:top_n]]
        
        G_vis = G.subgraph(top_nodes).copy()
        G_und = G_vis.to_undirected()
        
        # Topluluk tespiti
        communities = list(nx.algorithms.community.greedy_modularity_communities(G_und, weight=None))
        partition = {node: cid for cid, com in enumerate(communities) for node in com}
        modularity = nx.algorithms.community.modularity(G_und, communities, weight=None)
        
        pos = nx.spring_layout(G_und, seed=42, k=0.25, iterations=70)
        
        # Kenarlar
        edge_x, edge_y = [], []
        for u, v in G_und.edges():
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y, mode="lines",
            line=dict(width=0.45, color="rgba(120,120,120,0.30)"),
            hoverinfo="none", showlegend=False
        )
        
        # Düğümler
        node_x = [pos[node][0] for node in G_und.nodes()]
        node_y = [pos[node][1] for node in G_und.nodes()]
        node_colors = [partition.get(node, -1) for node in G_und.nodes()]
        node_text = [
            f"<b>Düğüm: {node}</b><br>Topluluk: {partition.get(node, -1)}<br>"
            f"Degree: {total_deg.get(node, 0)}"
            for node in G_und.nodes()
        ]
        
        node_trace = go.Scatter(
            x=node_x, y=node_y, mode="markers",
            marker=dict(
                size=8, color=node_colors, colorscale="Turbo",
                showscale=True, colorbar=dict(title="Topluluk"),
                line=dict(width=0.7, color="white"), opacity=0.92
            ),
            text=node_text, hoverinfo="text", showlegend=False
        )
        
        fig = go.Figure(data=[edge_trace, node_trace])
        fig.update_layout(
            title=f"<b>Topluluk Analizi ({len(communities)} Topluluk, Modularity: {modularity:.4f})</b>",
            height=750, width=1000, template="plotly_dark", showlegend=False
        )
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        
        return fig, len(communities), modularity
    except Exception as e:
        st.error(f"❌ Topluluk analizi hatası: {e}")
        return None, 0, 0.0


def create_resilience_chart(G, sample_size=10):
    """Dayanıklılık analizi"""
    try:
        st.info("⏳ Dayanıklılık analizi yapılıyor...")
        
        all_nodes = list(G.nodes())
        total_deg = dict(G.degree())
        ranked_by_degree = [n for n, _ in sorted(total_deg.items(), key=lambda x: x[1], reverse=True)]
        
        def get_largest_component(graph, removed_nodes):
            H = graph.copy()
            H.remove_nodes_from(removed_nodes)
            if H.number_of_nodes() == 0:
                return 0.0
            wccs = list(nx.weakly_connected_components(H))
            return len(max(wccs, key=len)) / graph.number_of_nodes() if wccs else 0.0
        
        removal_steps = [0, 10, 25, 50, 75, 100]
        results = []
        
        for step in removal_steps:
            if step > len(all_nodes):
                break
            deg_nodes = ranked_by_degree[:step]
            ratio = get_largest_component(G, deg_nodes)
            results.append({"Çıkarılan": step, "En Büyük Bileşen Oranı": ratio})
        
        df_resilience = pd.DataFrame(results)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_resilience["Çıkarılan"],
            y=df_resilience["En Büyük Bileşen Oranı"],
            mode="lines+markers", name="Hedefli Çıkarma",
            line=dict(color="red", width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="<b>Ağ Dayanıklılığı: En Yüksek Degree Düğümlerin Kaldırılması</b>",
            xaxis_title="Kaldırılan Düğüm Sayısı",
            yaxis_title="En Büyük Bileşen Oranı",
            height=500, template="plotly_dark"
        )
        
        return fig, df_resilience
    except Exception as e:
        st.error(f"❌ Dayanıklılık analizi hatası: {e}")
        return None, None


def generate_commentary(centrality_metrics, G, top_k=5):
    """Kısa otomatik yorum üretir: her ölçüt için en iyi `top_k` düğümleri listeler ve kısa notlar ekler."""
    try:
        lines = []
        total_deg = dict(G.degree())
        lines.append("**Otomatik Yorumlama:**")
        lines.append("")
        # For each metric, list top_k nodes
        for m in ["degree", "in_degree", "out_degree", "betweenness", "closeness", "eigenvector", "pagerank"]:
            vals = centrality_metrics.get(m, {})
            if not vals:
                continue
            sorted_nodes = sorted(vals.items(), key=lambda x: x[1], reverse=True)[:top_k]
            node_list = ", ".join([str(n) for n, _ in sorted_nodes])
            display_name = m.replace("_", " ").title()
            lines.append(f"- **{display_name} (Top {top_k})**: {node_list}")

        # Quick observations
        # node with highest degree
        if total_deg:
            top_deg_node = max(total_deg.items(), key=lambda x: x[1])[0]
            lines.append("")
            lines.append(f"**Gözlem:** En yüksek toplam dereceye sahip düğüm `{top_deg_node}`. Bu düğüm ağda merkezî bir rol oynuyor ve genellikle bilgi/etkileşim akışında kritiktir.")

        lines.append("")
        lines.append("**Not:** Bu otomatik özet başlangıç içindir — daha derin yorumlar için belirli topluluklar veya alt ağlar incelenmelidir.")
        return "\n".join(lines)
    except Exception as e:
        return f"Yorum oluşturulamadı: {e}"


# ============================================================================
# EXPORT FONKSİYONLARI
# ============================================================================
def export_figure_html(fig, filename="network_analysis.html"):
    """Plotly figürü HTML olarak indir"""
    html_str = fig.to_html()
    st.download_button(
        label="📥 HTML'yi İndir",
        data=html_str,
        file_name=filename,
        mime="text/html"
    )


def _encode_image_base64(image_path):
    """Yerel görseli base64'e çevirir (HTML içinde göstermek için)."""
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception:
        return None


# ============================================================================
# ANA UYGULAMA
# ============================================================================
def main():
    # Başlık
    logo_path = Path("resim.png")
    if logo_path.exists():
        title_col, text_col = st.columns([1, 14])
        with title_col:
            st.markdown("<div style='margin-top: 18px;'></div>", unsafe_allow_html=True)
            st.image(str(logo_path), width=52)
        with text_col:
            st.markdown("# Bitcoin OTC Sosyal Ağ Analizi")
    else:
        st.markdown("# 🔗 Bitcoin OTC Sosyal Ağ Analizi")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Yapılandırma")
        
        # Dosya yükleme
        uploaded_file = st.file_uploader("📁 CSV Dosyası Yükle", type=["csv"])
        
        if uploaded_file is None:
            st.info("Lütfen CSV dosyası yükleyiniz (soc-sign-bitcoinotc.csv)")
            # Demo modu için önerilen dosya
            default_csv = Path("soc-sign-bitcoinotc.csv")
            if default_csv.exists():
                uploaded_file = default_csv
        
        if uploaded_file is not None:
            # TOP_N slider
            top_n = st.slider(
                "🎯 Görselleştirilecek Düğüm Sayısı (TOP_N)",
                min_value=50, max_value=1000, value=300, step=50
            )
            
            # Analiz seçimi
            st.markdown("### 📊 Analiz Türü Seçin")
            analysis_type = st.radio(
                "",
                [
                    "Genel Ağ Görselleştirmesi",
                    "Merkezilik Ölçütleri",
                    "Topluluk Analizi",
                    "Dayanıklılık Analizi",
                    "Temel İstatistikler"
                ]
            )
            
            # Grafik boyutu
            st.markdown("### 📐 Grafik Boyutu")
            col1, col2 = st.columns(2)
            with col1:
                height = st.slider("Yükseklik", 500, 1200, 750, 50)
            with col2:
                width = st.slider("Genişlik", 800, 1600, 1000, 50)
            
            # Analizi çalıştır butonu
            run_analysis = st.button("▶️ Analizi Çalıştır", use_container_width=True, type="primary")
            
            # Veri yükleme
            df, G = load_graph_data(uploaded_file)
            
            if run_analysis and G is not None:
                st.session_state.analysis_type = analysis_type
                st.session_state.top_n = top_n
                st.session_state.height = height
                st.session_state.width = width
                st.session_state.G = G
                st.session_state.df = df
    
    # Ana içerik
    if "G" in st.session_state:
        G = st.session_state.G
        df = st.session_state.df
        analysis_type = st.session_state.analysis_type
        top_n = st.session_state.top_n
        height = st.session_state.height
        width = st.session_state.width
        
        # Temel istatistikler
        n = G.number_of_nodes()
        m = G.number_of_edges()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🔵 Düğüm Sayısı", f"{n:,}")
        with col2:
            st.metric("🔗 Kenar Sayısı", f"{m:,}")
        with col3:
            st.metric("📊 Yoğunluk", f"{nx.density(G):.6f}")
        with col4:
            st.metric("📈 Ort. Derece", f"{2*m/n:.2f}")
        
        st.markdown("---")
        
        # Analizleri çalıştır
        if analysis_type == "Genel Ağ Görselleştirmesi":
            st.markdown("## 🌐 Genel Ağ Görselleştirmesi")
            fig, risk_fig, safety_scores = create_general_network_viz(G, top_n=top_n, height=height, width=width)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
                export_figure_html(fig, "genel_ag.html")
                
                if risk_fig:
                    st.markdown("### 🟢 Güvenli / 🔴 Güvensiz Puan Dağılımı")
                    st.plotly_chart(risk_fig, use_container_width=True)

                if safety_scores is not None and not safety_scores.empty:
                    st.markdown("### 🔴 En Riskli Düğümler")
                    risky_nodes_df = safety_scores.head(10)[[
                        "node", "risk_score", "safe_score", "positive_strength", "negative_strength", "incident_edges"
                    ]].copy()
                    risky_nodes_df.columns = ["Düğüm", "Güvensiz Puan", "Güvenli Puan", "Pozitif Güç", "Negatif Güç", "Kenar Sayısı"]
                    st.dataframe(risky_nodes_df, use_container_width=True)
                    st.caption("Kırmızı ışıklar, yüksek güvensiz puana sahip düğümleri gösterir.")
        
        elif analysis_type == "Merkezilik Ölçütleri":
            st.markdown("## 📊 Merkezilik Ölçütleri Karşılaştırması")
            centrality_metrics = calculate_centrality_metrics(G)
            if centrality_metrics:
                result = create_centrality_grid(G, centrality_metrics, top_n=top_n, height=height, width=width)
                if result:
                    fig, tables = result
                    st.plotly_chart(fig, use_container_width=True)
                    export_figure_html(fig, "merkezilik_olcutleri.html")
                    # Otomatik yorum
                    commentary = generate_commentary(centrality_metrics, G, top_k=5)
                    st.markdown("---")
                    st.markdown("## 📝 Otomatik Yorum ve Özet")
                    st.markdown(commentary)

                    # Show tables for each metric
                    st.markdown("---")
                    st.markdown("## 📋 Merkezilik Tabloları (Top 10)")
                    for metric_name, df_table in tables.items():
                        with st.expander(f"{metric_name} - Top 10", expanded=False):
                            st.dataframe(df_table, use_container_width=True)
                            csv = df_table.to_csv(index=False)
                            st.download_button(label=f"📥 {metric_name} CSV'yi İndir", data=csv, file_name=f"{metric_name}_top10.csv", mime="text/csv")
        
        elif analysis_type == "Topluluk Analizi":
            st.markdown("## 👥 Topluluk Analizi")
            fig, num_communities, modularity = create_community_viz(G, top_n=top_n)
            if fig:
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("👥 Topluluk Sayısı", num_communities)
                with col2:
                    st.metric("📊 Modularity", f"{modularity:.4f}")
                st.plotly_chart(fig, use_container_width=True)
                export_figure_html(fig, "topluluk_analizi.html")
        
        elif analysis_type == "Dayanıklılık Analizi":
            st.markdown("## 💪 Ağ Dayanıklılığı")
            st.markdown("En yüksek degree düğümleri sırayla kaldırılırsa ağa ne olur?")
            fig, df_resilience = create_resilience_chart(G)
            if fig and df_resilience is not None:
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("### 📈 Detaylı Sonuçlar")
                st.dataframe(df_resilience, use_container_width=True)
                export_figure_html(fig, "dayaniklilik.html")
                
                # CSV export
                csv = df_resilience.to_csv(index=False)
                st.download_button(
                    label="📥 CSV'yi İndir",
                    data=csv,
                    file_name="dayaniklilik_analizi.csv",
                    mime="text/csv"
                )
        
        elif analysis_type == "Temel İstatistikler":
            st.markdown("## 📊 Temel Ağ Ölçütleri")
            
            G_und = G.to_undirected()
            wccs = list(nx.weakly_connected_components(G))
            
            metrics_data = {
                "Ölçüt": [
                    "Düğüm Sayısı", "Kenar Sayısı", "Yoğunluk",
                    "Ort. In-Degree", "Ort. Out-Degree",
                    "Zayıf Bileşen Sayısı", "Kümeleme Katsayısı"
                ],
                "Değer": [
                    n, m,
                    f"{nx.density(G):.6f}",
                    f"{sum(dict(G.in_degree()).values())/n:.2f}",
                    f"{sum(dict(G.out_degree()).values())/n:.2f}",
                    len(wccs),
                    f"{nx.average_clustering(G_und):.6f}"
                ]
            }
            
            df_metrics = pd.DataFrame(metrics_data)
            st.dataframe(df_metrics, use_container_width=True)
            
            # CSV export
            csv = df_metrics.to_csv(index=False)
            st.download_button(
                label="📥 İstatistikleri İndir",
                data=csv,
                file_name="temel_istatistikler.csv",
                mime="text/csv"
            )
    else:
        st.markdown("## 👥 Proje Ekibi")
        st.caption("Analiz başlatılmadan önce ekip bilgileri gösterilir.")

        team_members = [
            {"name": "Arlinda Uruçi", "image": Path("arlinda.jpeg")},
            {"name": "Ilayda Uygun", "image": Path("ila.jpeg")},
            {"name": "Şükran Güneş", "image": Path("sukran.jpeg")},
        ]

        cols = st.columns(3)
        for col, member in zip(cols, team_members):
            with col:
                if member["image"].exists():
                    encoded = _encode_image_base64(member["image"])
                    if encoded:
                        st.markdown(
                            f"""
                            <div style="display:flex; justify-content:center;">
                                <img src="data:image/jpeg;base64,{encoded}"
                                     style="width: 140px; height: 140px; object-fit: cover; border-radius: 0; filter: grayscale(100%); border: none; background: transparent;" />
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    else:
                        st.info("Fotoğraf yüklenemedi")
                else:
                    st.info("Fotoğraf bulunamadı")
                st.markdown(
                    f"<div style='text-align:center; margin-top:8px; font-size:18px;'><strong>{member['name']}</strong></div>",
                    unsafe_allow_html=True,
                )


if __name__ == "__main__":
    main()
