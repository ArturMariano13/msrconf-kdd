"""Passo 1 — Auditoria do banco: esquema, contagens, invariantes e hash.

Saídas (data/intermediario/):
  01_esquema.csv          tabela, coluna, tipo declarado, PK, nulos, cardinalidade
  01_invariantes.csv      verificação, valor obtido, esperado, situação
  01_hash_por_grupo.csv   verificação do hash git-blob do conteúdo, por grupo
  01_auditoria.json       resumo
Uso: python codigo/scripts/s01_auditoria.py [--db CAMINHO]
"""
from __future__ import annotations

import hashlib
from collections import Counter

import pandas as pd

import config as C

# Esperado: valor numérico, ou None quando a verificação é apenas descritiva.
# "doc" = invariante declarado pelos organizadores/protocolo; "estrutural" = checagem nossa.
ESPERADO = {
    "ocorrencias": ("doc", "ocorrencias"),
    "conteudos_distintos": ("doc", "conteudos"),
    "repositorios_em_artifacts": ("doc", "repositorios"),
    "repositorios_em_repos": ("doc", "repositorios"),
    "file_sha_nulo": ("estrutural", 0),
    "file_sha_formato_invalido": ("estrutural", 0),
    "dedup_primary_nulo": ("estrutural", 0),
    "grupos_sem_exatamente_um_representante": ("doc", 0),
    "representantes_sem_texto": ("doc", 0),
    "nao_representantes_com_texto": ("doc", 0),
    "nao_representantes_com_frontmatter_avaliado": ("doc", 0),
    "nao_representantes_com_composicao": ("doc", 0),
    "nao_representantes_com_historico": ("doc", 0),
    "representantes_sem_composicao": ("estrutural", 0),
    "duplicatas_repo_path": ("doc", 0),
    "duplicatas_repo_path_sem_caixa": ("estrutural", 0),
    "path_nao_termina_em_filename": ("estrutural", 0),
    "filename_nao_e_skill_md": ("estrutural", 0),
    "ocorrencias_sem_repo": ("doc", 0),
    "repos_sem_ocorrencia": ("estrutural", 0),
    "owner_diferente_do_prefixo": ("estrutural", 0),
    "repos_sem_metadados": ("estrutural", 0),
    "repos_fork": ("descritivo", None),
    "siblings_orfaos": ("doc", 0),
    "siblings_de_nao_representante": ("doc", 0),
    "sibling_count_diverge_da_tabela": ("estrutural", 0),
    "sibling_count_diverge_dos_arquivos": ("estrutural", 0),
    "sibling_bytes_diverge_dos_arquivos": ("estrutural", 0),
    "nao_representante_com_texto_descoberto_antes_do_representante": ("descritivo", None),
    "body_chars_maior_que_content": ("estrutural", 0),
    "frontmatter_valido_sem_name_ou_description": ("estrutural", 0),
    "frontmatter_invalido_com_name_e_description": ("descritivo", None),
    "historico_inconsistente": ("estrutural", 0),
    "historico_anterior_especificacao": ("descritivo", None),
    "discovered_fora_das_execucoes": ("estrutural", 0),
    "representante_nao_e_o_mais_antigo": ("descritivo", None),
    "content_sha_ok_valores_fora_de_1": ("descritivo", None),
    "max_file_sha": ("descritivo", None),
}


def esquema(con) -> pd.DataFrame:
    linhas = []
    tabelas = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    for t in tabelas:
        total = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for cid, nome, tipo, notnull, default, pk in con.execute(f"PRAGMA table_info({t})"):
            nulos, distintos = con.execute(
                f"SELECT SUM({nome} IS NULL), COUNT(DISTINCT {nome}) FROM {t}").fetchone()
            linhas.append(dict(tabela=t, linhas=total, coluna=nome, tipo=tipo, pk=pk,
                               not_null=notnull, default=default, nulos=nulos or 0,
                               distintos=distintos))
    return pd.DataFrame(linhas)


def verificar_hash(con, chunk: int) -> tuple[pd.DataFrame, list[dict]]:
    """Recalcula o SHA-1 git-blob ('blob <n>\\0' + bytes UTF-8) de todo texto
    presente e compara com file_sha. Streaming em lotes, escala para o completo."""
    cont = Counter()
    exemplos = []
    cur = con.execute("SELECT file_sha, dedup_primary, content_sha_ok, content "
                      "FROM artifacts WHERE content IS NOT NULL")
    while True:
        lote = cur.fetchmany(chunk)
        if not lote:
            break
        for sha, prim, ok, texto in lote:
            b = texto.encode("utf-8")
            calc = hashlib.sha1(b"blob %d\x00" % len(b) + b).hexdigest()
            confere = calc == sha
            cont[(prim, ok, confere)] += 1
            if not confere and len(exemplos) < 20:
                exemplos.append({"file_sha": sha, "calculado": calc})
    df = pd.DataFrame([dict(dedup_primary=k[0], content_sha_ok=k[1], hash_confere=k[2], linhas=v)
                       for k, v in sorted(cont.items(), key=str)])
    return df, exemplos


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    fr = C.fracao_amostral(con)
    publicado = C.PUBLICADO_AMOSTRA if fr < 1 else C.PUBLICADO_COMPLETO

    esq = esquema(con)
    esq.to_csv(C.DIR_INTER / "01_esquema.csv", index=False)

    linhas = []
    for nome, sql in C.consultas_nomeadas("01_invariantes.sql").items():
        valor = con.execute(sql).fetchone()[0]
        origem, esp = ESPERADO.get(nome, ("descritivo", None))
        if origem == "doc" and isinstance(esp, str):
            esp = publicado[esp]
        if esp is None:
            sit = "descritivo"
        else:
            sit = "ok" if valor == esp else "FALHOU"
        linhas.append(dict(verificacao=nome, origem=origem, valor=valor, esperado=esp, situacao=sit))
    inv = pd.DataFrame(linhas)
    inv.to_csv(C.DIR_INTER / "01_invariantes.csv", index=False)

    hashes, exemplos = verificar_hash(con, args.chunk)
    hashes.to_csv(C.DIR_INTER / "01_hash_por_grupo.csv", index=False)

    # Tabelas complementares para o relatório
    C.q(con, "SELECT * FROM mining_runs").to_csv(C.DIR_INTER / "01_mining_runs.csv", index=False)
    C.q(con, """SELECT repo_full_name, path, file_sha, dedup_primary, content_sha_ok, frontmatter_valid,
                       composition_fetched, history_fetched
                FROM artifacts WHERE dedup_primary = 0
                  AND (content IS NOT NULL OR frontmatter_valid IS NOT NULL OR composition_fetched = 1)
             """).to_csv(C.DIR_INTER / "01_nao_representantes_com_campos.csv", index=False)
    C.q(con, """SELECT a.repo_full_name, a.path, a.file_sha, a.dedup_primary FROM artifacts a
                JOIN (SELECT lower(repo_full_name) r, lower(path) p FROM artifacts
                      GROUP BY 1, 2 HAVING COUNT(*) > 1) d
                  ON lower(a.repo_full_name) = d.r AND lower(a.path) = d.p
             """).to_csv(C.DIR_INTER / "01_duplicatas_sem_caixa.csv", index=False)
    # sibling_count do representante x entradas na tabela artifact_siblings
    # (agregação + LEFT JOIN; evita subconsulta correlacionada sobre tabela derivada).
    C.q(con, """WITH n AS (SELECT repo_full_name, artifact_path AS path, COUNT(*) AS n_todas,
                                  SUM(entry_type = 'file') AS n_arquivos
                           FROM artifact_siblings GROUP BY 1, 2)
                SELECT a.composition_truncated,
                       SUM(a.sibling_count = COALESCE(n.n_todas, 0)) AS igual_todas_entradas,
                       SUM(a.sibling_count = COALESCE(n.n_arquivos, 0)) AS igual_so_arquivos,
                       SUM(a.sibling_count < COALESCE(n.n_todas, 0)) AS menor_que_todas_entradas,
                       COUNT(*) AS total
                FROM artifacts a LEFT JOIN n ON n.repo_full_name = a.repo_full_name AND n.path = a.path
                WHERE a.dedup_primary = 1 AND a.sibling_count IS NOT NULL
                GROUP BY 1""").to_csv(C.DIR_INTER / "01_sibling_count_vs_tabela.csv", index=False)

    resumo = dict(
        banco=str(args.db), fracao_amostral=fr,
        tabelas=esq.groupby("tabela")["linhas"].first().to_dict(),
        invariantes_falhos=inv.loc[inv.situacao == "FALHOU", ["verificacao", "valor", "esperado"]]
            .to_dict("records"),
        hash_textos_verificados=int(hashes.linhas.sum()),
        hash_divergentes=int(hashes.loc[~hashes.hash_confere, "linhas"].sum()),
        hash_exemplos_divergentes=exemplos,
    )
    C.salvar_json(resumo, C.DIR_INTER / "01_auditoria.json")
    print(inv.to_string(index=False))
    print(hashes.to_string(index=False))


if __name__ == "__main__":
    main()
