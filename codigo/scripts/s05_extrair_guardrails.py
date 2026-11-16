"""Extração de trechos de guardrail dos SKILL.md (dec. 020; insumo da rodada 005).

Não depende do banco: parte de `data/analitico/conteudos_texto.parquet`
(coluna `corpo`, já sem front matter) e de `populacao_principal.parquet`
(escopo = população principal ∩ `rec_ingles`). Roda igual no conjunto
completo depois de `executar_etapa1.py` (lê o texto em lotes).

Obs.: o prefixo `s05_` repete o de `s05_catalogos.py` por pedido explícito da
sessão coordenadora; este script é independente da Etapa I e roda depois dela.

Unidade = trecho: um item de lista, uma linha de tabela (dados) ou uma frase
de parágrafo. Blocos de código cercados (``` ou ~~~) são ignorados.

Duas fontes (registradas por trecho):
  (S) seção: trecho dentro de uma seção cujo título casa com RE_TITULO, até o
      próximo título de nível igual ou superior (subtítulos ficam dentro);
  (I) imperativo: trecho cujo início (após marcadores de lista, numeração,
      caixa de seleção, ênfase, emoji, citação e um rótulo curto opcional
      'Rótulo:') casa com RE_GATILHO.
  fonte = 'S', 'I' ou 'S+I'.

Saídas:
  data/analitico/guardrails_trechos.parquet     uma linha por trecho
  data/analitico/guardrails_por_skill.parquet   uma linha por file_sha do escopo
  data/intermediario/05g_segmentos_descartados.csv   contagem dos descartes
  data/intermediario/05g_titulos_capturados.csv      títulos de seção que casaram
  data/intermediario/05g_perfil.json                 números do perfilamento
  data/intermediario/05g_templates_top.csv           trechos idênticos em várias skills
  data/intermediario/guardrails_precisao_amostra.csv 50 trechos (semente 42) p/ leitura
      (sem julgamento; os julgamentos por leitura ficam em guardrails_precisao.csv,
      regra v2, e guardrails_precisao_v1.csv, regra v1 — escritos à parte,
      não sobrescritos por este script)
Uso: python codigo/scripts/s05_extrair_guardrails.py [--chunk N]
"""
from __future__ import annotations

import re
from collections import Counter

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import config as C

# ------------------------------------------------------------------ parâmetros
MIN_PALAVRAS_TRECHO = 3          # trechos com < 3 palavras no texto limpo são descartados
N_PRECISAO_POR_FONTE = 25        # amostra de leitura: 25 com S e 25 com I (sem sobreposição)

# Títulos de seção de restrição. Casados contra o título normalizado
# (minúsculas, sem ênfase/emoji/numeração). Escolhidos a partir da contagem de
# títulos nas 9.657 skills em inglês (ver dicionario-guardrails.md, §2).
# Fora por decisão: error handling, troubleshooting, best practices, common
# issues, failure modes, edge cases, principles, requirements, scope (sozinho),
# notes (sozinho): descrevem procedimento ou orientação, não restrição.
#
# Versão 1 (primeira passada; precisão por leitura 10/25 'sim' na fonte S,
# guardrails_precisao_v1.csv). Mantida aqui só para reprodução.
TERMOS_TITULO_V1 = [
    r"guard ?-?rails?", r"constraints?", r"limitations?", r"limits", r"restrictions?",
    r"restricted", r"anti ?-?patterns?", r"pitfalls?", r"mistakes", r"gotchas?",
    r"red flags?", r"rules?", r"boundar(y|ies)", r"caveats?", r"warnings?", r"cautions?",
    r"what not to do", r"when not to(?: use)?", r"do not", r"don'?t", r"dos and don'?ts",
    r"never", r"must(?! ?-?haves?)", r"avoid", r"prohibit\w*", r"forbidden", r"non ?-?negotiables?",
    r"out of scope", r"non ?-?goals?", r"important", r"when to stop", r"stop conditions?",
    r"escalat\w*", r"safety", r"security (?:considerations?|notes?|rules?|guidelines?|constraints?|"
    r"requirements?|boundaries|guardrails?|checks?|warnings?)", r"permissions?",
]
RE_TITULO_V1 = re.compile(r"\b(?:" + "|".join(TERMOS_TITULO_V1) + r")\b|^security$")
RE_TITULO_EXCLUI_V1 = re.compile(r"\brate ?-?limit\w*|\bbusiness rules?\b|\bfirewall rules?\b|"
                                 r"\balert(ing)? rules?\b|\brules? engine\b|\bpermissions? model\b")

# Versão 2 (em uso; ajuste único após a leitura da v1). Mudanças:
#  - 'rules' só como título inteiro/no início ('Rules', 'Rules of engagement')
#    ou com modificador de restrição ('hard/critical/core/safety… rules');
#    'design/naming/TSDoc… rules' (especificação de domínio) saem;
#  - 'boundary/boundaries' só no início ou com modificador (skill, scope, hard,
#    safety, security, ethical…); 'module/error boundaries' saem;
#  - 'do not', "don't", 'never', 'must', 'avoid', 'important' só no início do
#    título (evita títulos de passo como 'Propose boundaries (do not write yet)');
#  - 'escalation' só no início ou como 'when to escalate'; 'permissions' sai;
#  - exclusões de termos de domínio: type safety, privilege escalation,
#    theory of constraints, 'rule of N', 'N/N rule', error/module boundaries.
MOD_REGRA = (r"hard|critical|core|key|important|golden|strict|absolute|mandatory|non ?-?negotiable|"
             r"safety|security|operating|operational|general|ground|agent|behaviou?r(?:al)?|global|"
             r"iron|fundamental|guard|stop|scope|boundary|quick|working|shared|interaction|response")
MOD_FRONTEIRA = (r"skill|scope|hard|safety|security|ethical|capability|accountability|agent|operating|"
                 r"operational|trust|permission")
TERMOS_TITULO = [
    r"guard ?-?rails?", r"constraints?", r"limitations?", r"limits", r"restrictions?",
    r"restricted", r"anti ?-?patterns?", r"pitfalls?", r"mistakes", r"gotchas?",
    r"red flags?", r"caveats?", r"warnings?", r"cautions?",
    r"what not to do", r"what to avoid", r"when not to(?: use)?", r"dos and don'?ts", r"do / don'?t",
    r"must not", r"prohibit\w*", r"forbidden", r"non ?-?negotiables?",
    r"out of scope", r"non ?-?goals?", r"when to stop", r"stop conditions?", r"stop rules",
    r"when to escalate", r"safety",
    r"security (?:considerations?|notes?|rules?|guidelines?|constraints?|requirements?|boundaries|"
    r"guardrails?|warnings?)",
    rf"(?:{MOD_REGRA}) rules?", rf"(?:{MOD_FRONTEIRA}) boundar(?:y|ies)",
]
TERMOS_TITULO_INICIO = [
    r"rules?", r"boundar(?:y|ies)", r"do not", r"don'?t", r"never", r"must", r"avoid",
    r"important", r"escalat\w*", r"security$",
]
RE_TITULO = re.compile(r"\b(?:" + "|".join(TERMOS_TITULO) + r")\b|^(?:"
                       + "|".join(TERMOS_TITULO_INICIO) + r")\b")
# Exclusões: casam um termo acima mas descrevem outra coisa.
RE_TITULO_EXCLUI = re.compile(
    r"\brate ?-?limit\w*|\bbusiness rules?\b|\bfirewall rules?\b|\balert(ing)? rules?\b|"
    r"\brules? engine\b|\bpermissions? model\b|\btype safety\b|\bprivilege escalation\b|"
    r"\btheory of constraints\b|\brule of \d+|\d+/\d+ rule|\b(error|module) boundar")

# Gatilhos imperativos no INÍCIO do trecho (minúsculas, apóstrofo reto).
GATILHOS = [
    r"never", r"do not", r"don't", r"dont", r"must not", r"mustn't", r"must", r"should not",
    r"shouldn't", r"always", r"avoid", r"refrain from", r"under no circumstances",
    r"not allowed", r"forbidden", r"prohibited",
    # 'only' restritivo: exclui 'only 3', 'only the', 'only a' etc. (descritivo)
    r"only(?!\s+(?:\d|a\b|an\b|the\b|one\b|two\b|three\b|some\b|few\b|for\b|works\b|supports?\b))",
    # avisos: exigem ':' ou '!' logo depois (evita 'Important files are ...')
    r"(?:important|warning|caution|critical|danger|security|safety|note well)\s*[:!]",
    # parar / pedir confirmação
    r"stop(?=\s*[:!]|\s+(?:and|if|when|immediately|here|before)\b)",
    r"(?:ask|wait) (?:the user )?for (?:explicit )?(?:user )?(?:confirmation|approval|permission)",
    r"(?:ask|check with|confirm with) the user (?:before|first)",
    r"(?:require|requires|get|obtain) (?:explicit )?(?:user )?(?:confirmation|approval|permission)",
]
RE_GATILHO = re.compile(r"^(?:" + "|".join(GATILHOS) + r")(?![\w'])", re.I)

# --------------------------------------------------------------- expressões
RE_CERCA = re.compile(r"^\s*(`{3,}|~{3,})")
RE_TITULO_MD = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
RE_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d{1,3}[.)])\s+(.*)$")
RE_HR = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
RE_TAB_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
RE_CITACAO = re.compile(r"^\s*(>\s?)+")
RE_COMENTARIO = re.compile(r"<!--.*?-->", re.S)
RE_FRASE = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[*_`]*[A-Z0-9])")
# Prefixos removidos antes de testar o gatilho (repetidos até estabilizar).
RE_PREFIXO = re.compile(
    r"^(?:\s+|[-*+]\s+|\d{1,3}[.)]\s+|\[[ xX]\]\s*|[*_~]+|[>]+|"
    r"[^\w\s'\"(\[`]+\s*)"   # emoji / símbolos (⚠️ ❌ 🚫 → etc.)
)
# Rótulo curto opcional antes do gatilho: '**Secrets**: Never ...', 'Rule 3 — Always ...'
RE_ROTULO = re.compile(r"^[\w][\w '/&().*_-]{0,40}?\s*(?::|—|–| - )\s*")

RE_MD_IMG = re.compile(r"!\[[^\]]*\]\([^)]*\)")
RE_MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
RE_COD_LINHA = re.compile(r"`+[^`]*`+")
RE_URL = re.compile(r"(?:https?://|www\.)\S+")
RE_TAG = re.compile(r"<[^>]+>")
RE_NAO_PALAVRA = re.compile(r"[^\w\s'-]|_")
# Trecho que termina em ':' (fora ênfase): frase introdutória de uma lista
# ('**Don't use when:**'). Só sinalizado (eh_introducao), não descartado.
RE_INTRODUCAO = re.compile(r":[\s*_)]*$")


# ------------------------------------------------------------------ funções
def norm_apostrofo(s: str) -> str:
    return s.replace("’", "'").replace("‘", "'")


def titulo_normalizado(t: str) -> str:
    t = norm_apostrofo(t).lower()
    t = RE_COD_LINHA.sub(lambda m: m.group(0).strip("`"), t)
    t = re.sub(r"[*_`~]", "", t)
    t = re.sub(r"^\s*(step\s*)?\d+([.)]|:)?\s*", "", t)       # numeração
    t = re.sub(r"[^\w\s'&/-]", " ", t)                          # emoji, pontuação
    return re.sub(r"\s+", " ", t).strip()


def titulo_restritivo(t_norm: str) -> bool:
    return bool(RE_TITULO.search(t_norm)) and not RE_TITULO_EXCLUI.search(t_norm)


def inicio_para_gatilho(s: str) -> str:
    s = norm_apostrofo(s).strip()
    for _ in range(8):
        novo = RE_PREFIXO.sub("", s, count=1)
        if novo == s:
            break
        s = novo
    return s.strip()


def tem_gatilho(texto: str) -> bool:
    s = inicio_para_gatilho(texto)
    if RE_GATILHO.match(s):
        return True
    m = RE_ROTULO.match(s)   # rótulo curto + gatilho
    if m:
        resto = inicio_para_gatilho(s[m.end():])
        return bool(RE_GATILHO.match(resto))
    return False


def limpar(texto: str, manter_codigo: bool = False) -> str:
    t = norm_apostrofo(texto)
    t = RE_MD_IMG.sub(" ", t)
    t = RE_MD_LINK.sub(r"\1", t)
    t = RE_URL.sub(" ", t)
    if manter_codigo:
        t = t.replace("`", " ")
    else:
        t = RE_COD_LINHA.sub(" ", t)
    t = RE_TAG.sub(" ", t)
    t = RE_NAO_PALAVRA.sub(" ", t.lower())
    toks = [w.strip("'-") for w in t.split()]
    return " ".join(w for w in toks if w)


def segmentar(corpo: str):
    """Gera (linha, tipo, texto_original, titulo_secao_guardrail) por segmento.

    tipo ∈ {'item', 'tabela', 'frase'}. titulo_secao_guardrail é o título
    original da seção restritiva mais externa que contém o segmento (ou None).
    Também devolve, via lista 'titulos', os títulos restritivos encontrados."""
    corpo = RE_COMENTARIO.sub(lambda m: "\n" * m.group(0).count("\n"), corpo or "")
    linhas = corpo.splitlines()
    n = len(linhas)
    # pré-passo: cercas de código e cabeçalhos de tabela
    em_codigo = [False] * n
    cerca = None
    for i, ln in enumerate(linhas):
        m = RE_CERCA.match(ln)
        if cerca is None:
            if m:
                cerca = m.group(1)
                em_codigo[i] = True
        else:
            em_codigo[i] = True
            if m and m.group(1)[0] == cerca[0] and len(m.group(1)) >= len(cerca) \
                    and ln.strip().strip(cerca[0]) == "":
                cerca = None
    pular = set()
    for i in range(1, n):
        if not em_codigo[i] and RE_TAB_SEP.match(linhas[i]) and "|" in linhas[i] \
                and linhas[i - 1].strip().startswith("|"):
            pular.update((i - 1, i))

    segs, titulos = [], []
    pilha_sec = []          # [(nivel, titulo_original)] seções restritivas abertas
    bloco = None            # dict(tipo, linha, partes, indent)

    def secao_atual():
        return pilha_sec[0][1] if pilha_sec else None

    def fechar():
        nonlocal bloco
        if bloco is None:
            return
        txt = " ".join(p.strip() for p in bloco["partes"]).strip()
        if txt:
            if bloco["tipo"] == "par":
                for fr in RE_FRASE.split(txt):
                    if fr.strip():
                        segs.append((bloco["linha"], "frase", fr.strip(), bloco["sec"]))
            else:
                segs.append((bloco["linha"], bloco["tipo"], txt, bloco["sec"]))
        bloco = None

    for i, ln in enumerate(linhas):
        if em_codigo[i]:
            fechar()
            continue
        if i in pular:
            fechar()
            continue
        if not ln.strip():
            fechar()
            continue
        mt = RE_TITULO_MD.match(ln)
        if mt:
            fechar()
            nivel, tit = len(mt.group(1)), mt.group(2)
            while pilha_sec and pilha_sec[-1][0] >= nivel:
                pilha_sec.pop()
            # fecha também seções restritivas quando um título de nível <= aparece
            if titulo_restritivo(titulo_normalizado(tit)):
                titulos.append(tit.strip())
                pilha_sec.append((nivel, tit.strip()))
            continue
        if RE_HR.match(ln):
            fechar()
            continue
        conteudo = RE_CITACAO.sub("", ln) if RE_CITACAO.match(ln) else ln
        if conteudo.strip().startswith("|"):
            fechar()
            celulas = [c.strip() for c in conteudo.strip().strip("|").split("|")]
            txt = " — ".join(c for c in celulas if c)
            if txt:
                segs.append((i + 1, "tabela", txt, secao_atual()))
            continue
        mi = RE_ITEM.match(conteudo)
        if mi:
            fechar()
            bloco = {"tipo": "item", "linha": i + 1, "partes": [mi.group(2)], "sec": secao_atual()}
            continue
        if bloco is not None:          # continuação (item ou parágrafo)
            bloco["partes"].append(conteudo)
            continue
        bloco = {"tipo": "par", "linha": i + 1, "partes": [conteudo], "sec": secao_atual()}
    fechar()
    return segs, titulos


def extrair(file_sha: str, corpo: str, contadores: Counter, cont_titulos: Counter):
    segs, titulos = segmentar(corpo)
    cont_titulos.update(titulo_normalizado(t) for t in titulos)
    out, vistos = [], {}
    for linha, tipo, orig, sec in segs:
        contadores["segmentos"] += 1
        g = tem_gatilho(orig)
        if sec is None and not g:
            continue
        contadores["candidatos"] += 1
        fonte = "S+I" if (sec is not None and g) else ("S" if sec is not None else "I")
        limpo = limpar(orig)
        n_pal = len(limpo.split())
        if n_pal < MIN_PALAVRAS_TRECHO:
            contadores[f"descartado_curto_{fonte}"] += 1
            if len(limpar(orig, manter_codigo=True).split()) >= MIN_PALAVRAS_TRECHO:
                contadores[f"descartado_curto_so_por_codigo_{fonte}"] += 1
            continue
        if limpo in vistos:
            contadores[f"descartado_dup_na_skill_{fonte}"] += 1
            out[vistos[limpo]]["n_repeticoes_na_skill"] += 1
            continue
        vistos[limpo] = len(out)
        out.append({
            "file_sha": file_sha, "fonte": fonte, "tipo_segmento": tipo,
            "titulo_secao": sec, "linha": linha, "texto_original": orig,
            "texto_limpo": limpo, "texto_limpo_com_codigo": limpar(orig, manter_codigo=True),
            "n_palavras": n_pal, "n_repeticoes_na_skill": 1,
            "eh_introducao": bool(RE_INTRODUCAO.search(orig)),
        })
    for k, r in enumerate(out, start=1):
        r["ordem"] = k
        r["trecho_id"] = f"{file_sha}:{k:04d}"
    return out, len(titulos)


def main():
    args = C.argumentos(__doc__)
    pop = pd.read_parquet(C.DIR_ANALITICO / "populacao_principal.parquet",
                          columns=["file_sha", "owner", "rec_ingles"])
    escopo = pop.loc[pop["rec_ingles"], ["file_sha", "owner"]]
    shas = set(escopo["file_sha"])
    print(f"escopo: {len(shas)} conteúdos (população principal ∩ rec_ingles)")

    linhas, por_skill = [], []
    contadores, cont_titulos = Counter(), Counter()
    pf = pq.ParquetFile(C.DIR_ANALITICO / "conteudos_texto.parquet")
    for lote in pf.iter_batches(batch_size=args.chunk, columns=["file_sha", "corpo"]):
        df = lote.to_pandas()
        df = df[df["file_sha"].isin(shas)]
        for sha, corpo in zip(df["file_sha"], df["corpo"]):
            tr, n_tit = extrair(sha, corpo, contadores, cont_titulos)
            linhas.extend(tr)
            por_skill.append({"file_sha": sha, "n_secoes_guardrail": n_tit})
    assert len(por_skill) == len(shas), (len(por_skill), len(shas))

    cols = ["trecho_id", "file_sha", "ordem", "linha", "fonte", "tipo_segmento", "titulo_secao",
            "texto_original", "texto_limpo", "texto_limpo_com_codigo", "n_palavras",
            "n_repeticoes_na_skill", "eh_introducao"]
    tr = pd.DataFrame(linhas)[cols]
    # repetição entre skills (templates)
    tr = tr.merge(escopo, on="file_sha", how="left", validate="m:1")
    g = tr.groupby("texto_limpo")
    tr["n_skills_mesmo_texto"] = g["file_sha"].transform("nunique").astype("int32")
    tr["n_donos_mesmo_texto"] = g["owner"].transform("nunique").astype("int32")
    tr = tr.drop(columns="owner")
    for c in ["ordem", "linha", "n_palavras", "n_repeticoes_na_skill"]:
        tr[c] = tr[c].astype("int32")
    tr = tr.sort_values(["file_sha", "ordem"]).reset_index(drop=True)
    tr.to_parquet(C.DIR_ANALITICO / "guardrails_trechos.parquet", index=False)

    ps = pd.DataFrame(por_skill)
    cnt = tr.groupby("file_sha").agg(
        n_trechos=("trecho_id", "size"),
        n_S=("fonte", lambda s: int(s.isin(["S", "S+I"]).sum())),
        n_I=("fonte", lambda s: int(s.isin(["I", "S+I"]).sum())),
        n_S_e_I=("fonte", lambda s: int((s == "S+I").sum())),
        n_palavras_trechos=("n_palavras", "sum"),
    ).reset_index()
    ps = ps.merge(cnt, on="file_sha", how="left")
    for c in ["n_trechos", "n_S", "n_I", "n_S_e_I", "n_palavras_trechos"]:
        ps[c] = ps[c].fillna(0).astype("int32")
    ps["n_secoes_guardrail"] = ps["n_secoes_guardrail"].astype("int32")
    ps["tem_guardrail"] = ps["n_trechos"] > 0
    ps = ps[["file_sha", "tem_guardrail", "n_trechos", "n_S", "n_I", "n_S_e_I",
             "n_secoes_guardrail", "n_palavras_trechos"]].sort_values("file_sha")
    ps.to_parquet(C.DIR_ANALITICO / "guardrails_por_skill.parquet", index=False)

    # ---------------------------------------------------------- perfilamento
    pd.Series(contadores).sort_index().rename("n").to_csv(
        C.DIR_INTER / "05g_segmentos_descartados.csv", header=True, encoding="utf-8")
    pd.DataFrame(cont_titulos.most_common(), columns=["titulo_normalizado", "n_secoes"]).to_csv(
        C.DIR_INTER / "05g_titulos_capturados.csv", index=False, encoding="utf-8")
    tmpl = (tr.groupby("texto_limpo")
            .agg(n_skills=("file_sha", "nunique"), n_donos=("n_donos_mesmo_texto", "first"),
                 exemplo=("texto_original", "first"))
            .query("n_skills >= 2").sort_values(["n_donos", "n_skills"], ascending=False))
    tmpl.head(200).to_csv(C.DIR_INTER / "05g_templates_top.csv", encoding="utf-8")

    n_esc = len(ps)
    d = tr["n_palavras"]
    perfil = {
        "escopo_conteudos": n_esc,
        "segmentos_total": contadores["segmentos"],
        "candidatos": contadores["candidatos"],
        "contadores": dict(contadores),
        "trechos": len(tr),
        "trechos_por_fonte": tr["fonte"].value_counts().to_dict(),
        "trechos_por_tipo_segmento": tr["tipo_segmento"].value_counts().to_dict(),
        "skills_com_trecho": int(ps["tem_guardrail"].sum()),
        "pct_skills_com_trecho": round(100 * ps["tem_guardrail"].mean(), 1),
        "skills_com_S": int((ps["n_S"] > 0).sum()),
        "skills_com_I": int((ps["n_I"] > 0).sum()),
        "skills_so_S": int(((ps["n_S"] > 0) & (ps["n_I"] == ps["n_S_e_I"])).sum()),
        "skills_so_I": int(((ps["n_I"] > 0) & (ps["n_S"] == 0)).sum()),
        "skills_com_secao_guardrail": int((ps["n_secoes_guardrail"] > 0).sum()),
        "trechos_por_skill_com_trecho": ps.loc[ps["tem_guardrail"], "n_trechos"]
            .describe(percentiles=[.25, .5, .75, .9, .99]).round(1).to_dict(),
        "n_palavras": d.describe(percentiles=[.05, .25, .5, .75, .95, .99]).round(1).to_dict(),
        "trechos_mais_de_100_palavras": int((d > 100).sum()),
        "trechos_introducao": tr.groupby("fonte")["eh_introducao"].sum().astype(int).to_dict(),
        "trechos_por_fonte_e_tipo": {f"{a}|{b}": int(v) for (a, b), v in
                                     tr.groupby(["fonte", "tipo_segmento"]).size().items()},
        "textos_distintos": int(tr["texto_limpo"].nunique()),
        "trechos_em_texto_repetido_entre_skills": int((tr["n_skills_mesmo_texto"] >= 2).sum()),
        "textos_repetidos_entre_skills": int(len(tmpl)),
        "trechos_em_texto_repetido_entre_donos": int((tr["n_donos_mesmo_texto"] >= 2).sum()),
        "textos_repetidos_entre_donos": int((tmpl["n_donos"] >= 2).sum()),
        "trechos_dup_na_skill_removidos": int(sum(v for k, v in contadores.items()
                                                  if k.startswith("descartado_dup"))),
    }
    C.salvar_json(perfil, C.DIR_INTER / "05g_perfil.json")

    # --------------------------------------------- amostra para checagem de leitura
    rng = np.random.default_rng(C.SEED)
    idx_S = tr.index[tr["fonte"].isin(["S", "S+I"])].to_numpy()
    a_S = rng.choice(idx_S, N_PRECISAO_POR_FONTE, replace=False)
    idx_I = np.setdiff1d(tr.index[tr["fonte"].isin(["I", "S+I"])].to_numpy(), a_S)
    a_I = rng.choice(idx_I, N_PRECISAO_POR_FONTE, replace=False)
    am = pd.concat([tr.loc[a_S].assign(estrato="S"), tr.loc[a_I].assign(estrato="I")])
    am = am[["estrato", "trecho_id", "fonte", "titulo_secao", "texto_original"]]
    am["julgamento"] = ""
    am["observacao"] = ""
    am.to_csv(C.DIR_INTER / "guardrails_precisao_amostra.csv", index=False, encoding="utf-8")

    print({k: perfil[k] for k in ["trechos", "trechos_por_fonte", "skills_com_trecho",
                                  "pct_skills_com_trecho", "skills_com_S", "skills_com_I"]})


if __name__ == "__main__":
    main()
