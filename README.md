# Análise do Patrimônio Cultural Tombado pelo IPHAN

Investigação em dados sobre **quem está representado na memória oficial do Brasil**, utilizando a base padronizada de **1.004 bens tombados e classificados** por grupo social.

## Estrutura do Repositório

```
├── apresentacao/
│   └── Apresentacao_Patrimonio_IPHAN_1004.pptx   # Apresentação final (15 slides, base 1.004 bens)
├── data/
│   ├── 2026_05_IPHAN_T (2)_corrigido.xlsx        # Base de dados do IPHAN
│   └── brasil_estados.geojson                    # Malha geográfica dos 27 estados
├── outputs/                                      # Gráficos gerados em alta resolução (300 DPI)
│   ├── 01_mapa_regioes.png
│   ├── 02_mapa_estados.png
│   ├── 03_patrimonio_catolico.png
│   └── 04_scatter_tempo_tramitacao.png
├── scripts/
│   ├── config.py                                 # Carregamento e limpeza padronizada (N = 1.004)
│   ├── 01_mapa_regioes.py                        # Mapa coroplético por região
│   ├── 02_mapa_estados.py                        # Mapa coroplético por estado (UF)
│   ├── 03_patrimonio_catolico.py                 # Participação e tipologia do patrimônio católico
│   ├── 04_scatter_tempo_tramitacao.py            # Dispersão: volume x tempo médio de espera
│   ├── 05_grupos_atribuidos.py                   # Distribuição por grupo social atribuído (Slide 12)
│   └── 06_grupos_por_regiao_stacked.py           # Grupos sociais por região / Inversão do Sul (Slide 13)
├── requirements.txt
└── README.md
```

## Como Executar

```bash
pip install -r requirements.txt
python scripts/01_mapa_regioes.py
python scripts/02_mapa_estados.py
python scripts/03_patrimonio_catolico.py
python scripts/04_scatter_tempo_tramitacao.py
```

## Principais Resultados (Base: 1.004 bens)

- **Concentração Regional:** Sudeste e Nordeste concentram **79,6%** (`799` de `1.004` bens).
- **Concentração Estadual:** MG (`184`), RJ (`182`) e BA (`159`) somam **52,3%** do acervo.
- **Patrimônio Católico:** **40,1%** (`403` bens), sendo **82,1%** igrejas, matrizes e capelas.
- **Tempo Médio de Tramitação:** **4,2 anos** (`917` processos com datas válidas), com destaque em laranja para os estados com média `≥ 10 anos` (`RO`, `MT`, `RR`, `DF`).
