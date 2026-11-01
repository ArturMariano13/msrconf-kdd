-- Arquivos empacotados junto ao REPRESENTANTE de cada conteúdo
-- (granularidade: entrada da pasta da skill, chaveada por file_sha).
-- As 13 entradas ligadas a não representantes ficam de fora (ver auditoria).
-- O texto dos arquivos não é copiado (131 MB); só seu tamanho.
SELECT a.file_sha, s.entry_name, s.entry_type, s.entry_size, s.entry_sha,
       s.content_fetched, s.content IS NOT NULL AS tem_texto, length(s.content) AS n_chars_texto
FROM artifact_siblings s
JOIN artifacts a ON a.repo_full_name = s.repo_full_name AND a.path = s.artifact_path
WHERE a.dedup_primary = 1;
