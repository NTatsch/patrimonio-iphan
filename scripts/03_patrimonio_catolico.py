"""
03_patrimonio_catolico.py
Analisa a participação de bens católicos e sua composição tipológica (Base: 1.004 bens).
"""
import os
import re
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from config import carregar_base_classificada, OUTPUT_DIR

def classificar_tipo(nome):
    nl = str(nome).lower()
    if any(k in nl for k in ["convento", "mosteiro", "abadia", "carmelo", "recolhimento"]):
        return "Conventos e Mosteiros"
    elif any(k in nl for k in ["igreja", "matriz"]):
        return "Igrejas e Matrizes"
    elif any(k in nl for k in ["capela", "ermida"]):
        return "Capelas e Ermidas"
    return "Outros espaços católicos"

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df_class = carregar_base_classificada()
    N_TOTAL = len(df_class)
    col_nome = "Nome atribuído"

    palavras_chave = [
        "igreja", "catedral", "capela", "convento", "mosteiro", "basilica", "basílica",
        "ermida", "santuario", "santuário", "seminario", "seminário", "matriz",
        "passo", "episcopal", "paroquial", "franciscano", "carmelo", "abadia",
        "oratorio", "oratório", "jesuita", "jesuíta", "beneditin", "recolhimento",
        "arcebispal", "clérigos", "clerigos"
    ]
    padrao = "|".join([r"\b" + re.escape(p) for p in palavras_chave])
    filtro = df_class[col_nome].astype(str).str.contains(padrao, case=False, regex=True)
    outras = df_class[col_nome].astype(str).str.contains("luterana|anglicana", case=False, regex=True)
    catolicos = df_class[filtro & (~outras)].copy()

    total_cat = len(catolicos)
    demais_bens = N_TOTAL - total_cat
    catolicos["Tipo"] = catolicos[col_nome].apply(classificar_tipo)
    ordem = ["Igrejas e Matrizes", "Capelas e Ermidas", "Conventos e Mosteiros", "Outros espaços católicos"]
    cnt = catolicos["Tipo"].value_counts().reindex(ordem)

    sns.set_theme(style="white", context="talk")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(11.2, 6.2), dpi=300, gridspec_kw={"height_ratios": [1, 2.3]})
    fig.patch.set_facecolor("white")

    ax_top.barh([0], [total_cat], color="#EA580C", height=0.55)
    ax_top.barh([0], [demais_bens], left=[total_cat], color="#E2E8F0", height=0.55)
    ax_top.text(total_cat / 2, 0, f"Católicos: {total_cat} ({total_cat/N_TOTAL*100:.1f}%)", ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    ax_top.text(total_cat + demais_bens / 2, 0, f"Demais bens (civis, militares, outros): {demais_bens} ({demais_bens/N_TOTAL*100:.1f}%)", ha="center", va="center", color="#1E293B", fontsize=11.5, fontweight="bold")
    ax_top.set_title(f"Participação no Acervo Nacional Total ({N_TOTAL:,} bens)".replace(",", "."), loc="left", fontsize=13.5, fontweight="bold", color="#0F172A", pad=8)
    ax_top.set_xlim(0, N_TOTAL)
    ax_top.axis("off")

    y_pos = np.arange(len(ordem))
    cores = ["#D97706", "#E5984B", "#CBD5E1", "#CBD5E1"]
    ax_bot.barh(y_pos, cnt.values, color=cores, height=0.58)
    ax_bot.invert_yaxis()
    ax_bot.set_yticks(y_pos)
    ax_bot.set_yticklabels(ordem, fontsize=12.5, color="#1E293B")
    ax_bot.xaxis.set_visible(False)
    sns.despine(ax=ax_bot, top=True, right=True, bottom=True, left=False)
    ax_bot.spines["left"].set_color("#CBD5E1")
    ax_bot.tick_params(axis="y", length=0, pad=10)
    for idx, val in enumerate(cnt.values):
        ax_bot.text(val + 4, idx, f"{val} ({val/total_cat*100:.1f}%)", va="center", ha="left", fontsize=12, fontweight="bold", color="#D97706" if idx == 0 else "#475569")
    ax_bot.set_xlim(0, cnt.max() * 1.28)
    ax_bot.set_title(f"Composição Interna do Patrimônio Católico ({total_cat} bens)", loc="left", fontsize=13.5, fontweight="bold", color="#0F172A", pad=10)

    plt.tight_layout(pad=1.5)
    out = os.path.join(OUTPUT_DIR, "03_patrimonio_catolico.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()
    print(f"Salvo: {out}")

if __name__ == "__main__":
    main()
