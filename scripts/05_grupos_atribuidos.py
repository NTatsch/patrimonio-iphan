import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Carregar planilha
nome_arquivo = '2026_05_IPHAN_T (2)_corrigido.xlsx'
caminhos = [
    nome_arquivo,
    os.path.join(os.path.expanduser('~'), 'Downloads', nome_arquivo),
    os.path.join(os.path.expanduser('~'), 'OneDrive', 'Documents', nome_arquivo)
]
caminho = next((p for p in caminhos if os.path.exists(p)), nome_arquivo)
df = pd.read_excel(caminho, header=1)

# 2. Filtrar tombados e limpar coluna de Grupo Atribuído
col_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)][0]
col_grupo = [c for c in df.columns if 'grupo' in str(c).lower() and 'original' not in str(c).lower()][0]

df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()

df_tombados['Grupo'] = df_tombados[col_grupo].astype(str).str.strip()
df_tombados['Grupo'] = df_tombados['Grupo'].replace({
    '\\nelite, afro': 'elite, afro',
    '\nelite, afro': 'elite, afro',
    'indigena, elite': 'elite, indigena',
    'imigrantes, comunidade tradicional': 'imigrante, comunidade tradicional',
    'serm categoria': 'sem categoria'
})

df_validos = df_tombados[df_tombados['Grupo'] != 'nan'].copy()
total_bens = len(df_validos)

# 3. Desdobrar grupos únicos (presença em cada bem)
grupos_alvo = {
    'Elite': 'elite',
    'Afro': 'afro',
    'Imigrante': 'imigrante',
    'Indígena': 'indigena',
    'Comunidade Tradicional': 'comunidade tradicional'
}

dados_plot = []
for nome_exibicao, termo in grupos_alvo.items():
    qtd = df_validos['Grupo'].str.lower().apply(
        lambda x: termo in [g.strip() for g in x.split(',')]
    ).sum()
    pct = (qtd / total_bens) * 100
    dados_plot.append({'Grupo': nome_exibicao, 'Quantidade': qtd, 'Percentual': pct})

df_resumo = pd.DataFrame(dados_plot).sort_values(by='Quantidade', ascending=False).reset_index(drop=True)

# 4. Configurar estética editorial com Seaborn
sns.set_theme(style="white", context="talk")
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'

fig, ax = plt.subplots(figsize=(11.5, 5.8), dpi=300)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# Paleta estratégica: Azul-petróleo profundo para Elite e Ocre/Dourado para grupos minorizados
paleta = ['#1D4E68', '#D4A373', '#D4A373', '#D4A373', '#D4A373']

sns.barplot(
    data=df_resumo,
    x='Quantidade',
    y='Grupo',
    palette=paleta,
    ax=ax,
    width=0.62,
    edgecolor='none'
)

# 5. Limpeza visual (Data-Ink Ratio) e Rótulos Diretos
sns.despine(top=True, right=True, bottom=True, left=False)
ax.xaxis.set_visible(False)
ax.set_ylabel('')
ax.tick_params(axis='y', labelsize=13, colors='#1E293B', length=0, pad=10)
ax.spines['left'].set_color('#CBD5E1')
ax.spines['left'].set_linewidth(1.2)

for index, row in df_resumo.iterrows():
    texto_rotulo = f"  {int(row['Quantidade'])} bens ({row['Percentual']:.1f}%)"
    cor_texto = '#1D4E68' if row['Grupo'] == 'Elite' else '#475569'
    peso_fonte = 'bold' if row['Grupo'] == 'Elite' else 'semibold'
    ax.text(
        row['Quantidade'],
        index,
        texto_rotulo,
        va='center',
        ha='left',
        fontsize=12.5,
        fontweight=peso_fonte,
        color=cor_texto
    )

ax.set_xlim(0, df_resumo['Quantidade'].max() * 1.28)

# 6. Storytelling: Título orientado a insight + Subtítulo explicativo + Nota de rodapé
fig.text(
    0.04, 0.92,
    "Quase 9 em cada 10 bens tombados refletem a memória da Elite",
    ha='left', fontsize=17.5, fontweight='bold', color='#0F172A'
)
fig.text(
    0.04, 0.855,
    f"Presença de cada grupo atribuído no total de bens classificados pelo IPHAN (Base: {total_bens:,} bens)".replace(',', '.'),
    ha='left', fontsize=12, color='#64748B'
)

fig.text(
    0.04, 0.03,
    "Nota: Como um mesmo bem pode estar associado a mais de um grupo (ex: 'elite, afro'), a soma dos percentuais ultrapassa 100%.",
    fontsize=9.5, color='#64748B', style='italic'
)

plt.subplots_adjust(left=0.25, right=0.95, top=0.78, bottom=0.11)

plt.savefig('grafico_grupos_atribuidos_iphan.png', dpi=300, facecolor='white')
plt.show()
