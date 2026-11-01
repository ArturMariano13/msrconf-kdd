-- Métricas por repositório para sinalizar catálogos (granularidade: repositório).
-- n_conteudos_compartilhados: conteúdos do repo que também aparecem em repo de
-- OUTRO dono (sinal de replicação, sem direção: não diz quem copiou de quem).
WITH donos_por_sha AS (
    SELECT a.file_sha, COUNT(DISTINCT r.owner) AS n_donos
    FROM artifacts a JOIN repos r ON r.full_name = a.repo_full_name
    GROUP BY a.file_sha
)
SELECT a.repo_full_name,
       r.owner,
       COUNT(*)                                                   AS n_ocorrencias,
       COUNT(DISTINCT a.file_sha)                                 AS n_conteudos,
       SUM(a.dedup_primary = 1)                                   AS n_representantes,
       COUNT(DISTINCT CASE WHEN d.n_donos >= 2 THEN a.file_sha END) AS n_conteudos_compartilhados,
       SUM(a.location_class = 'canonical')                        AS n_ocorr_canonical,
       SUM(a.location_class = 'skills-dir')                       AS n_ocorr_skills_dir,
       SUM(a.location_class = 'other')                            AS n_ocorr_other,
       r.stars, r.forks, r.language, r.license, r.description, r.created_at, r.pushed_at
FROM artifacts a
JOIN repos r ON r.full_name = a.repo_full_name
JOIN donos_por_sha d ON d.file_sha = a.file_sha
GROUP BY a.repo_full_name;
