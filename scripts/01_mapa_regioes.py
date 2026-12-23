"""
01_mapa_regioes.py
Gera o mapa coroplético de bens tombados e classificados por região do Brasil (Base: 1.004 bens).
"""
import os
import json
import geopandas as gpd
from shapely.geometry import shape
import matplotlib.pyplot as plt
import seaborn as sns
from config import carregar_base_classificada, GEOJSON_FILE, OUTPUT_DIR, REGIOES_MAP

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
    gdf_estados["Regiao"] = gdf_estados["UF"].map(REGIOES_MAP)

    contagem_regiao = df_class["Regiao"].value_counts().reset_index()
    contagem_regiao.columns = ["Regiao", "Total_Regiao"]
    gdf_reg = gdf_estados.merge(contagem_regiao, on="Regiao", how="left")
    gdf_regioes = gdf_reg.dissolve(by="Regiao", as_index=False)

    sns.set_theme(style="white", context="talk")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"

    fig, ax = plt.subplots(figsize=(10.5, 8.8), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    cmap = sns.color_palette("YlOrRd", as_cmap=True)

    gdf_reg.plot(
        column="Total_Regiao", cmap=cmap, vmin=25, vmax=480,
        edgecolor="#64748B", linewidth=0.7, legend=True,
        legend_kwds={"label": "Bens Tombados na Região", "orientation": "vertical", "shrink": 0.65, "pad": 0.02},
        ax=ax
    )
    sns.despine(ax=ax, top=True, right=True, left=True, bottom=True)
    cbar_ax = fig.axes[-1]
    sns.despine(ax=cbar_ax, top=True, right=True, left=True, bottom=True)
    gdf_regioes.boundary.plot(ax=ax, edgecolor="#0F172A", linewidth=1.8)

    reg_dict = dict(zip(contagem_regiao["Regiao"], contagem_regiao["Total_Regiao"]))
    posicoes_lbl = {
        "Sudeste": (-44.5, -20.3, f"SUDESTE\n{reg_dict['Sudeste']} ({reg_dict['Sudeste']/N_TOTAL*100:.1f}%)", "white", "#7F1D1D"),
        "Nordeste": (-40.5, -9.5, f"NORDESTE\n{reg_dict['Nordeste']} ({reg_dict['Nordeste']/N_TOTAL*100:.1f}%)", "white", "#991B1B"),
        "Sul": (-51.8, -27.2, f"SUL\n{reg_dict['Sul']} ({reg_dict['Sul']/N_TOTAL*100:.1f}%)", "#0F172A", "white"),
        "Centro-Oeste": (-53.5, -15.5, f"CENTRO-OESTE\n{reg_dict['Centro-Oeste']} ({reg_dict['Centro-Oeste']/N_TOTAL*100:.1f}%)", "#0F172A", "white"),
        "Norte": (-60.5, -4.5, f"NORTE\n{reg_dict['Norte']} ({reg_dict['Norte']/N_TOTAL*100:.1f}%)", "#0F172A", "white"),
    }
    for reg, (lon, lat, texto, fg, bg) in posicoes_lbl.items():
        destaque = reg in ["Sudeste", "Nordeste"]
        ax.text(
            lon, lat, texto, ha="center", va="center",
            fontsize=11 if destaque else 10, fontweight="bold", color=fg,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=bg, edgecolor="#7F1D1D" if destaque else "#CBD5E1", linewidth=1.4 if destaque else 1.0, alpha=0.92),
            zorder=5
        )
    ax.set_axis_off()
    plt.subplots_adjust(left=0.02, right=0.88, top=0.96, bottom=0.04)
    out = os.path.join(OUTPUT_DIR, "01_mapa_regioes.png")
    plt.savefig(out, dpi=300, facecolor="white", edgecolor="none")
    plt.close()
    print(f"Salvo: {out}")

if __name__ == "__main__":
    main()
