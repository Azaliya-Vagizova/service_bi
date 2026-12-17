-- 1. Общее количество строк в каждой витрине
SELECT 'fact_living_standard' AS table_name, COUNT(*) AS total_rows FROM fact_living_standard
UNION ALL
SELECT 'fact_healthcare', COUNT(*) FROM fact_healthcare
UNION ALL
SELECT 'fact_prices', COUNT(*) FROM fact_prices
UNION ALL
SELECT 'fact_education_sport', COUNT(*) FROM fact_education_sport;

-- 2. Детализация по fact_living_standard
SELECT
    i.name AS indicator,
    MIN(y.year_value) AS min_year,
    MAX(y.year_value) AS max_year,
    COUNT(*) AS cnt
FROM fact_living_standard f
JOIN dim_indicator i ON i.indicator_id = f.indicator_id
JOIN dim_year y ON y.year_id = f.year_id
GROUP BY i.name
ORDER BY i.name;

-- 3. Детализация по fact_healthcare
SELECT
    i.name AS indicator,
    MIN(y.year_value) AS min_year,
    MAX(y.year_value) AS max_year,
    COUNT(*) AS cnt,
    COUNT(f.disease_id) AS with_disease
FROM fact_healthcare f
JOIN dim_indicator i ON i.indicator_id = f.indicator_id
JOIN dim_year y ON y.year_id = f.year_id
GROUP BY i.name
ORDER BY i.name;

-- 4. Детализация по fact_prices
SELECT
    i.name AS indicator,
    MIN(y.year_value) AS min_year,
    MAX(y.year_value) AS max_year,
    COUNT(*) AS cnt,
    COUNT(f.category_id) AS with_category
FROM fact_prices f
JOIN dim_indicator i ON i.indicator_id = f.indicator_id
JOIN dim_year y ON y.year_id = f.year_id
GROUP BY i.name
ORDER BY i.name;

-- 5. Детализация по fact_education_sport
SELECT
    i.name AS indicator,
    MIN(y.year_value) AS min_year,
    MAX(y.year_value) AS max_year,
    COUNT(*) AS cnt
FROM fact_education_sport f
JOIN dim_indicator i ON i.indicator_id = f.indicator_id
JOIN dim_year y ON y.year_id = f.year_id
GROUP BY i.name
ORDER BY i.name;

-- 6. Проверка категорий ИПЦ
SELECT
    c.name AS category,
    COUNT(*) AS cnt
FROM fact_prices f
JOIN dim_cpi_category c ON c.category_id = f.category_id
WHERE f.indicator_id = (SELECT indicator_id FROM dim_indicator WHERE code = 'CPI_TOTAL')
GROUP BY c.name
ORDER BY c.name;

-- 7. Проверка заболеваемости по классам
SELECT
    d.name AS disease,
    COUNT(*) AS cnt
FROM fact_healthcare f
JOIN dim_disease_class d ON d.disease_id = f.disease_id
GROUP BY d.name
ORDER BY d.name;

-- 8. Проверка пустых значений
SELECT
    'living_standard' AS table_name, COUNT(*) AS null_values
FROM fact_living_standard WHERE value_numeric IS NULL
UNION ALL
SELECT 'healthcare', COUNT(*) FROM fact_healthcare WHERE value_numeric IS NULL
UNION ALL
SELECT 'prices', COUNT(*) FROM fact_prices WHERE value_numeric IS NULL
UNION ALL
SELECT 'education_sport', COUNT(*) FROM fact_education_sport WHERE value_numeric IS NULL;
