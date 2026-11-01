"""Passo 2 — Perfilamento agregado em SQL (não depende do texto).

Executa cada bloco de codigo/sql/02_perfil.sql e grava
data/intermediario/02_perfil_<nome>.csv. O perfilamento do texto
(tamanho, idioma, symlinks) é feito no passo 4, que já lê o texto em lotes.
Uso: python codigo/scripts/s02_perfilamento.py [--db CAMINHO]
"""
import config as C


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    for nome, sql in C.consultas_nomeadas("02_perfil.sql").items():
        df = C.q(con, sql)
        df.to_csv(C.DIR_INTER / f"02_perfil_{nome}.csv", index=False)
        print(f"\n== {nome} ({len(df)} linhas)")
        print(df.head(30).to_string(index=False))


if __name__ == "__main__":
    main()
