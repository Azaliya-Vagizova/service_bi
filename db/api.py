from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
import uvicorn

app = FastAPI(
    title="Мониторинг качества жизни г. Москвы",
    description="Сервис для получения показателей качества жизни населения г. Москвы",
    version="1.0.0"
)

engine = create_engine("postgresql://azaliavagizova@localhost:5432/moscow_bi")

# 1. УРОВЕНЬ ЖИЗНИ
@app.get(
    "/api/v1/living_standard",
    summary="Уровень жизни",
    description="Возвращает все показатели уровня жизни (доходы, пенсии, бедность, пособия, прожиточный минимум) по годам.",
    tags=["Уровень жизни"]
)
def get_living_standard():
    with engine.connect() as conn:
        result = conn.execute(text('SELECT * FROM v_living_standard ORDER BY "Год", "Показатель"')).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [dict(row._mapping) for row in result]


@app.get(
    "/api/v1/living_standard/{indicator_code}/{year}",
    summary="Конкретный показатель уровня жизни за год",
    description="Например: /api/v1/living_standard/INCOME_TOTAL/2024 — денежные доходы за 2024 год.",
    tags=["Уровень жизни"]
)
def get_living_standard_indicator(indicator_code: str, year: int):
    with engine.connect() as conn:
        query = text("""
            SELECT di.name, dy.year_value, f.value_numeric, di.unit
            FROM fact_living_standard f
            JOIN dim_indicator di ON f.indicator_id = di.indicator_id
            JOIN dim_year dy ON f.year_id = dy.year_id
            WHERE di.code = :code AND dy.year_value = :year
        """)
        result = conn.execute(query, {"code": indicator_code.upper(), "year": year}).fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return {
            "indicator": result[0],
            "year": result[1],
            "value": float(result[2]),
            "unit": result[3]
        }


# 2. ЗДРАВООХРАНЕНИЕ
@app.get(
    "/api/v1/healthcare",
    summary="Здравоохранение",
    description="Возвращает все показатели здравоохранения (врачи, медсестры, койки, медорганизации, заболеваемость).",
    tags=["Здравоохранение"]
)
def get_healthcare():
    with engine.connect() as conn:
        result = conn.execute(text('SELECT * FROM v_healthcare ORDER BY "Год", "Показатель"')).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [dict(row._mapping) for row in result]


@app.get(
    "/api/v1/healthcare/morbidity/{year}",
    summary="Заболеваемость по классам болезней за год",
    description="Например: /api/v1/healthcare/morbidity/2020 — заболеваемость по 16 классам болезней за 2020 год.",
    tags=["Здравоохранение"]
)
def get_morbidity(year: int):
    with engine.connect() as conn:
        query = text("""
            SELECT dc.name AS disease, f.value_numeric
            FROM fact_healthcare f
            JOIN dim_indicator di ON f.indicator_id = di.indicator_id
            JOIN dim_year dy ON f.year_id = dy.year_id
            JOIN dim_disease_class dc ON f.disease_id = dc.disease_id
            WHERE di.code = 'MORBIDITY' AND dy.year_value = :year
            ORDER BY f.value_numeric DESC
        """)
        result = conn.execute(query, {"year": year}).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [{"disease": row[0], "cases": float(row[1])} for row in result]


# 3. ЦЕНЫ
@app.get(
    "/api/v1/prices",
    summary="Цены",
    description="Возвращает все данные по ценам (бензин, молоко, ИПЦ с категориями, жилье) с разбивкой по месяцам.",
    tags=["Цены"]
)
def get_prices():
    with engine.connect() as conn:
        result = conn.execute(text('SELECT * FROM v_prices ORDER BY "Год", "Месяц"')).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [dict(row._mapping) for row in result]


@app.get(
    "/api/v1/prices/cpi/{year}",
    summary="ИПЦ по месяцам с категориями",
    description="Например: /api/v1/prices/cpi/2026 — ИПЦ за 2026 год с разбивкой на продовольственные, непродовольственные товары и услуги.",
    tags=["Цены"]
)
def get_cpi(year: int):
    with engine.connect() as conn:
        query = text("""
            SELECT dm.month_name, dcc.name AS category, f.value_numeric
            FROM fact_prices f
            JOIN dim_indicator di ON f.indicator_id = di.indicator_id
            JOIN dim_year dy ON f.year_id = dy.year_id
            JOIN dim_month dm ON f.month_id = dm.month_id
            LEFT JOIN dim_cpi_category dcc ON f.category_id = dcc.category_id
            WHERE di.code = 'CPI_TOTAL' AND dy.year_value = :year
            ORDER BY dm.month_id, dcc.name
        """)
        result = conn.execute(query, {"year": year}).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [{"month": row[0], "category": row[1], "value": float(row[2])} for row in result]


# 4. ОБРАЗОВАНИЕ И СПОРТ
@app.get(
    "/api/v1/education",
    summary="Образование и спорт",
    description="Возвращает данные по дошкольному образованию (воспитанники садиков) и спортивным сооружениям.",
    tags=["Образование и спорт"]
)
def get_education():
    with engine.connect() as conn:
        result = conn.execute(text('SELECT * FROM v_education ORDER BY "Год", "Показатель"')).fetchall()
        if not result:
            raise HTTPException(status_code=404, detail="Данные не найдены")
        return [dict(row._mapping) for row in result]


# 5. СВОДНЫЙ KPI
@app.get(
    "/api/v1/kpi",
    summary="Сводные KPI",
    description="Возвращает ключевые показатели за последний доступный год: среднедушевой доход, пенсия, бедность, ИПЦ.",
    tags=["Сводные KPI"]
)
def get_kpi():
    with engine.connect() as conn:
        kpi = {}
        for code, key in [('INCOME_PER_CAPITA', 'income_per_capita'), ('PENSION_AVG', 'pension_avg'), ('POVERTY', 'poverty')]:
            row = conn.execute(text("""
                SELECT f.value_numeric, dy.year_value
                FROM fact_living_standard f
                JOIN dim_indicator di ON f.indicator_id = di.indicator_id
                JOIN dim_year dy ON f.year_id = dy.year_id
                WHERE di.code = :code
                ORDER BY dy.year_value DESC LIMIT 1
            """), {"code": code}).fetchone()
            kpi[key] = {"value": float(row[0]), "year": row[1]} if row else None

        row = conn.execute(text("""
            SELECT f.value_numeric, dy.year_value, dm.month_name
            FROM fact_prices f
            JOIN dim_indicator di ON f.indicator_id = di.indicator_id
            JOIN dim_year dy ON f.year_id = dy.year_id
            JOIN dim_month dm ON f.month_id = dm.month_id
            WHERE di.code = 'CPI_TOTAL' AND f.category_id IS NULL
            ORDER BY dy.year_value DESC, dm.month_id DESC LIMIT 1
        """)).fetchone()
        kpi["cpi"] = {"value": float(row[0]), "year": row[1], "month": row[2]} if row else None

        return kpi


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
