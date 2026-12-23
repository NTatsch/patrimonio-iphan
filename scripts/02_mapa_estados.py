"""
02_mapa_estados.py
Gera o mapa coroplético de bens tombados e classificados por estado (UF) (Base: 1.004 bens).
"""
import os
import json
import geopandas as gpd
from shapely.geometry import shape
import matplotlib.pyplot as plt
import seaborn as sns
from config import carregar_base_classificada, GEOJSON_FILE, OUTPUT_DIR

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df_class = carregar_base_classificada()
    N_TOTAL = len(df_class)

    with open(GEOJSON_FILE, "r", encoding="utf-8") as f:
        gj = json.load(f)
    rows_gj = []
    for feat in gj["features"]:
        props = feat["properties"].copy()
        props["geometry"] = shape(feat["geometry"])
        rows_gj.append(props)
    gdf_estados = gpd.GeoDataFrame(rows_gj, crs="EPSG:4326")
    col_sigla = next(c for c in ["sigla", "UF", "abbrev_state", "id"] if c in gdf_estados.columns)
    gdf_estados["UF"] = gdf_estados[col_sigla].astype(str).str.strip().str.upper()

    contagem_uf = df_class["UF"].value_counts().reset_index()
    contagem_uf.columns = ["UF", "Total_UF"]
    gdf_uf = gdf_estados.merge(contagem_uf, on="UF", how="left")
    gdf_uf["Total_UF"] = gdf_uf["Total_UF"].fillna(0).astype(int)

    sns.set_theme(style="white", context="talk")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    cmap = sns.color_palette("YlOrRd", as_cmap=True)

    fig, ax = plt.subplots(figsize=(10.5, 8.8), dpi=300)
    fig.patch.set_facecolor("white")
    gdf_uf.plot(
        column="Total_UF", cmap=cmap, vmin=0, vmax=190,
        edgecolor="#1E293B", linewidth=1.1, legend=True,
        legend_kwds={"label": "Bens Tombados por Estado", "orientation": "vertical", "shrink": 0.65, "pad": 0.02},
        ax=ax
    )

    top3 = {"MG", "RJ", "BA"}
    deslocar_fora = {
        "DF": (-51.5, -14.8), "SE": (-34.5, -11.2), "AL": (-33.8, -9.8),
        "PE": (-33.5, -8.3), "PB": (-33.5, -7.0), "RN": (-33.8, -5.5),
        "ES": (-37.8, -19.8), "RJ": (-39.5, -23.3),
    }
    for _, row in gdf_uf.iterrows():
        uf = row["UF"]
        qtd = row["Total_UF"]
        pct = (qtd / N_TOTAL) * 100
        centro = row["geometry"].representative_point()
        x, y = centro.x, centro.y
        if uf in top3:
            lbl = f"{uf}\n{qtd} ({pct:.1f}%)"
            cor_txt, peso, tam = "white", "bold", 8.8
        else:
            lbl = f"{uf}\n{qtd}"
            cor_txt = "#0F172A"
            peso = "bold" if qtd >= 40 else "normal"
            tam = 7.6
        if uf in deslocar_fora:
            tx, ty = deslocar_fora[uf]
            ax.annotate(
                lbl.replace("\n", ": "), xy=(x, y), xytext=(tx, ty),
                ha="left" if tx > x else "right", va="center", fontsize=8.2, fontweight="bold",
                color="white" if uf in top3 else "#0F172A",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#7F1D1D" if uf in top3 else "white", edgecolor="#7F1D1D" if uf in top3 else "#94A3B8", alpha=0.95),
                arrowprops=dict(arrowstyle="-", color="#475569", lw=0.9), zorder=6
            )
        else:
            ax.text(x, y, lbl, ha="center", va="center", fontsize=tam, fontweight=peso, color=cor_txt, zorder=5)

    ax.set_xlim(-75.0, -29.5)
    ax.set_ylim(-34.5, 6.0)
    ax.axis("off")
    plt.subplots_adjust(left=0.02, right=0.88, top=0.96, bottom=0.04)
    out = os.path.join(OUTPUT_DIR, "02_mapa_estados.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()
    print(f"Salvo: {out}")

if __name__ == "__main__":
    main()
