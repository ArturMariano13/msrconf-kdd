"""Executa a Etapa I e a extração de guardrails (passo 8), em ordem, sobre o banco indicado.

Uso (da raiz do repositório):
  PYTHONIOENCODING=utf-8 python codigo/scripts/executar_etapa1.py [--db CAMINHO] [--de N] [--ate N]

Cada passo grava seu intermediário em data/intermediario/ e pode ser rodado
isoladamente. Tempo na amostra: ~4 min (o passo 4, idioma, domina).
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASSOS = [
    (1, "s01_auditoria.py", True),
    (2, "s02_perfilamento.py", True),
    (3, "s03_conteudos.py", True),
    (4, "s04_atributos_texto.py", True),
    (5, "s05_catalogos.py", True),
    (6, "s06_populacao.py", False),
    (7, "s07_tabelas_auxiliares.py", True),
    (8, "s05_extrair_guardrails.py", False),  # dec. 020/021: trechos de guardrail
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=os.environ.get("GITSKILLS_DB"))
    p.add_argument("--de", type=int, default=1)
    p.add_argument("--ate", type=int, default=8)
    a = p.parse_args()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for n, script, usa_db in PASSOS:
        if not a.de <= n <= a.ate:
            continue
        cmd = [sys.executable, str(AQUI / script)]
        if usa_db and a.db:
            cmd += ["--db", a.db]
        t0 = time.time()
        print(f"\n=== passo {n}: {script}", flush=True)
        subprocess.run(cmd, check=True, env=env, cwd=AQUI)
        print(f"=== passo {n} concluído em {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
