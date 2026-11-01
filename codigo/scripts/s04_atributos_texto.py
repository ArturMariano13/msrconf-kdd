"""Passo 4 — Atributos derivados do texto dos representantes (em lotes).

Lê `content` dos representantes em lotes (--chunk), sem carregar o banco
inteiro em memória, e calcula para cada file_sha:
  - indicadores de forma: BOM, linha única, symlink/caminho, fixture de teste;
  - reanálise do front matter (motivo da invalidade, recuperável ou não);
  - corpo sem front matter, texto limpo, contagens (palavras, código, títulos);
  - idioma (langdetect, semente fixa) sobre o texto limpo.

Saídas:
  data/intermediario/04_atributos_texto.parquet   uma linha por file_sha (sem texto)
  data/analitico/conteudos_texto.parquet          file_sha, content, corpo, texto_limpo
Uso: python codigo/scripts/s04_atributos_texto.py [--db CAMINHO] [--chunk N]
"""
from __future__ import annotations

import re
import time

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml
from langdetect import DetectorFactory, LangDetectException, detect_langs

import config as C

DetectorFactory.seed = C.SEED_LANGDETECT

# Front matter: bloco YAML no início, delimitado por linhas '---' (BOM opcional).
RE_FRONT = re.compile(r"\A(﻿)?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(\r?\n|\Z)", re.S)
RE_FRONT_VAZIO = re.compile(r"\A(﻿)?---[ \t]*\r?\n---[ \t]*(\r?\n|\Z)")
RE_NAME = re.compile(r"(?m)^name[ \t]*:[ \t]*['\"]?\S")
RE_DESC = re.compile(r"(?m)^description[ \t]*:[ \t]*(?:[>|][-+]?[ \t]*\r?\n[ \t]+\S|['\"]?[^\s>|'\"])")
RE_FIXTURE = re.compile(r"(?i)(^|/)(tests?|__tests__|spec|fixtures?|testdata|test[-_]?data|mocks?)(/|$)")
RE_CODIGO = re.compile(r"```.*?```", re.S)
RE_CJK = re.compile(r"[぀-ヿ㐀-䶿一-鿿가-힯]")


def limpar(texto: str) -> str:
    """Normalização bag-of-words (mesma regra do trabalho anterior, p/ comparar)."""
    t = RE_CODIGO.sub(" ", texto)
    t = re.sub(r"`[^`]*`", " ", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[^A-Za-zÀ-ÿĀ-￿\s\-]", " ", t)  # mantém letras não latinas (CJK etc.)
    return re.sub(r"\s+", " ", t).strip().lower()


def eh_symlink(content: str) -> bool:
    """Conteúdo de symlink versionado: uma linha só, curta, com cara de caminho.

    Regra: sem quebra de linha interna, até 512 caracteres, e (termina em .md
    ou não tem espaço e contém '/'). Validada a olho nos 39 conteúdos de linha
    única da amostra (dec. 003)."""
    s = content.strip()
    if not s or "\n" in s or len(s) > 512:
        return False
    return s.lower().endswith(".md") or ("/" in s and not re.search(r"\s", s))


def analisar_front(content: str) -> dict:
    m = RE_FRONT.match(content)
    if not m:
        if RE_FRONT_VAZIO.match(content):
            return dict(fm_bloco=True, fm_yaml_ok=False, fm_motivo="bloco_vazio", fm_regex_name=False,
                        fm_regex_description=False, fm_chaves="", corpo=RE_FRONT_VAZIO.sub("", content, 1))
        return dict(fm_bloco=False, fm_yaml_ok=False, fm_motivo="sem_front_matter", fm_regex_name=False,
                    fm_regex_description=False, fm_chaves="", corpo=content)
    bloco = m.group(2)
    corpo = content[m.end():]
    try:
        dados = yaml.safe_load(bloco)
        yaml_ok = isinstance(dados, dict)
        motivo = None if yaml_ok else "yaml_nao_e_mapa"
    except yaml.YAMLError:
        dados, yaml_ok, motivo = None, False, "yaml_invalido"
    chaves = sorted(str(k) for k in dados) if yaml_ok else []
    if yaml_ok:
        nome, desc = dados.get("name"), dados.get("description")
        if not (isinstance(nome, str) and nome.strip()):
            motivo = "sem_name"
        elif not (isinstance(desc, str) and desc.strip()):
            motivo = "sem_description"
    if m.group(1):  # BOM antes do '---'
        motivo = (motivo or "ok") + "+bom"
    return dict(fm_bloco=True, fm_yaml_ok=yaml_ok, fm_motivo=motivo or "ok",
                fm_regex_name=bool(RE_NAME.search(bloco)), fm_regex_description=bool(RE_DESC.search(bloco)),
                fm_chaves=",".join(chaves), corpo=corpo)


RE_KANA = re.compile(r"[぀-ヿ]")
RE_HANGUL = re.compile(r"[가-힯]")


def idioma(texto: str) -> tuple[str, float, str]:
    """Idioma predominante. Devolve (código, probabilidade, método).

    Regra de escrita antes do langdetect (dec. 005): se >= 15% dos caracteres
    não brancos são CJK, decide por escrita (kana -> ja, hangul -> ko, senão
    zh). O langdetect sozinho rotula texto chinês misturado com termos em
    inglês como 'no', 'ca' ou 'vi' (verificado na amostra)."""
    letras = re.sub(r"[\s\-]", "", texto)
    if len(letras) < C.IDIOMA_MIN_CHARS:
        return "indeterminado", float("nan"), "curto"
    n_cjk = len(RE_CJK.findall(letras))
    if n_cjk / len(letras) >= 0.15:
        if len(RE_KANA.findall(letras)) >= 0.05 * n_cjk:
            return "ja", float("nan"), "escrita"
        if len(RE_HANGUL.findall(letras)) >= 0.5 * n_cjk:
            return "ko", float("nan"), "escrita"
        return "zh", float("nan"), "escrita"
    try:
        melhor = detect_langs(texto[: C.IDIOMA_MAX_CHARS])[0]
        lang = "zh" if melhor.lang.startswith("zh") else melhor.lang
        return lang, round(melhor.prob, 4), "langdetect"
    except LangDetectException:
        return "indeterminado", float("nan"), "falha"


def processar(linha) -> tuple[dict, dict]:
    sha, path, name, desc, content = linha
    fm = analisar_front(content)
    corpo = fm.pop("corpo")
    corpo_limpo = limpar(corpo)
    texto = limpar(f"{name or ''}. {desc or ''}. {corpo}")
    blocos_codigo = RE_CODIGO.findall(corpo)
    chars_codigo = sum(len(b) for b in blocos_codigo)
    lang, prob, metodo = idioma(texto)
    linhas = content.splitlines()
    attrs = dict(
        file_sha=sha,
        n_chars_content=len(content),
        n_bytes_content=len(content.encode("utf-8")),
        n_linhas_content=len(linhas),
        tem_bom=content.startswith("﻿"),
        tem_crlf="\r\n" in content,
        linha_unica="\n" not in content.strip(),
        eh_symlink=eh_symlink(content),
        # Só os diretórios ACIMA da pasta da skill (senão 'skills/test/SKILL.md' casaria).
        eh_fixture_teste=bool(RE_FIXTURE.search(path.rsplit("/", 2)[0] if path.count("/") >= 2 else "")),
        **fm,
        n_chars_corpo=len(corpo),
        n_palavras_corpo=len(corpo_limpo.split()),
        n_palavras_texto=len(texto.split()),
        n_blocos_codigo=len(blocos_codigo),
        frac_chars_codigo=round(chars_codigo / len(corpo), 4) if corpo else 0.0,
        n_titulos=sum(1 for l in corpo.splitlines() if re.match(r"\s{0,3}#{1,6}\s", l)),
        n_itens_lista=sum(1 for l in corpo.splitlines() if re.match(r"\s*([-*+]|\d+[.)])\s", l)),
        n_links=len(re.findall(r"https?://", corpo)),
        frac_cjk=round(len(RE_CJK.findall(texto)) / max(1, len(texto)), 4),
        idioma=lang,
        idioma_prob=prob,
        idioma_metodo=metodo,
    )
    txt = dict(file_sha=sha, content=content, corpo=corpo, texto_limpo=texto)
    return attrs, txt


ESQUEMA_TEXTO = pa.schema([("file_sha", pa.string()), ("content", pa.string()),
                           ("corpo", pa.string()), ("texto_limpo", pa.string())])


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    cur = con.execute("SELECT file_sha, path, name, description, content FROM artifacts "
                      "WHERE dedup_primary = 1 ORDER BY file_sha")
    destino_txt = C.DIR_ANALITICO / "conteudos_texto.parquet"
    escritor = pq.ParquetWriter(destino_txt, ESQUEMA_TEXTO, compression="zstd")
    atributos, n, t0 = [], 0, time.time()
    try:
        while True:
            lote = cur.fetchmany(args.chunk)
            if not lote:
                break
            textos = []
            for linha in lote:
                a, t = processar(linha)
                atributos.append(a)
                textos.append(t)
            escritor.write_table(pa.Table.from_pylist(textos, schema=ESQUEMA_TEXTO))
            n += len(lote)
            print(f"{n:,} representantes processados ({time.time() - t0:.0f}s)", flush=True)
    finally:
        escritor.close()
    df = pd.DataFrame(atributos)
    df.to_parquet(C.DIR_INTER / "04_atributos_texto.parquet", index=False)
    print(df["idioma"].value_counts().head(15))
    print(df["fm_motivo"].value_counts())
    print("symlinks:", df.eh_symlink.sum(), "| fixtures:", df.eh_fixture_teste.sum())


if __name__ == "__main__":
    main()
