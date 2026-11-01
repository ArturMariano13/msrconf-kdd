-- Reuso por conteúdo descontando repositórios-catálogo e massivos (granularidade: file_sha).
-- Requer a tabela temporária temp.repos_sinalizados(repo_full_name, catalogo, massivo)
-- criada por s05_catalogos.py (tabela TEMP: o banco é aberto em mode=ro e não é alterado).
SELECT a.file_sha,
       SUM(COALESCE(s.catalogo, 0) = 1)                                         AS n_ocorr_em_catalogo,
       SUM(COALESCE(s.catalogo, 0) = 0)                                         AS n_ocorr_fora_catalogo,
       COUNT(DISTINCT CASE WHEN COALESCE(s.catalogo, 0) = 0 THEN a.repo_full_name END) AS n_repos_fora_catalogo,
       COUNT(DISTINCT CASE WHEN COALESCE(s.catalogo, 0) = 0 THEN r.owner END)          AS n_donos_fora_catalogo,
       COUNT(DISTINCT CASE WHEN COALESCE(s.catalogo, 0) = 1 THEN a.repo_full_name END) AS n_catalogos,
       SUM(COALESCE(s.catalogo, 0) = 0 AND COALESCE(s.massivo, 0) = 0)          AS n_ocorr_fora_catalogo_e_massivo
FROM artifacts a
JOIN repos r ON r.full_name = a.repo_full_name
LEFT JOIN temp.repos_sinalizados s ON s.repo_full_name = a.repo_full_name
GROUP BY a.file_sha;
