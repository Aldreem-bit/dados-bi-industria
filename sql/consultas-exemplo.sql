-- ============================================================
-- Consultas SQL de exemplo — esquema 100% fictício
-- Nenhum dado ou estrutura real de empresa.
--
-- Esquema assumido:
--   produtos  (id, nome, categoria)
--   pedidos   (id, data_pedido, cliente_id, status)
--   itens     (pedido_id, produto_id, quantidade, valor_unitario)
-- ============================================================

-- 1) Receita por categoria no mês corrente
--    Pergunta: quais categorias puxam a receita do mês?
SELECT
    p.categoria,
    SUM(i.quantidade * i.valor_unitario) AS receita
FROM itens i
JOIN pedidos  pe ON pe.id = i.pedido_id
JOIN produtos p  ON p.id  = i.produto_id
WHERE pe.status = 'concluido'
  AND pe.data_pedido >= DATE_TRUNC('month', CURRENT_DATE)  -- PostgreSQL
GROUP BY p.categoria
ORDER BY receita DESC;

-- 2) Ticket médio por mês (últimos 12 meses)
--    Pergunta: o valor médio por pedido está subindo ou caindo?
SELECT
    DATE_TRUNC('month', pe.data_pedido) AS mes,
    COUNT(DISTINCT pe.id)               AS pedidos,
    SUM(i.quantidade * i.valor_unitario)
        / COUNT(DISTINCT pe.id)         AS ticket_medio
FROM pedidos pe
JOIN itens i ON i.pedido_id = pe.id
WHERE pe.status = 'concluido'
  AND pe.data_pedido >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY mes
ORDER BY mes;

-- 3) Top 10 produtos por receita, com participação acumulada (Pareto)
--    Pergunta: poucos produtos concentram a receita?
WITH receita_produto AS (
    SELECT
        p.nome,
        SUM(i.quantidade * i.valor_unitario) AS receita
    FROM itens i
    JOIN pedidos  pe ON pe.id = i.pedido_id
    JOIN produtos p  ON p.id  = i.produto_id
    WHERE pe.status = 'concluido'
    GROUP BY p.nome
)
SELECT
    nome,
    receita,
    receita / SUM(receita) OVER () AS participacao,
    SUM(receita) OVER (ORDER BY receita DESC)
        / SUM(receita) OVER ()     AS participacao_acumulada
FROM receita_produto
ORDER BY receita DESC
LIMIT 10;

-- 4) Produtos sem venda nos últimos 90 dias
--    Pergunta: o que está parado no catálogo?
SELECT p.id, p.nome, p.categoria
FROM produtos p
WHERE NOT EXISTS (
    SELECT 1
    FROM itens i
    JOIN pedidos pe ON pe.id = i.pedido_id
    WHERE i.produto_id = p.id
      AND pe.status = 'concluido'
      AND pe.data_pedido >= CURRENT_DATE - INTERVAL '90 days'
)
ORDER BY p.categoria, p.nome;
