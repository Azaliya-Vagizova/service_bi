from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://azaliavagizova@localhost:5432/moscow_bi"
engine = create_engine(DATABASE_URL)


def check_data():
    with engine.connect() as conn:
        print("=" * 50)
        print("ПРОВЕРКА ДАННЫХ В ВИТРИНАХ")
        print("=" * 50)

        # 1. Уровень жизни
        count_living = conn.execute(text("SELECT COUNT(*) FROM fact_living_standard")).scalar()
        print(f"fact_living_standard: {count_living} строк")

        # 2. Здравоохранение
        count_health = conn.execute(text("SELECT COUNT(*) FROM fact_healthcare")).scalar()
        print(f"fact_healthcare: {count_health} строк")

        # 3. Цены
        count_prices = conn.execute(text("SELECT COUNT(*) FROM fact_prices")).scalar()
        print(f"fact_prices: {count_prices} строк")

        # 4. Образование и спорт
        count_edu = conn.execute(text("SELECT COUNT(*) FROM fact_education_sport")).scalar()
        print(f"fact_education_sport: {count_edu} строк")

        # 5. Справочник показателей
        count_ind = conn.execute(text("SELECT COUNT(*) FROM dim_indicator")).scalar()
        print(f"\ndim_indicator: {count_ind} показателей")

        # 6. Справочник болезней
        count_dis = conn.execute(text("SELECT COUNT(*) FROM dim_disease_class")).scalar()
        print(f"dim_disease_class: {count_dis} классов болезней")

        # 7. Справочник категорий ИПЦ
        count_cpi = conn.execute(text("SELECT COUNT(*) FROM dim_cpi_category")).scalar()
        print(f"dim_cpi_category: {count_cpi} категорий ИПЦ")

        # 8. Проверка заболеваемости (disease_id)
        count_morb = conn.execute(text("""
            SELECT COUNT(*) FROM fact_healthcare 
            WHERE disease_id IS NOT NULL
        """)).scalar()
        print(f"\nЗаболеваемость (с disease_id): {count_morb} строк")

        # 9. Первые 5 строк из fact_living_standard
        if count_living > 0:
            print("\nПервые 5 строк из fact_living_standard:")
            result = conn.execute(text("""
                SELECT i.name, y.year_value, f.value_numeric
                FROM fact_living_standard f
                JOIN dim_indicator i ON i.indicator_id = f.indicator_id
                JOIN dim_year y ON y.year_id = f.year_id
                LIMIT 5
            """))
            for row in result:
                print(f"  {row[0]} | {row[1]} | {row[2]}")


if __name__ == "__main__":
    check_data()
