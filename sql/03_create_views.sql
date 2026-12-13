DROP VIEW IF EXISTS v_living_standard CASCADE;
DROP VIEW IF EXISTS v_healthcare CASCADE;
DROP VIEW IF EXISTS v_prices CASCADE;
DROP VIEW IF EXISTS v_education CASCADE;

-- 1. View для уровня жизни
CREATE OR REPLACE VIEW v_living_standard AS
SELECT 
    di.category AS "Категория",
    di.name AS "Показатель",
    dy.year_value AS "Год",
    f.value_numeric AS "Значение",
    di.unit AS "Ед_изм"
FROM fact_living_standard f
JOIN dim_indicator di ON f.indicator_id = di.indicator_id
JOIN dim_year dy ON f.year_id = dy.year_id;

-- 2. View для здравоохранения
CREATE OR REPLACE VIEW v_healthcare AS
SELECT 
    di.category AS "Категория",
    di.name AS "Показатель",
    dy.year_value AS "Год",
    dc.name AS "Болезнь",
    f.value_numeric AS "Значение"
FROM fact_healthcare f
JOIN dim_indicator di ON f.indicator_id = di.indicator_id
JOIN dim_year dy ON f.year_id = dy.year_id
LEFT JOIN dim_disease_class dc ON f.disease_id = dc.disease_id;

-- 3. View для цен (с месяцами и категориями ИПЦ)
CREATE OR REPLACE VIEW v_prices AS
SELECT 
    di.category AS "Категория",
    di.name AS "Показатель",
    dy.year_value AS "Год",
    dm.month_name AS "Месяц",
    dcc.name AS "Категория_ИПЦ",
    f.value_numeric AS "Значение"
FROM fact_prices f
JOIN dim_indicator di ON f.indicator_id = di.indicator_id
JOIN dim_year dy ON f.year_id = dy.year_id
LEFT JOIN dim_month dm ON f.month_id = dm.month_id
LEFT JOIN dim_cpi_category dcc ON f.category_id = dcc.category_id;

-- 4. View для образования и спорта
CREATE OR REPLACE VIEW v_education AS
SELECT 
    di.category AS "Категория",
    di.name AS "Показатель",
    dy.year_value AS "Год",
    f.value_numeric AS "Значение"
FROM fact_education_sport f
JOIN dim_indicator di ON f.indicator_id = di.indicator_id
JOIN dim_year dy ON f.year_id = dy.year_id;
