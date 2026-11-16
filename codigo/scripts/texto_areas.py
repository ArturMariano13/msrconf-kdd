"""Medidas de texto da rodada 004 (dec. 017 e 019).

- Normalização do texto para o dicionário de áreas do SWEBOK.
- Contagem de termos por área (específicos e ambíguos), por skill.
- Atributos da `description` (gatilho, forma da primeira palavra, ferramenta
  nomeada) e menção a agentes de IA específicos.

Tudo determinístico (sem aleatoriedade). O dicionário fica em
`docs/01-dados/dicionario-areas-swebok.csv` (versionado).
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
ARQ_DICIONARIO = RAIZ / "docs" / "01-dados" / "dicionario-areas-swebok.csv"

# ------------------------------------------------------------ normalização
RE_CERCA = re.compile(r"(```|~~~).*?(\1|$)", re.S)   # bloco cercado (fecha ou vai ao fim)
RE_URL = re.compile(r"https?://\S+")
RE_TAG = re.compile(r"<[^>]+>")
RE_NAO = re.compile(r"[^a-z0-9+#]+")


def normalizar(texto: str | None) -> str:
    """Texto para o dicionário: sem blocos de código cercados, URLs e tags;
    código em linha mantido (só tira as crases); minúsculas; tudo fora de
    [a-z0-9+#] vira espaço. Retorna com espaço nas pontas para facilitar."""
    if not texto:
        return " "
    t = RE_CERCA.sub(" ", texto)
    t = RE_URL.sub(" ", t)
    t = RE_TAG.sub(" ", t)
    t = RE_NAO.sub(" ", t.lower())
    return " " + " ".join(t.split()) + " "


# ------------------------------------------------------------- dicionário
def carregar_dicionario(caminho: Path = ARQ_DICIONARIO) -> pd.DataFrame:
    d = pd.read_csv(caminho, sep=";", dtype=str, keep_default_na=False)
    assert set(d.tipo) <= {"especifico", "ambiguo"}, d.tipo.unique()
    for p in d.padrao:
        re.compile(p)
    return d


def compilar(d: pd.DataFrame) -> dict[tuple[str, str], re.Pattern]:
    """Um regex por (área, tipo) e, para a subárea de interface, ('DES_UI', tipo).

    Cada alternativa é envolvida por fronteira de palavra sobre [a-z0-9+#].
    O grupo nomeado captura o termo casado (para contar termos distintos)."""
    out = {}
    chaves = [(a, t) for a in d.area_cod.unique() for t in ("especifico", "ambiguo")]
    for a, t in chaves:
        sub = d[(d.area_cod == a) & (d.tipo == t)]
        if len(sub):
            out[(a, t)] = _regex(sub.padrao)
    ui = d[(d.subarea == "interface") & (d.tipo == "especifico")]
    out[("DES_UI", "especifico")] = _regex(ui.padrao)
    return out


def _regex(padroes) -> re.Pattern:
    alt = "|".join(f"(?:{p})" for p in padroes)
    return re.compile(rf"(?<![a-z0-9+#])(?:{alt})(?![a-z0-9+#])")


def achados(textos_norm: pd.Series, regexes: dict) -> dict:
    """Para cada (área, tipo): Series com a lista de strings casadas por texto.
    Termos ambíguos são casados à parte e podem se sobrepor aos específicos
    (ex.: 'tests' dentro de 'unit tests'); só importam para o teto."""
    return {k: textos_norm.map(lambda s, rx=rx: [m.group(0).strip() for m in rx.finditer(s)])
            for k, rx in regexes.items()}


def contar(textos_norm: pd.Series, regexes: dict, ach: dict | None = None,
           excluir: dict | None = None) -> pd.DataFrame:
    """Para cada (área, tipo): nº de ocorrências e nº de termos distintos
    (string casada) por texto. Colunas `<area>_<esp|amb>_n` e `_dist`.
    `excluir` = {área: conjunto de strings} retiradas dos específicos e
    somadas aos ambíguos (versão 2 do dicionário)."""
    ach = ach if ach is not None else achados(textos_norm, regexes)
    excluir = excluir or {}
    cols = {}
    for (a, t), lst in ach.items():
        suf = "esp" if t == "especifico" else "amb"
        if suf == "esp" and a in excluir:
            ex = excluir[a]
            lst = lst.map(lambda x, ex=ex: [w for w in x if w not in ex])
        cols[f"{a}_{suf}_n"] = lst.map(len).astype(np.int32)
        cols[f"{a}_{suf}_dist"] = lst.map(lambda x: len(set(x))).astype(np.int16)
    for a, ex in excluir.items():   # rebaixados contam no teto
        if f"{a}_amb_n" in cols:
            extra = ach[(a, "especifico")].map(lambda x, ex=ex: sum(w in ex for w in x))
            cols[f"{a}_amb_n"] = (cols[f"{a}_amb_n"] + extra).astype(np.int32)
    return pd.DataFrame(cols, index=textos_norm.index)


def trechos(texto_norm: str, rx: re.Pattern, janela: int = 80, maximo: int = 1):
    """Até `maximo` trechos (termo, contexto) em torno das ocorrências."""
    out = []
    for m in rx.finditer(texto_norm):
        ini, fim = max(0, m.start() - janela), min(len(texto_norm), m.end() + janela)
        out.append((m.group(0).strip(), "…" + texto_norm[ini:m.start()] + "[[" + m.group(0).strip() + "]]"
                    + texto_norm[m.end():fim] + "…"))
        if len(out) >= maximo:
            break
    return out


# ---------------------------------------------------- atributos da descrição
RE_GATILHO = re.compile(
    r"\b(use (this skill |this |it )?(when|whenever|if)\b|use this skill\b|when (the )?user\b|"
    r"triggers?\b|triggered\b|invoked? when\b|activates? when\b|activated when\b)",
    re.I,
)

VERBOS = sorted(set("""
access add analyze analyse answer apply assess assist audit author automate build calculate capture check clean
collect compare compose configure connect control convert coordinate craft create curate debug decide define deliver
deploy design detect develop diagnose discover document download draft edit enable enforce ensure establish estimate
evaluate execute explain explore export extract fetch find fix follow format generate get guide handle help identify
implement import improve inspect install integrate interact invoke launch lint list load maintain make manage map
measure migrate monitor navigate optimize optimise orchestrate organize package parse perform plan prepare prioritize
process produce profile provide publish query read record recommend refactor refine remove render report research
resolve restore retrieve review run scaffold scan schedule scrape search select send set setup share show simulate
start store structure submit summarize summarise support sync teach test track transform translate troubleshoot turn
update upgrade upload use validate verify view visualize visualise work wrap write
""".split()))


def terceira_pessoa(v: str) -> set[str]:
    if v.endswith("y") and v[-2] not in "aeiou":
        return {v[:-1] + "ies"}
    if v.endswith(("s", "sh", "ch", "x", "z", "o")):
        return {v + "es"}
    return {v + "s"}


VERBOS_3P = {f: v for v in VERBOS for f in terceira_pessoa(v)}
RE_PRIMEIRA = re.compile(r"[A-Za-z]+")


def forma_inicio(desc: str | None) -> str:
    if not desc:
        return "outro"
    m = RE_PRIMEIRA.search(desc.strip().strip("\"'>|- "))
    if not m:
        return "outro"
    w = m.group(0).lower()
    if w in VERBOS:
        return "imperativo"
    if w in VERBOS_3P:
        return "terceira_pessoa"
    return "outro"


FERRAMENTAS = """
git github gitlab bitbucket docker kubernetes k8s terraform ansible helm aws azure gcp vercel netlify cloudflare
supabase firebase heroku python javascript typescript java kotlin swift rust golang ruby php scala elixir dart
react vue angular svelte nextjs next js nuxt remix astro node nodejs deno bun django flask fastapi rails laravel
spring express nestjs tailwind shadcn flutter android ios xcode unity godot postgres postgresql mysql sqlite
mongodb redis elasticsearch kafka spark airflow dbt snowflake bigquery pandas numpy pytorch tensorflow langchain
openai stripe slack notion jira confluence linear figma n8n zapier excel pdf docx pptx ffmpeg obsidian salesforce
shopify wordpress playwright puppeteer selenium pytest jest vitest npm pnpm pip uv graphql grpc prisma
drizzle sentry grafana prometheus datadog jenkins nginx linux bash powershell vscode neovim vim tmux
""".split()
RE_FERRAMENTA = re.compile(r"(?<![a-z0-9])(" + "|".join(sorted(map(re.escape, FERRAMENTAS), key=len, reverse=True))
                           + r")(?![a-z0-9])")


def menciona_ferramenta(texto_norm: str) -> bool:
    return bool(RE_FERRAMENTA.search(texto_norm))


# ------------------------------------------------------- agentes de IA
AGENTES = {
    "claude": re.compile(r"(?i)\bclaude\b|\banthropic\b|\.claude/|claude\.md"),
    "cursor": re.compile(r"\bCursor\b|(?i:\.cursor/|\.cursorrules|cursor rules|cursor ide)"),
    "codex": re.compile(r"(?i)\bcodex\b"),
    "copilot": re.compile(r"(?i)\bcopilot\b"),
    "gemini": re.compile(r"(?i)\bgemini\b"),
    "windsurf": re.compile(r"(?i)\bwindsurf\b"),
    "cline_roo": re.compile(r"(?i)\bcline\b|\.clinerules|\broo ?code\b"),
    "aider": re.compile(r"(?i)\baider\b"),
    "opencode": re.compile(r"(?i)\bopencode\b"),
    "kiro": re.compile(r"(?i)\bkiro\b"),
}


def agentes_mencionados(texto: str | None) -> list[str]:
    if not texto:
        return []
    return [a for a, rx in AGENTES.items() if rx.search(texto)]
