-- Reuso por conteúdo distinto (granularidade: file_sha). Agregação feita no
-- SQLite, sobre TODAS as ocorrências (a amostra tem grupos completos).
-- Não usa texto. Escala para o conjunto completo (índice idx_artifacts_sha).
SELECT a.file_sha,
       COUNT(*)                                   AS n_ocorrencias,
       COUNT(DISTINCT a.repo_full_name)           AS n_repos,
       COUNT(DISTINCT r.owner)                    AS n_donos,
       SUM(a.location_class = 'canonical')        AS n_ocorr_canonical,
       SUM(a.location_class = 'skills-dir')       AS n_ocorr_skills_dir,
       SUM(a.location_class = 'other')            AS n_ocorr_other,
       SUM(a.filename = 'SKILL.md')               AS n_ocorr_filename_exato,
       COUNT(DISTINCT a.filename)                 AS n_variantes_filename,
       MIN(a.discovered_at)                       AS primeira_descoberta,
       MAX(a.discovered_at)                       AS ultima_descoberta,
       MAX(r.stars)                               AS max_stars_entre_repos,
       SUM(COALESCE(r.stars, 0))                  AS soma_stars_entre_repos
FROM artifacts a
JOIN repos r ON r.full_name = a.repo_full_name
GROUP BY a.file_sha;
