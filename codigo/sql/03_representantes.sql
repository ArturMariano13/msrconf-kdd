-- Campos do representante de cada conteúdo (dedup_primary = 1) e metadados do
-- seu repositório. Granularidade: file_sha. Sem o texto (lido em lotes no passo 4).
SELECT a.file_sha,
       a.repo_full_name, a.path, a.filename, a.location_class,
       a.discovered_at, a.frontmatter_valid, a.name, a.description, a.body_chars,
       a.content_sha_ok, a.composition_fetched, a.composition_truncated,
       a.sibling_count, a.sibling_bytes, a.has_scripts, a.has_references,
       a.history_fetched, a.first_commit_at, a.last_commit_at, a.commit_count,
       a.first_commit_author_type, a.last_commit_author_type,
       r.owner, r.stars, r.forks, r.language AS repo_language, r.license AS repo_license,
       r.description AS repo_description, r.created_at AS repo_created_at, r.pushed_at AS repo_pushed_at
FROM artifacts a
JOIN repos r ON r.full_name = a.repo_full_name
WHERE a.dedup_primary = 1;
