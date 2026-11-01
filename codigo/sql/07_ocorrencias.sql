-- Tabela auxiliar de ocorrências (granularidade: ocorrência = repo + caminho).
-- Serve a cruzamentos por repositório/dono; NÃO é unidade de análise.
SELECT a.file_sha, a.repo_full_name, r.owner, a.path, a.filename, a.location_class,
       a.dedup_primary, a.discovered_at
FROM artifacts a
JOIN repos r ON r.full_name = a.repo_full_name;
