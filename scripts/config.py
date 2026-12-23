"""
Configurações e carregamento padronizado da base do IPHAN (1.004 bens tombados e classificados).
"""
import os
import pandas as pd

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "2026_05_IPHAN_T (2)_corrigido.xlsx")
GEOJSON_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "brasil_estados.geojson")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")

REGIOES_MAP = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul"
}

def carregar_base_classificada(data_path=DATA_FILE):
    """Carrega a planilha do IPHAN e filtra os 1.004 bens tombados com grupo social classificado."""
    df = pd.read_excel(data_path, header=1)
    df.rename(columns={df.columns[1]: "UF"}, inplace=True)
    df["UF"] = df["UF"].astype(str).str.strip().str.upper()

    col_status = "Estágio da Instrução (Portaria 11/86)"
    col_grupo = "Grupo atribuido"

    df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == "TOMBADO"].copy()
    df_tombados["Grupo_Limpo"] = df_tombados[col_grupo].astype(str).str.strip().replace({
        "\nelite, afro": "elite, afro",
        "
elite, afro": "elite, afro",
        "indigena, elite": "elite, indigena",
        "imigrantes, comunidade tradicional": "imigrante, comunidade tradicional",
        "serm categoria": "sem categoria"
    })
    df_class = df_tombados[df_tombados["Grupo_Limpo"] != "nan"].copy()
    df_class["Regiao"] = df_class["UF"].map(REGIOES_MAP)
    return df_class
