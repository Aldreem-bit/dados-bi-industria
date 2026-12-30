# Medidas DAX — exemplos genéricos comentados

> Exemplo fictício. Modelo assumido: tabela fato `fVendas` (colunas `Data`, `Quantidade`, `ValorUnitario`, `CustoUnitario`) e dimensão `dCalendario` (coluna `Data`), relacionadas por `Data`. Nenhum dado real.

## 1. Receita total

```dax
Receita =
SUMX (
    fVendas,
    fVendas[Quantidade] * fVendas[ValorUnitario]
)
```

`SUMX` percorre linha a linha porque a receita é produto de duas colunas da mesma linha. Se o modelo tiver coluna calculada de receita, prefira `SUM ( fVendas[Receita] )` — mais rápido.

## 2. Margem percentual (com proteção contra divisão por zero)

```dax
Margem % =
VAR Receita = [Receita]
VAR Custo =
    SUMX ( fVendas, fVendas[Quantidade] * fVendas[CustoUnitario] )
RETURN
    DIVIDE ( Receita - Custo, Receita )
```

`DIVIDE` devolve branco em vez de erro quando a receita é zero. Variáveis (`VAR`) evitam recalcular `[Receita]` duas vezes e deixam a leitura direta.

## 3. Acumulado no ano (YTD)

```dax
Receita YTD =
TOTALYTD ( [Receita], dCalendario[Data] )
```

Exige `dCalendario` marcada como tabela de datas e contínua (sem buracos). Sem isso, `TOTALYTD` quebra silenciosamente.

## 4. Mesmo período do ano anterior

```dax
Receita Ano Anterior =
CALCULATE (
    [Receita],
    SAMEPERIODLASTYEAR ( dCalendario[Data] )
)
```

Base para qualquer comparativo ano contra ano. Combine com a medida 3 para YTD vs. YTD anterior.

## 5. Participação no total (ignorando o filtro da categoria)

```dax
Participacao % =
DIVIDE (
    [Receita],
    CALCULATE ( [Receita], ALL ( dProduto[Categoria] ) )
)
```

`ALL` remove só o filtro de categoria e mantém os demais (data, região etc.). Trocar `ALL` por `ALLSELECTED` se a participação deve respeitar o que o usuário selecionou no relatório.

## 6. Média móvel de 7 dias

```dax
Receita Media Movel 7d =
VAR DataMax = MAX ( dCalendario[Data] )
RETURN
    AVERAGEX (
        DATESINPERIOD ( dCalendario[Data], DataMax, -7, DAY ),
        [Receita]
    )
```

Suaviza ruído diário sem esconder tendência. Para processo industrial, a mesma ideia vale para qualquer indicador diário ruidoso — ajuste a janela ao ritmo do processo, não ao calendário.
