import pandas as pd
import numpy as np

print("🚀 Начало проверки качества данных...")

# Загрузка данных
try:
    df = pd.read_csv('../data/raw/credit_funnel_raw.csv')
    print(f"✅ Файл загружен. Строк: {df.shape[0]}, Колонок: {df.shape[1]}")
except FileNotFoundError:
    print("❌ ОШИБКА: Файл credit_funnel_raw.csv не найден! Проверьте путь.")
    exit()

print("\n" + "=" * 50)
print("1. ТИПЫ ДАННЫХ И ПРОПУСКИ")
print("=" * 50)
print(df.dtypes)
print(f"\nПропуски:\n{df.isnull().sum()}")

print("\n" + "=" * 50)
print("2. ДУБЛИКАТЫ")
print("=" * 50)
dups = df['application_id'].duplicated().sum()
print(f"Дубликаты application_id: {dups}")
if dups > 0:
    print("⚠️ ВНИМАНИЕ: Найдены дубликаты!")

print("\n" + "=" * 50)
print("3. РАСПРЕДЕЛЕНИЕ ПО КАНАЛАМ")
print("=" * 50)
print(df['channel'].value_counts())

print("\n" + "=" * 50)
print("4. РАСПРЕДЕЛЕНИЕ ПО СТАТУСАМ")
print("=" * 50)
print(df['status'].value_counts())

print("\n" + "=" * 50)
print("5. ПРОВЕРКА АНОМАЛИИ (partner_api_X после 15 октября)")
print("=" * 50)
df['event_date'] = pd.to_datetime(df['event_date'])
anomaly_mask = (df['channel'] == 'partner_api_X') & (df['event_date'].dt.day >= 15)
anomaly_df = df[anomaly_mask]

if len(anomaly_df) > 0:
    print(f"Записей в аномальной группе: {len(anomaly_df)}")
    status_counts = anomaly_df['status'].value_counts()
    print(f"Распределение статусов:\n{status_counts}")

    auto_reject_count = status_counts.get('auto_reject', 0)
    total_in_group = len(anomaly_df)
    reject_rate = (auto_reject_count / total_in_group) * 100

    print(f"\n🔥 Доля auto_reject в аномалии: {reject_rate:.2f}%")
    if reject_rate > 80:
        print("✅ Аномалия подтверждена! (>80% автоотказов)")
    else:
        print("⚠️ Аномалия слабее ожидаемой. Проверьте генерацию.")
else:
    print("❌ Аномалия не обнаружена! Данные могут быть повреждены.")

print("\n" + "=" * 50)
print("✅ ПРОВЕРКА КАЧЕСТВА ЗАВЕРШЕНА")
print("=" * 50)