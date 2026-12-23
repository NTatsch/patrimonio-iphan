"""
04_scatter_tempo_tramitacao.py
Gera o scatter plot de Volume de Processos x Tempo Médio de Espera (anos) por UF (Base: 1.004 bens).
Regra visual:
- Laranja (#F97316): Gargalos de morosidade (Tempo Médio >= 10,0 anos) -> RO, MT, RR, DF
- Azul (#2563EB): Polos de alto volume (Qtd_Processos >= 50) -> RJ, BA, MG, PE, SC, SP
- Cinza (#64748B): Demais estados (incluindo MS com 9,7 anos)
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from config import carregar_base_classificada, OUTPUT_DIR

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df_class = carregar_base_classificada()

    df_class["Ano_Abertura"] = pd.to_numeric(df_class["Ano de abertura"], errors="coerce")
    df_class["Ano_Tombamento"] = pd.to_numeric(df_class["Ano tombamento (inscrição)"], errors="coerce")
    validos = df_class.dropna(subset=["Ano_Abertura", "Ano_Tombamento"]).copy()
    validos["Tempo_Espera"] = validos["Ano_Tombamento"] - validos["Ano_Abertura"]
    validos = validos[validos["Tempo_Espera"] >= 0]

    media_nacional = validos["Tempo_Espera"].mean()
    stats_uf = validos.groupby("UF")["Tempo_Espera"].agg(Qtd_Processos="count", Media_Anos="mean").reset_index()

    stats_uf["Grupo_Cor"] = stats_uf.apply(
        lambda r: "Laranja" if r["Media_Anos"] >= 10.0 else ("Azul" if r["Qtd_Processos"] >= 50 else "Cinza"),
        axis=1
    )

    sns.set_theme(style="white", context="talk")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"

    fig, ax = plt.subplots(figsize=(11.2, 6.0), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    c_cinza = stats_uf[stats_uf["Grupo_Cor"] == "Cinza"]
    c_laranja = stats_uf[stats_uf["Grupo_Cor"] == "Laranja"]
    c_azul = stats_uf[stats_uf["Grupo_Cor"] == "Azul"]

    ax.scatter(c_cinza["Qtd_Processos"], c_cinza["Media_Anos"], s=85, color="#64748B", alpha=0.85, zorder=2, label="Demais estados (< 50 proc. e < 10 anos)")
    ax.scatter(c_laranja["Qtd_Processos"], c_laranja["Media_Anos"], s=145, color="#F97316", alpha=0.95, zorder=4, label="Gargalos de demora (≥ 10 anos)")
    ax.scatter(c_azul["Qtd_Processos"], c_azul["Media_Anos"], s=145, color="#2563EB", alpha=0.95, zorder=4, label="Polos de alto volume (≥ 50 proc.)")

    ax.axhline(media_nacional, color="#64748B", linestyle="--", linewidth=1.3, zorder=1)
    ax.text(0.88, media_nacional + 0.6, f"Média Nacional: {media_nacional:.1f} anos", ha="left", va="bottom", fontsize=10.5, fontweight="bold", color="#475569")

    offsets = {
        "RO": (8, 0), "MT": (8, 0), "RR": (8, 0), "DF": (8, 0), "MS": (8, 0),
        "AC": (8, 0), "SC": (-8, 6), "PA": (8, 3), "GO": (8, -3), "SP": (8, 3),
        "CE": (8, 2), "PR": (-6, 8), "PB": (8, 0), "PI": (-8, 2), "ES": (-8, -5),
        "AM": (8, 0), "AL": (8, 0), "MA": (8, 0), "RS": (8, 0),
        "AP": (8, 0), "SE": (8, -3), "RN": (8, 0), "PE": (-8, -5),
        "MG": (-8, -4), "BA": (6, -7), "RJ": (8, 2)
    }
    for _, row in stats_uf.iterrows():
        uf = row["UF"]
        dx, dy = offsets.get(uf, (7, 0))
        cor_t = "#EA580C" if row["Grupo_Cor"] == "Laranja" else ("#2563EB" if row["Grupo_Cor"] == "Azul" else "#334155")
        ax.annotate(
            uf, xy=(row["Qtd_Processos"], row["Media_Anos"]),
            xytext=(dx, dy), textcoords="offset points",
            ha="left" if dx >= 0 else "right", va="center",
            fontsize=9.5, fontweight="bold", color=cor_t
        )

    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 20, 50, 100, 250])
    ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
    ax.set_xlim(0.8, 320)
    ax.set_ylim(-2.5, 39)
    sns.despine(top=True, right=True)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="y", linestyle=":", alpha=0.5, color="#CBD5E1")
    ax.tick_params(colors="#475569", labelsize=11)
    ax.set_xlabel("Quantidade de Processos Analisados (escala logarítmica)", fontsize=11.5, color="#334155", labelpad=10)
    ax.set_ylabel("Tempo Médio de Espera (anos)", fontsize=11.5, color="#334155", labelpad=10)
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "04_scatter_tempo_tramitacao.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()
    print(f"Salvo: {out}")

if __name__ == "__main__":
    main()
