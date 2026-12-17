TRUNCATE TABLE fact_living_standard, fact_healthcare, fact_prices, fact_education_sport RESTART IDENTITY CASCADE;


-- 1.1. Денежные доходы (INCOME_TOTAL)
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'INCOME_TOTAL'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%inc_6%'
  AND s.indicator_name LIKE '%Денежные доходы%'
  AND s.indicator_name NOT LIKE '%на душу%'
  AND s.indicator_name NOT LIKE '%в %'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL;

-- 1.2. Среднедушевые доходы (INCOME_PER_CAPITA) - только годовые значения
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'INCOME_PER_CAPITA'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%inc_3%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) > 1000;

-- 1.3. Бедность (POVERTY)
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id
     FROM dim_indicator
     WHERE code = 'POVERTY'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y
    ON y.year_value = CAST(
        SUBSTRING(s.indicator_name FROM '(20[12][0-9])')
        AS INTEGER
    )
WHERE s.file_name LIKE '%inc_14%'
  AND s.indicator_name ~ '20[12][0-9]'
  AND s.value_raw ~ '^[0-9]+(\.[0-9]+)?$';

-- 1.4. Пенсии (PENSION_AVG)
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'PENSION_AVG'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%inc_8%' OR s.file_name LIKE '%inc_15%' OR s.file_name LIKE '%inc_16%')
  AND s.indicator_name LIKE '%Средний размер%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) > 1000;

-- 1.5. Пособие на ребенка (CHILD_BENEFIT)
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'CHILD_BENEFIT'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%inc_9%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL;

-- 1.6. Прожиточный минимум (MIN_WAGE)
INSERT INTO fact_living_standard (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'MIN_WAGE'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%inc_12%' OR s.file_name LIKE '%inc_20%')
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL;


-- 2.1. Врачи (DOCTORS)
INSERT INTO fact_healthcare (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'DOCTORS'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%health_6%' OR s.file_name LIKE '%health_21%' OR s.file_name LIKE '%health_22%' OR s.file_name LIKE '%health_27%')
  AND s.indicator_name LIKE '%Численность врачей%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) > 1000;

-- 2.2. Медсестры (NURSES)
INSERT INTO fact_healthcare (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'NURSES'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%health_6%' OR s.file_name LIKE '%health_21%' OR s.file_name LIKE '%health_22%' OR s.file_name LIKE '%health_27%')
  AND s.indicator_name LIKE '%среднего медицинского%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) > 1000;

-- 2.3. Больничные койки (HOSPITAL_BEDS)
INSERT INTO fact_healthcare (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'HOSPITAL_BEDS'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%health_8%'
  AND s.indicator_name = 'Число больничных коек'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) > 1000; -- отсекаем "на 10 000" (там меньше 100)

-- 2.4. Медорганизации (MED_ORGS)
INSERT INTO fact_healthcare (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'MED_ORGS'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%health_4%' OR s.file_name LIKE '%health_19%')
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND CAST(s.value_raw AS NUMERIC) < 1000;

-- 2.5. Заболеваемость (MORBIDITY)
INSERT INTO fact_healthcare (indicator_id, year_id, disease_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'MORBIDITY'),
    y.year_id,
    CASE
        WHEN LOWER(s.indicator_name) LIKE '%инфекционные%' THEN 1
        WHEN LOWER(s.indicator_name) LIKE '%новообразования%' THEN 2
        WHEN LOWER(s.indicator_name) LIKE '%болезни крови%' THEN 3
        WHEN LOWER(s.indicator_name) LIKE '%эндокринной%' THEN 4
        WHEN LOWER(s.indicator_name) LIKE '%нервной%' THEN 5
        WHEN LOWER(s.indicator_name) LIKE '%глаза%' THEN 6
        WHEN LOWER(s.indicator_name) LIKE '%уха%' THEN 7
        WHEN LOWER(s.indicator_name) LIKE '%кровообращения%' THEN 8
        WHEN LOWER(s.indicator_name) LIKE '%дыхания%' THEN 9
        WHEN LOWER(s.indicator_name) LIKE '%пищеварения%' THEN 10
        WHEN LOWER(s.indicator_name) LIKE '%кожи%' THEN 11
        WHEN LOWER(s.indicator_name) LIKE '%костно-мышечной%' THEN 12
        WHEN LOWER(s.indicator_name) LIKE '%мочеполовой%' THEN 13
        WHEN LOWER(s.indicator_name) LIKE '%беременность%' THEN 14
        WHEN LOWER(s.indicator_name) LIKE '%аномалии%' THEN 15
        WHEN LOWER(s.indicator_name) LIKE '%травмы%' THEN 16
    END AS disease_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE (s.file_name LIKE '%health_3%' OR s.file_name LIKE '%health_20%' OR s.file_name LIKE '%health_28%')
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.indicator_name IS NOT NULL
  AND s.indicator_name NOT LIKE '%Всего%'
  AND s.indicator_name NOT LIKE '%на 100%'
  AND (LOWER(s.indicator_name) LIKE '%инфекционные%' OR LOWER(s.indicator_name) LIKE '%новообразования%'
       OR LOWER(s.indicator_name) LIKE '%болезни крови%' OR LOWER(s.indicator_name) LIKE '%эндокринной%'
       OR LOWER(s.indicator_name) LIKE '%нервной%' OR LOWER(s.indicator_name) LIKE '%глаза%'
       OR LOWER(s.indicator_name) LIKE '%уха%' OR LOWER(s.indicator_name) LIKE '%кровообращения%'
       OR LOWER(s.indicator_name) LIKE '%дыхания%' OR LOWER(s.indicator_name) LIKE '%пищеварения%'
       OR LOWER(s.indicator_name) LIKE '%кожи%' OR LOWER(s.indicator_name) LIKE '%костно-мышечной%'
       OR LOWER(s.indicator_name) LIKE '%мочеполовой%' OR LOWER(s.indicator_name) LIKE '%беременность%'
       OR LOWER(s.indicator_name) LIKE '%аномалии%' OR LOWER(s.indicator_name) LIKE '%травмы%');


-- 3.1. Детские сады (KINDERGARTEN_KIDS)
INSERT INTO fact_education_sport (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'KINDERGARTEN_KIDS'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%health_9%'
  AND s.indicator_name LIKE '%Воспитанники%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL;


-- 3.2. Спортивные сооружения (SPORT_FACILITIES)
INSERT INTO fact_education_sport (indicator_id, year_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'SPORT_FACILITIES'),
    y.year_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%health_15%'
  AND s.indicator_name LIKE '%Плоскостные%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL;


-- 4.1. Бензин (PRICE_GASOLINE)
INSERT INTO fact_prices (indicator_id, year_id, month_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'PRICE_GASOLINE'),
    y.year_id,
    m.month_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
JOIN dim_month m ON m.month_name = s.month_name
WHERE s.file_name LIKE '%4_Средние%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.month_name IS NOT NULL;

-- 4.2. Молоко (PRICE_MILK)
INSERT INTO fact_prices (indicator_id, year_id, month_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'PRICE_MILK'),
    y.year_id,
    m.month_id,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
JOIN dim_month m ON m.month_name = s.month_name
WHERE s.file_name LIKE '%3_Средние%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.month_name IS NOT NULL;

-- 4.3. ИПЦ (CPI_TOTAL) с категориями
INSERT INTO fact_prices (indicator_id, year_id, month_id, category_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'CPI_TOTAL'),
    y.year_id,
    m.month_id,
    CASE
        WHEN s.category_name = 'Продовольственные товары' THEN (SELECT category_id FROM dim_cpi_category WHERE name = 'Продовольственные товары')
        WHEN s.category_name = 'Непродовольственные товары' THEN (SELECT category_id FROM dim_cpi_category WHERE name = 'Непродовольственные товары')
        WHEN s.category_name = 'Услуги' THEN (SELECT category_id FROM dim_cpi_category WHERE name = 'Услуги')
        ELSE NULL
    END,
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
JOIN dim_month m ON m.month_name = s.month_name
WHERE s.file_name LIKE '%1_Динамика%'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.month_name IS NOT NULL;

-- 4.4. Первичное жилье (PRICE_HOUSING_PRIMARY) - только первый IV квартал за год
INSERT INTO fact_prices (indicator_id, year_id, month_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'PRICE_HOUSING_PRIMARY'),
    y.year_id,
    (SELECT month_id FROM dim_month WHERE month_name = 'Декабрь'),
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%9_Индексы%'
  AND s.indicator_name = 'IV квартал'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.year <= 2025
  AND s.raw_id = (
      SELECT MIN(raw_id) FROM stg_raw_data s2
      WHERE s2.file_name LIKE '%9_Индексы%'
        AND s2.indicator_name = 'IV квартал'
        AND s2.year = s.year
        AND s2.value_raw ~ '^[0-9.]+$'
  );

-- 4.5. Вторичное жилье (PRICE_HOUSING_SECONDARY) - только первый IV квартал за год
INSERT INTO fact_prices (indicator_id, year_id, month_id, value_numeric)
SELECT
    (SELECT indicator_id FROM dim_indicator WHERE code = 'PRICE_HOUSING_SECONDARY'),
    y.year_id,
    (SELECT month_id FROM dim_month WHERE month_name = 'Декабрь'),
    CAST(s.value_raw AS NUMERIC)
FROM stg_raw_data s
JOIN dim_year y ON y.year_value = s.year
WHERE s.file_name LIKE '%8_Индексы%'
  AND s.indicator_name = 'IV квартал'
  AND s.value_raw ~ '^[0-9.]+$'
  AND s.year IS NOT NULL
  AND s.year <= 2025
  AND s.raw_id = (
      SELECT MIN(raw_id) FROM stg_raw_data s2
      WHERE s2.file_name LIKE '%8_Индексы%'
        AND s2.indicator_name = 'IV квартал'
        AND s2.year = s.year
        AND s2.value_raw ~ '^[0-9.]+$'
  );
