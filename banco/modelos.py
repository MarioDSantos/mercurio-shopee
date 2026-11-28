"""
Modelos de dados para persistência histórica no PostgreSQL.
Usar com psycopg2 ou SQLAlchemy (a integrar conforme necessidade).
"""

# DDL para criar as tabelas necessárias
DDL = """
-- Ciclos de análise executados
CREATE TABLE IF NOT EXISTS mercurio_ciclos (
    id          SERIAL PRIMARY KEY,
    loja        TEXT NOT NULL,
    iniciado_em TIMESTAMPTZ DEFAULT NOW(),
    concluido_em TIMESTAMPTZ,
    modo_acesso TEXT,
    status      TEXT DEFAULT 'em_andamento'  -- em_andamento | concluido | erro
);

-- Ações individuais de cada ciclo
CREATE TABLE IF NOT EXISTS mercurio_acoes (
    id              SERIAL PRIMARY KEY,
    ciclo_id        INT REFERENCES mercurio_ciclos(id),
    acao_id         TEXT,
    titulo          TEXT,
    tipo            TEXT,
    risco           TEXT,  -- baixo | medio | alto
    produto         TEXT,
    produto_id      TEXT,
    aprovado_por    TEXT,  -- auto | usuario | pendente
    executado_em    TIMESTAMPTZ DEFAULT NOW(),
    sucesso         BOOLEAN,
    mensagem        TEXT,
    simulado        BOOLEAN DEFAULT TRUE
);

-- Relatórios gerados
CREATE TABLE IF NOT EXISTS mercurio_relatorios (
    id          SERIAL PRIMARY KEY,
    ciclo_id    INT REFERENCES mercurio_ciclos(id),
    loja        TEXT,
    gerado_em   TIMESTAMPTZ DEFAULT NOW(),
    caminho     TEXT,
    conteudo    TEXT
);

-- Snapshots de métricas para acompanhamento de evolução
CREATE TABLE IF NOT EXISTS mercurio_metricas (
    id                      SERIAL PRIMARY KEY,
    loja                    TEXT,
    coletado_em             TIMESTAMPTZ DEFAULT NOW(),
    avaliacao_loja          NUMERIC,
    taxa_resposta_chat      NUMERIC,
    taxa_envio_prazo        NUMERIC,
    taxa_cancelamento       NUMERIC,
    gmv_30d                 NUMERIC,
    pedidos_30d             INT,
    visitantes_30d          INT,
    taxa_conversao          NUMERIC
);
"""
