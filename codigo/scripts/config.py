"""Configuração comum do pipeline da Etapa I (Engenheiro de Dados).

Todos os parâmetros que afetam resultados ficam aqui, com a justificativa ao
lado e o registro de decisão correspondente (docs/decisoes/).

Caminho do banco parametrizável, em ordem de precedência:
  1. argumento --db na linha de comando de cada script;
  2. variável de ambiente GITSKILLS_DB;
  3. padrão data/agent_skills_sample.db.
O banco é sempre aberto em modo somente leitura (mode=ro).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DIR_SQL = RAIZ / "codigo" / "sql"
DIR_INTER = RAIZ / "data" / "intermediario"
DIR_ANALITICO = RAIZ / "data" / "analitico"
DB_PADRAO = RAIZ / "data" / "agent_skills_sample.db"

# ---------------------------------------------------------------- parâmetros
# Números publicados pelos organizadores (README do GitSkills / contexto).
PUBLICADO_AMOSTRA = {"ocorrencias": 29_786, "conteudos": 13_000, "repositorios": 11_841}
PUBLICADO_COMPLETO = {"ocorrencias": 3_797_117, "conteudos": 1_877_981, "repositorios": 282_200}

# Semente única para toda aleatoriedade do pipeline (dec. 005 e 008).
SEED = 42
# langdetect: DetectorFactory.seed (mesmo valor do trabalho anterior, p/ comparar).
SEED_LANGDETECT = 0
# Quantos caracteres do texto limpo vão ao detector de idioma (dec. 005).
IDIOMA_MAX_CHARS = 1500
# Abaixo disto (letras no texto limpo) o idioma fica "indeterminado".
IDIOMA_MIN_CHARS = 20

# Limite mínimo de palavras no corpo limpo (sem front matter e sem código) para
# que o conteúdo tenha instrução suficiente para caracterizar conhecimento (dec. 003).
MIN_PALAVRAS_CORPO = 20

# Marco da especificação: Agent Skills anunciadas em out/2025 (dec. 003).
DATA_ESPECIFICACAO = "2025-10-01"

# Catálogos (dec. 004). Limiar expresso em tamanho ESTIMADO no conjunto
# completo, para que o mesmo critério valha na amostra e nos 41 GB.
LIMIAR_VOLUME_ESTIMADO = 1_000   # conteúdos distintos estimados no repo => "repo massivo"
LIMIAR_KW_ESTIMADO = 400         # volume estimado mínimo p/ repo com nome/descrição de catálogo
LIMIAR_REPLICACAO_FRAC = 0.5     # fração dos conteúdos do repo que também existem em outro dono
RE_PALAVRA_CATALOGO = re.compile(
    r"(?i)\b(registry|mirror|awesome|collection|collections|marketplace|catalog|catalogue|"
    r"hub|library|archive|backup|pool|store|aggregat\w*|agregador|curated|directory|index|"
    r"bank|vault|dump)\b|skills?[-_ ]?(hub|store|bank|library|pool|collection|registry)"
)

# Amostra de anotação (dec. 008). Tamanho padrão proposto, sujeito à dupla.
TAMANHO_AMOSTRA_PADRAO = 200
TAMANHO_PILOTO = 50
FATOR_RESERVA = 2          # lista ordenada com o dobro do necessário em cada estrato
MAX_POR_DONO_NO_ESTRATO = 1
IDIOMAS_ANOTACAO = ("en", "pt")


# ------------------------------------------------------------------ utilidades
def argumentos(descricao: str) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=descricao)
    p.add_argument("--db", default=os.environ.get("GITSKILLS_DB", str(DB_PADRAO)),
                   help="caminho do SQLite do GitSkills (amostra ou completo)")
    p.add_argument("--chunk", type=int, default=5_000,
                   help="linhas por lote nas leituras de texto (streaming)")
    return p.parse_args()


def conectar(db: str | Path, permitir_temp: bool = False) -> sqlite3.Connection:
    """Abre o banco em mode=ro (o arquivo nunca é escrito).

    Com permitir_temp=False também liga PRAGMA query_only. Com True, permite
    tabelas TEMP (ficam em memória/arquivo temporário, não no banco)."""
    caminho = Path(db).resolve()
    if not caminho.exists():
        raise FileNotFoundError(caminho)
    con = sqlite3.connect(f"file:{caminho.as_posix()}?mode=ro", uri=True)
    if not permitir_temp:
        con.execute("PRAGMA query_only = 1")
    return con


def ler_sql(nome: str) -> str:
    return (DIR_SQL / nome).read_text(encoding="utf-8")


def consultas_nomeadas(nome: str) -> dict[str, str]:
    """Lê um arquivo .sql com blocos '-- name: x' e devolve {x: sql}."""
    blocos, atual, linhas = {}, None, []
    for linha in ler_sql(nome).splitlines():
        m = re.match(r"--\s*name:\s*(\S+)", linha)
        if m:
            if atual:
                blocos[atual] = "\n".join(linhas).strip()
            atual, linhas = m.group(1), []
        elif atual:
            linhas.append(linha)
    if atual:
        blocos[atual] = "\n".join(linhas).strip()
    return blocos


def q(con: sqlite3.Connection, sql: str, params=()) -> pd.DataFrame:
    return pd.read_sql_query(sql, con, params=params)


def fracao_amostral(con: sqlite3.Connection) -> float:
    """Fração de conteúdos do banco em uso em relação ao conjunto completo.

    Na amostra ~0,0069; no conjunto completo = 1. Usada para escalar limiares
    de volume por repositório (dec. 004)."""
    n = con.execute("SELECT COUNT(DISTINCT file_sha) FROM artifacts").fetchone()[0]
    return min(1.0, n / PUBLICADO_COMPLETO["conteudos"])


def salvar_json(obj, caminho: Path) -> None:
    caminho.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


DIR_INTER.mkdir(parents=True, exist_ok=True)
DIR_ANALITICO.mkdir(parents=True, exist_ok=True)
