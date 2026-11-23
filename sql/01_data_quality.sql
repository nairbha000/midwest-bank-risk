-- 01: Data quality checks before any analysis.
-- One row per check; every "issues" value should be 0 except the ones noted.
SELECT 'duplicate bank-quarters' AS check_name, COUNT(*) - COUNT(DISTINCT id) AS issues FROM fin
UNION ALL
SELECT 'zero or missing assets', COUNT(*) FILTER (WHERE asset IS NULL OR asset <= 0) FROM fin
UNION ALL
SELECT 'missing NIM or ROA', COUNT(*) FILTER (WHERE nimy IS NULL OR roa IS NULL) FROM fin
UNION ALL
SELECT 'domestic deposits > total deposits', COUNT(*) FILTER (WHERE depdom > dep) FROM fin
UNION ALL
SELECT 'equity > assets', COUNT(*) FILTER (WHERE eq > asset) FROM fin
UNION ALL
-- Expected to be nonzero: banks that merged or closed stop reporting.
SELECT 'banks missing the latest quarter (exits)',
       COUNT(DISTINCT cert) - COUNT(DISTINCT cert) FILTER (WHERE repdte = (SELECT MAX(repdte) FROM fin))
FROM fin
UNION ALL
-- Expected small: a few banks are listed under another state in the institutions file;
-- the panel labels them by FDIC cert number instead.
SELECT 'financial rows with no matching bank name',
       COUNT(*) FILTER (WHERE i.cert IS NULL)
FROM fin f LEFT JOIN inst i USING (cert);
