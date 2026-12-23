import os
import numpy as np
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

# 2. Tratar UF, Regiões e Grupos Atribuídos
df.rename(columns={df.columns[1]: 'UF'}, inplace=True)
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

regioes_brasil = {
    'Norte': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
    'Nordeste': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
    'Centro-Oeste': ['DF', 'GO', 'MT', 'MS'],
    'Sudeste': ['ES', 'MG', 'RJ', 'SP'],
    'Sul': ['PR', 'RS', 'SC']
}
uf_para_regiao = {uf: reg for reg, ufs in regioes_brasil.items() for uf in ufs}
df['Regiao'] = df['UF'].map(uf_para_regiao)

col_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)][0]
col_grupo = [c for c in df.columns if 'grupo' in str(c).lower() and 'original' not in str(c).lower()][0]

df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()
df_tombados['Grupo'] = df_tombados[col_grupo].astype(str).str.strip().replace({
    '\\nelite, afro': 'elite, afro',
    '\nelite, afro': 'elite, afro',
    'indigena, elite': 'elite, indigena',
    'imigrantes, comunidade tradicional': 'imigrante, comunidade tradicional',
    'serm categoria': 'sem categoria'
})
df_validos = df_tombados[df_tombados['Grupo'] != 'nan'].copy()

def simplificar_grupo(g):
    gl = g.lower()
    if gl == 'elite':
        return 'Elite (exclusivo)'
    elif 'imigrante' in gl:
        return 'Imigrante'
    elif 'afro' in gl:
        return 'Afro / Misto'
    else:
        return 'Indígena / Tradicional / Outros'

df_validos['Macro_Grupo'] = df_validos['Grupo'].apply(simplificar_grupo)

ct_reg = pd.crosstab(df_validos['Regiao'], df_validos['Macro_Grupo'], normalize='index') * 100
ct_brasil = (df_validos['Macro_Grupo'].value_counts(normalize=True) * 100).to_frame().T
ct_brasil.index = ['BRASIL (Total)']

ordem_cols = ['Elite (exclusivo)', 'Imigrante', 'Afro / Misto', 'Indígena / Tradicional / Outros']
ct_final = pd.concat([ct_reg, ct_brasil])[ordem_cols]
ordem_linhas = ['Centro-Oeste', 'Nordeste', 'Norte', 'Sudeste', 'Sul', 'BRASIL (Total)']
ct_final = ct_final.loc[ordem_linhas]

# 3. Estética Editorial com Seaborn
sns.set_theme(style="white", context="talk")
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'

fig, ax = plt.subplots(figsize=(11.5, 6.0), dpi=300)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

cores_macro = ['#1E3A5F', '#D95D39', '#6D597A', '#588157']
left_acumulado = np.zeros(len(ct_final))

for i, col in enumerate(ordem_cols):
    valores = ct_final[col].values
    ax.barh(ct_final.index, valores, left=left_acumulado, color=cores_macro[i], height=0.58, label=col, edgecolor='white', linewidth=1.2)
    for j, val in enumerate(valores):
        if val >= 6.5:
            ax.text(
                left_acumulado[j] + val / 2,
                j,
                f"{val:.1f}%",
                ha='center', va='center', color='white', fontsize=11, fontweight='bold'
            )
    left_acumulado += valores

ax.invert_yaxis()
sns.despine(top=True, right=True, bottom=True, left=True)
ax.xaxis.set_visible(False)
ax.tick_params(axis='y', labelsize=12.5, colors='#1E293B', length=0, pad=10)

for ticklabel in ax.get_yticklabels():
    if ticklabel.get_text() in ['Sul', 'BRASIL (Total)']:
        ticklabel.set_fontweight('bold')
        ticklabel.set_color('#0F172A')

ax.set_xlim(0, 100)
ax.legend(loc='upper left', bbox_to_anchor=(0.0, 1.11), ncol=4, frameon=False, fontsize=10.5, handlelength=1.2, columnspacing=1.5)

fig.text(0.04, 0.93, "A exceção do Sul: única região onde a herança Imigrante supera a Elite",
         ha='left', fontsize=16.5, fontweight='bold', color='#0F172A')
fig.text(0.04, 0.87, "Proporção de grupos atribuídos nos bens tombados por região (Base: 1.004 bens classificados)",
         ha='left', fontsize=11.5, color='#64748B')

plt.subplots_adjust(left=0.18, right=0.96, top=0.76, bottom=0.06)
plt.savefig('04_grupos_por_regiao_stacked.png', dpi=300, facecolor='white')
plt.show()
