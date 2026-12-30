"""
EDA de exemplo — dados 100% fictícios, gerados neste script.
Nenhum dado real de empresa.

Cenário: uma linha de produção genérica, com produção diária,
refugo e paradas ao longo de 180 dias. O objetivo é mostrar o
fluxo de uma análise exploratória curta: qualidade dos dados,
resumo estatístico, tendência e relação entre variáveis.

Dependências: pandas, numpy
Uso: python eda-exemplo.py
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(seed=42)  # seed fixa: resultado reproduzível

# ------------------------------------------------------------------
# 1. Geração dos dados fictícios
# ------------------------------------------------------------------
dias = pd.date_range("2026-01-01", periods=180, freq="D")
producao = rng.normal(loc=10_000, scale=800, size=len(dias)).round()
refugo_pct = np.clip(rng.normal(loc=2.0, scale=0.6, size=len(dias)), 0.2, None)
paradas_h = np.clip(rng.normal(loc=1.5, scale=1.0, size=len(dias)), 0, None)

df = pd.DataFrame(
    {
        "data": dias,
        "producao_un": producao,
        "refugo_pct": refugo_pct.round(2),
        "paradas_h": paradas_h.round(2),
    }
)

# Alguns valores faltantes de propósito, para tratar na EDA
df.loc[rng.choice(df.index, size=5, replace=False), "refugo_pct"] = np.nan

# ------------------------------------------------------------------
# 2. Qualidade dos dados
# ------------------------------------------------------------------
print("== Estrutura ==")
print(df.dtypes)
print("\n== Valores faltantes por coluna ==")
print(df.isna().sum())

# Decisão simples e declarada: preencher faltante de refugo com a mediana
df["refugo_pct"] = df["refugo_pct"].fillna(df["refugo_pct"].median())

# ------------------------------------------------------------------
# 3. Resumo estatístico
# ------------------------------------------------------------------
print("\n== Resumo estatístico ==")
print(df.describe().round(2))

# ------------------------------------------------------------------
# 4. Indicadores derivados
# ------------------------------------------------------------------
df["producao_boa_un"] = (df["producao_un"] * (1 - df["refugo_pct"] / 100)).round()
df["semana"] = df["data"].dt.to_period("W").apply(lambda p: p.start_time)

semanal = df.groupby("semana")[["producao_un", "producao_boa_un", "paradas_h"]].sum()
print("\n== Totais semanais (primeiras 5 semanas) ==")
print(semanal.head().round(1))

# ------------------------------------------------------------------
# 5. Relações entre variáveis
# ------------------------------------------------------------------
print("\n== Correlação (Pearson) ==")
print(df[["producao_un", "refugo_pct", "paradas_h"]].corr().round(2))

# Dias fora do padrão: refugo acima de média + 2 desvios (regra simples de CEP)
limite = df["refugo_pct"].mean() + 2 * df["refugo_pct"].std()
fora = df[df["refugo_pct"] > limite]
print(f"\n== Dias com refugo acima de {limite:.2f}% (média + 2σ): {len(fora)} ==")
print(fora[["data", "producao_un", "refugo_pct", "paradas_h"]].to_string(index=False))
