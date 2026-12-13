import sys
import os
import pandas as pd
import glob
import re
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://azaliavagizova@localhost:5432/moscow_bi"
engine = create_engine(DATABASE_URL)
data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'raw')

MIN_YEAR = 2010
MAX_YEAR = 2026

MONTHS = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
          'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']

def clean_val(val):
    if pd.isna(val) or str(val).strip() == '':
        return None
    val_str = str(val).replace(',', '.').replace(' ', '').strip()
    try:
        return float(val_str)
    except:
        return None

def is_valid_year(y):
    return y is not None and MIN_YEAR <= y <= MAX_YEAR

def load_staging():
    print(f"Extract + Load (годы {MIN_YEAR}-{MAX_YEAR}, с месяцами и категориями)...")

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE stg_raw_data RESTART IDENTITY CASCADE"))

    all_files = sorted(glob.glob(os.path.join(data_path, '*.xlsx')))
    print(f"Найдено файлов: {len(all_files)}")

    total_rows = 0

    for file_path in all_files:
        file_name = os.path.basename(file_path)
        if "~$" in file_name: continue

        print(f"Читаем: {file_name}...")

        try:
            xls = pd.ExcelFile(file_path)

            with engine.begin() as conn:
                for sheet_name in xls.sheet_names:
                    df = pd.read_excel(xls, sheet_name=sheet_name, header=None)

                    sheet_year = None
                    sheet_month = None

                    year_match = re.search(r'(20[12]\d)', str(sheet_name))
                    if year_match:
                        sheet_year = int(year_match.group(1))

                    sheet_name_clean = str(sheet_name).strip().capitalize()
                    if sheet_name_clean in MONTHS:
                        sheet_month = sheet_name_clean

                    # 1_Динамика (ИПЦ с категориями)
                    if "1_Динамика" in file_name:
                        for _, row in df.iterrows():
                            month_cell = str(row[0]).strip() if pd.notna(row[0]) else None
                            if month_cell in MONTHS:
                                for col_idx, cat_name in [(1, None), (2, "Продовольственные товары"),
                                                          (3, "Непродовольственные товары"), (4, "Услуги")]:
                                    if len(row) > col_idx:
                                        val = clean_val(row[col_idx])
                                        if val is not None and sheet_year:
                                            conn.execute(text("""
                                                INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                VALUES (:f, :i, :y, :m, :c, :v)
                                            """), {"f": file_name, "i": "CPI_TOTAL", "y": sheet_year, "m": month_cell, "c": cat_name, "v": str(val)})
                                            total_rows += 1

                    # inc_8, inc_15, inc_16 (Пенсии — годы в строке)
                    elif any(x in file_name for x in ["inc_8", "inc_15", "inc_16"]):
                        year_row_idx = None
                        for idx, row in df.iterrows():
                            if any(re.match(r'^20[12]\d', str(cell).strip()) for cell in row):
                                year_row_idx = idx
                                break
                        if year_row_idx is not None:
                            year_cols = []
                            for col_idx, cell in enumerate(df.iloc[year_row_idx]):
                                match = re.match(r'^(20[12]\d)', str(cell).strip())
                                if match:
                                    y = int(match.group(1))
                                    if is_valid_year(y):
                                        year_cols.append((col_idx, y))
                            if year_cols:
                                for data_row_idx in range(year_row_idx + 1, len(df)):
                                    data_row = df.iloc[data_row_idx]
                                    indicator = str(data_row[0]).strip() if pd.notna(data_row[0]) else None
                                    if not indicator or len(indicator) < 3 or indicator == 'nan':
                                        continue
                                    for col_idx, y in year_cols:
                                        if col_idx < len(data_row):
                                            val = clean_val(data_row[col_idx])
                                            if val is not None and val > 1000:
                                                conn.execute(text("""
                                                    INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                    VALUES (:f, :i, :y, :m, :c, :v)
                                                """), {"f": file_name, "i": "Средний размер пенсии", "y": y, "m": None, "c": None, "v": str(val)})
                                                total_rows += 1

                    # health_9 (Сады — годы в строке)
                    elif "health_9" in file_name:
                        year_row_idx = None
                        for idx, row in df.iterrows():
                            if any(re.match(r'^20[12]\d', str(cell).strip()) for cell in row):
                                year_row_idx = idx
                                break
                        if year_row_idx is not None:
                            year_cols = []
                            for col_idx, cell in enumerate(df.iloc[year_row_idx]):
                                match = re.match(r'^(20[12]\d)', str(cell).strip())
                                if match:
                                    y = int(match.group(1))
                                    if is_valid_year(y):
                                        year_cols.append((col_idx, y))
                            if year_cols:
                                for data_row_idx in range(year_row_idx + 1, len(df)):
                                    data_row = df.iloc[data_row_idx]
                                    indicator = str(data_row[0]).strip() if pd.notna(data_row[0]) else None
                                    if not indicator or len(indicator) < 3 or indicator == 'nan':
                                        continue
                                    for col_idx, y in year_cols:
                                        if col_idx < len(data_row):
                                            val = clean_val(data_row[col_idx])
                                            if val is not None and val > 100:
                                                conn.execute(text("""
                                                    INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                    VALUES (:f, :i, :y, :m, :c, :v)
                                                """), {"f": file_name, "i": "Воспитанники детских садов", "y": y, "m": None, "c": None, "v": str(val)})
                                                total_rows += 1

                    # Остальные цены
                    elif any(x in file_name for x in ["2_Индекс", "3_Средние", "4_Средние", "10_", "11_", "12_", "13_", "14_"]):
                        if not sheet_year:
                            for _, row in df.iterrows():
                                for cell in row:
                                    y_match = re.search(r'20[12]\d', str(cell))
                                    if y_match:
                                        sheet_year = int(y_match.group(0))
                                        break
                                if sheet_year: break
                        for _, row in df.iterrows():
                            indicator = str(row[0]).strip() if pd.notna(row[0]) else None
                            if not indicator or len(indicator) < 3 or indicator == 'nan':
                                if len(row) > 1 and pd.notna(row[1]):
                                    indicator = str(row[1]).strip()
                                else:
                                    continue
                            if not indicator or len(indicator) < 3 or indicator == 'nan': continue
                            month_found = sheet_month
                            for m in MONTHS:
                                if m.lower() in indicator.lower():
                                    month_found = m
                                    break
                            if len(row) > 1:
                                val = clean_val(row[1])
                                if val is not None and is_valid_year(sheet_year):
                                    conn.execute(text("""
                                        INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                        VALUES (:f, :i, :y, :m, :c, :v)
                                    """), {"f": file_name, "i": indicator, "y": sheet_year, "m": month_found, "c": None, "v": str(val)})
                                    total_rows += 1

                    # inc_6 (годы в колонках)
                    elif "inc_6" in file_name:
                        year_row_idx = None
                        for idx, row in df.iterrows():
                            if any(re.match(r'^20[12]\d', str(cell).strip()) for cell in row):
                                year_row_idx = idx
                                break
                        if year_row_idx is not None:
                            year_cols = []
                            for col_idx, cell in enumerate(df.iloc[year_row_idx]):
                                match = re.match(r'^(20[12]\d)', str(cell).strip())
                                if match:
                                    y = int(match.group(1))
                                    if is_valid_year(y):
                                        year_cols.append((col_idx, y))
                            if year_cols:
                                for data_row_idx in range(year_row_idx + 1, len(df)):
                                    data_row = df.iloc[data_row_idx]
                                    indicator = str(data_row[0]).strip() if pd.notna(data_row[0]) else None
                                    if not indicator or len(indicator) < 3 or indicator == 'nan':
                                        continue
                                    for col_idx, y in year_cols:
                                        if col_idx < len(data_row):
                                            val = clean_val(data_row[col_idx])
                                            if val is not None:
                                                conn.execute(text("""
                                                    INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                    VALUES (:f, :i, :y, :m, :c, :v)
                                                """), {"f": file_name, "i": indicator, "y": y, "m": None, "c": None, "v": str(val)})
                                                total_rows += 1

                    # health_4 (годы в первой колонке)
                    elif "health_4" in file_name:
                        for _, row in df.iterrows():
                            if pd.notna(row[0]) and re.match(r'^20[12]\d', str(row[0]).strip()):
                                y = int(re.match(r'^(20[12]\d)', str(row[0]).strip()).group(1))
                                if is_valid_year(y) and len(row) > 1:
                                    val = clean_val(row[1])
                                    if val is not None and val < 1000:
                                        conn.execute(text("""
                                            INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                            VALUES (:f, :i, :y, :m, :c, :v)
                                        """), {"f": file_name, "i": "Число медицинских организаций", "y": y, "m": None, "c": None, "v": str(val)})
                                        total_rows += 1

                    # health_8, health_15, health_20, health_28
                    elif any(x in file_name for x in ["health_8", "health_15", "health_20", "health_28"]):
                        year_row_idx = None
                        for idx, row in df.iterrows():
                            if any(re.match(r'^20[12]\d', str(cell).strip()) for cell in row):
                                year_row_idx = idx
                                break
                        if year_row_idx is not None:
                            year_cols = []
                            for col_idx, cell in enumerate(df.iloc[year_row_idx]):
                                match = re.match(r'^(20[12]\d)', str(cell).strip())
                                if match:
                                    y = int(match.group(1))
                                    if is_valid_year(y):
                                        year_cols.append((col_idx, y))
                            if year_cols:
                                for data_row_idx in range(year_row_idx + 1, len(df)):
                                    data_row = df.iloc[data_row_idx]
                                    indicator = str(data_row[0]).strip() if pd.notna(data_row[0]) else None
                                    if not indicator or len(indicator) < 3 or indicator == 'nan':
                                        continue
                                    if 'на 10 000' in indicator or 'на 100 000' in indicator:
                                        break
                                    for col_idx, y in year_cols:
                                        if col_idx < len(data_row):
                                            val = clean_val(data_row[col_idx])
                                            if val is not None:
                                                conn.execute(text("""
                                                    INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                    VALUES (:f, :i, :y, :m, :c, :v)
                                                """), {"f": file_name, "i": indicator, "y": y, "m": None, "c": None, "v": str(val)})
                                                total_rows += 1

                    # health_6 (годы в первой колонке)
                    elif "health_6" in file_name:
                        for _, row in df.iterrows():
                            if pd.notna(row[0]) and re.match(r'^20[12]\d', str(row[0]).strip()):
                                y = int(re.match(r'^(20[12]\d)', str(row[0]).strip()).group(1))
                                if is_valid_year(y):
                                    if len(row) > 1:
                                        val = clean_val(row[1])
                                        if val is not None and val > 1000:
                                            conn.execute(text("""
                                                INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                VALUES (:f, :i, :y, :m, :c, :v)
                                            """), {"f": file_name, "i": "Численность врачей", "y": y, "m": None, "c": None, "v": str(val)})
                                            total_rows += 1
                                    if len(row) > 3:
                                        val = clean_val(row[3])
                                        if val is not None and val > 1000:
                                            conn.execute(text("""
                                                INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                                VALUES (:f, :i, :y, :m, :c, :v)
                                            """), {"f": file_name, "i": "Численность среднего медицинского персонала", "y": y, "m": None, "c": None, "v": str(val)})
                                            total_rows += 1

                    # inc_14, inc_9 (годы в строках)
                    elif any(x in file_name for x in ["inc_14", "inc_9"]):
                        for _, row in df.iterrows():
                            if not pd.notna(row[0]):
                                continue
                            match = re.match(r'^(20[12]\d)', str(row[0]).strip())
                            if not match:
                                continue
                            y = int(match.group(1))
                            if not is_valid_year(y):
                                continue
                            if len(row) > 1:
                                val = clean_val(row[1])
                                if val is not None:
                                    conn.execute(text("""
                                        INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                        VALUES (:f, :i, :y, :m, :c, :v)
                                    """), {"f": file_name, "i": file_name, "y": y, "m": None, "c": None, "v": str(val)})
                                    total_rows += 1

                    # универсальная
                    else:
                        if not sheet_year or is_valid_year(sheet_year):
                            for _, row in df.iterrows():
                                indicator = str(row[0]).strip() if pd.notna(row[0]) else None
                                if not indicator or len(indicator) < 3 or indicator == 'nan':
                                    if len(row) > 1 and pd.notna(row[1]):
                                        indicator = str(row[1]).strip()
                                    else:
                                        continue
                                if not indicator or len(indicator) < 3 or indicator == 'nan': continue
                                for col_idx in range(1, len(row)):
                                    val = clean_val(row[col_idx])
                                    if val is not None:
                                        conn.execute(text("""
                                            INSERT INTO stg_raw_data (file_name, indicator_name, year, month_name, category_name, value_raw) 
                                            VALUES (:f, :i, :y, :m, :c, :v)
                                        """), {"f": file_name, "i": indicator, "y": sheet_year, "m": sheet_month, "c": None, "v": str(val)})
                                        total_rows += 1
                                        break

        except Exception as e:
            print(f"  ОШИБКА: {e}")

    print(f"\nЗагрузка завершена! Всего строк: {total_rows}")

if __name__ == "__main__":
    load_staging()
