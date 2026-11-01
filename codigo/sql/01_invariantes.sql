-- Invariantes declarados e verificações estruturais do banco GitSkills.
-- Cada bloco devolve uma única linha com a coluna `valor`.
-- O valor esperado de cada verificação está em codigo/scripts/s01_auditoria.py.
-- Somente leitura.

-- name: ocorrencias
SELECT COUNT(*) AS valor FROM artifacts;

-- name: conteudos_distintos
SELECT COUNT(DISTINCT file_sha) AS valor FROM artifacts;

-- name: repositorios_em_artifacts
SELECT COUNT(DISTINCT repo_full_name) AS valor FROM artifacts;

-- name: repositorios_em_repos
SELECT COUNT(*) AS valor FROM repos;

-- name: file_sha_nulo
SELECT COUNT(*) AS valor FROM artifacts WHERE file_sha IS NULL OR file_sha = '';

-- name: file_sha_formato_invalido
SELECT COUNT(*) AS valor FROM artifacts
WHERE length(file_sha) <> 40 OR lower(file_sha) GLOB '*[^0-9a-f]*';

-- name: dedup_primary_nulo
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary IS NULL;

-- name: grupos_sem_exatamente_um_representante
SELECT COUNT(*) AS valor FROM (
  SELECT file_sha FROM artifacts GROUP BY file_sha HAVING SUM(dedup_primary = 1) <> 1);

-- name: representantes_sem_texto
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 1 AND content IS NULL;

-- name: nao_representantes_com_texto
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 0 AND content IS NOT NULL;

-- name: nao_representantes_com_frontmatter_avaliado
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 0 AND frontmatter_valid IS NOT NULL;

-- name: nao_representantes_com_composicao
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 0 AND composition_fetched = 1;

-- name: nao_representantes_com_historico
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 0 AND history_fetched = 1;

-- name: representantes_sem_composicao
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 1 AND COALESCE(composition_fetched, 0) = 0;

-- name: duplicatas_repo_path
SELECT COUNT(*) AS valor FROM (
  SELECT repo_full_name, path FROM artifacts GROUP BY 1, 2 HAVING COUNT(*) > 1);

-- name: duplicatas_repo_path_sem_caixa
SELECT COUNT(*) AS valor FROM (
  SELECT lower(repo_full_name), lower(path) FROM artifacts GROUP BY 1, 2 HAVING COUNT(*) > 1);

-- name: path_nao_termina_em_filename
SELECT COUNT(*) AS valor FROM artifacts WHERE path NOT LIKE '%' || filename;

-- name: filename_nao_e_skill_md
SELECT COUNT(*) AS valor FROM artifacts WHERE lower(filename) <> 'skill.md';

-- name: ocorrencias_sem_repo
SELECT COUNT(*) AS valor FROM artifacts a
LEFT JOIN repos r ON r.full_name = a.repo_full_name WHERE r.full_name IS NULL;

-- name: repos_sem_ocorrencia
SELECT COUNT(*) AS valor FROM repos r
WHERE NOT EXISTS (SELECT 1 FROM artifacts a WHERE a.repo_full_name = r.full_name);

-- name: owner_diferente_do_prefixo
SELECT COUNT(*) AS valor FROM repos
WHERE owner IS NULL OR owner <> substr(full_name, 1, instr(full_name, '/') - 1);

-- name: repos_sem_metadados
SELECT COUNT(*) AS valor FROM repos WHERE COALESCE(metadata_fetched, 0) = 0;

-- name: repos_fork
SELECT COUNT(*) AS valor FROM repos WHERE is_fork = 1;

-- name: siblings_orfaos
SELECT COUNT(*) AS valor FROM artifact_siblings s
LEFT JOIN artifacts a ON a.repo_full_name = s.repo_full_name AND a.path = s.artifact_path
WHERE a.path IS NULL;

-- name: siblings_de_nao_representante
SELECT COUNT(*) AS valor FROM artifact_siblings s
JOIN artifacts a ON a.repo_full_name = s.repo_full_name AND a.path = s.artifact_path
WHERE a.dedup_primary = 0;

-- name: sibling_count_diverge_da_tabela
SELECT COUNT(*) AS valor FROM artifacts a
WHERE a.dedup_primary = 1 AND a.sibling_count IS NOT NULL
  AND a.sibling_count <> (SELECT COUNT(*) FROM artifact_siblings s
                          WHERE s.repo_full_name = a.repo_full_name AND s.artifact_path = a.path);

-- name: sibling_count_diverge_dos_arquivos
-- sibling_count conta só entradas do tipo 'file' (a tabela também lista 'dir').
SELECT COUNT(*) AS valor FROM artifacts a
WHERE a.dedup_primary = 1 AND a.sibling_count IS NOT NULL
  AND a.sibling_count <> (SELECT COUNT(*) FROM artifact_siblings s
                          WHERE s.repo_full_name = a.repo_full_name AND s.artifact_path = a.path
                            AND s.entry_type = 'file');

-- name: sibling_bytes_diverge_dos_arquivos
SELECT COUNT(*) AS valor FROM artifacts a
WHERE a.dedup_primary = 1 AND a.sibling_bytes IS NOT NULL
  AND a.sibling_bytes <> (SELECT COALESCE(SUM(entry_size), 0) FROM artifact_siblings s
                          WHERE s.repo_full_name = a.repo_full_name AND s.artifact_path = a.path
                            AND s.entry_type = 'file');

-- name: nao_representante_com_texto_descoberto_antes_do_representante
SELECT COUNT(*) AS valor FROM artifacts n
JOIN artifacts p ON p.file_sha = n.file_sha AND p.dedup_primary = 1
WHERE n.dedup_primary = 0 AND n.content IS NOT NULL AND n.discovered_at < p.discovered_at;

-- name: body_chars_maior_que_content
SELECT COUNT(*) AS valor FROM artifacts WHERE dedup_primary = 1 AND body_chars > length(content);

-- name: frontmatter_valido_sem_name_ou_description
SELECT COUNT(*) AS valor FROM artifacts
WHERE dedup_primary = 1 AND frontmatter_valid = 1
  AND (name IS NULL OR name = '' OR description IS NULL OR description = '');

-- name: frontmatter_invalido_com_name_e_description
SELECT COUNT(*) AS valor FROM artifacts
WHERE dedup_primary = 1 AND frontmatter_valid = 0
  AND name IS NOT NULL AND name <> '' AND description IS NOT NULL AND description <> '';

-- name: historico_inconsistente
SELECT COUNT(*) AS valor FROM artifacts
WHERE history_fetched = 1
  AND (first_commit_at IS NULL OR last_commit_at IS NULL OR first_commit_at > last_commit_at
       OR commit_count IS NULL OR commit_count < 1);

-- name: historico_anterior_especificacao
SELECT COUNT(*) AS valor FROM artifacts WHERE history_fetched = 1 AND first_commit_at < '2025-10-01';

-- name: discovered_fora_das_execucoes
SELECT COUNT(*) AS valor FROM artifacts a
WHERE NOT EXISTS (SELECT 1 FROM mining_runs m
                  WHERE a.discovered_at >= m.started_at
                    AND a.discovered_at <= COALESCE(m.finished_at, '9999'));

-- name: representante_nao_e_o_mais_antigo
SELECT COUNT(*) AS valor FROM artifacts a
JOIN (SELECT file_sha, MIN(discovered_at) AS d FROM artifacts GROUP BY file_sha) m USING (file_sha)
WHERE a.dedup_primary = 1 AND a.discovered_at <> m.d;

-- name: content_sha_ok_valores_fora_de_1
SELECT COUNT(*) AS valor FROM artifacts WHERE content IS NOT NULL AND COALESCE(content_sha_ok, -1) <> 1;

-- name: max_file_sha
SELECT MAX(file_sha) AS valor FROM artifacts;
