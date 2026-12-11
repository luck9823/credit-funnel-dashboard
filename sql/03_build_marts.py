import duckdb
import pandas as pd

print("🚀 Запуск SQL-расчетов...")

# Подключение к DuckDB (работает в памяти)
con = duckdb.connect()

# Путь к сырым данным
raw_path = '../data/raw/credit_funnel_raw.csv'

# ==============================================================================
# ВИТРИНА 1: Общая воронка (mart_funnel_summary)
# Отвечает на вопрос: Где максимальный отток?
# ==============================================================================
query_funnel = """
SELECT 
    funnel_step,
    status,
    COUNT(*) AS applications_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER(), 2) AS share_of_total_pct
FROM read_csv_auto('{path}')
GROUP BY funnel_step, status
ORDER BY applications_count DESC
"""

df_funnel = con.execute(query_funnel.format(path=raw_path)).fetchdf()
df_funnel.to_csv('../data/marts/mart_funnel_summary.csv', index=False)
print(f"✅ Витрина 1 сохранена: {len(df_funnel)} строк")

# ==============================================================================
# ВИТРИНА 2: Эффективность каналов (mart_channel_performance)
# Отвечает на вопрос: Какой канал приносит убытки?
# ==============================================================================
query_channel = """
SELECT 
    channel,
    COUNT(*) AS total_applications,
    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS success_count,
    SUM(CASE WHEN status IN ('auto_reject', 'manual_reject') THEN 1 ELSE 0 END) AS rejected_count,
    ROUND(100.0 * SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN status IN ('auto_reject', 'manual_reject') THEN 1 ELSE 0 END) / COUNT(*), 2) AS rejection_rate_pct,
    SUM(requested_amount) AS total_requested_amount
FROM read_csv_auto('{path}')
GROUP BY channel
ORDER BY total_applications DESC
"""

df_channel = con.execute(query_channel.format(path=raw_path)).fetchdf()
df_channel.to_csv('../data/marts/mart_channel_performance.csv', index=False)
print(f"✅ Витрина 2 сохранена: {len(df_channel)} строк")

# ==============================================================================
# ВИТРИНА 3: Дневная динамика отказов (mart_daily_rejections)
# Отвечает на вопрос: Когда и где началась аномалия?
# Знаменатель: все заявки канала за день (без фильтра по funnel_step),
# иначе доля автоотказов среди 'scored' всегда равна 100%.
# ==============================================================================
query_daily = """
SELECT 
    CAST(event_date AS DATE) AS event_date,
    channel,
    COUNT(*) AS total_applications,
    SUM(CASE WHEN status = 'auto_reject' THEN 1 ELSE 0 END) AS auto_reject_count,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'auto_reject' THEN 1 ELSE 0 END) / COUNT(*), 
        2
    ) AS auto_reject_rate_pct
FROM read_csv_auto('{path}')
GROUP BY event_date, channel
ORDER BY event_date ASC, channel
"""

df_daily = con.execute(query_daily.format(path=raw_path)).fetchdf()
df_daily.to_csv('../data/marts/mart_daily_rejections.csv', index=False)
print(f"✅ Витрина 3 сохранена: {len(df_daily)} строк")

# Проверка аномалии в витрине 3
anomaly_check = df_daily[
    (df_daily['channel'] == 'partner_api_X') &
    (df_daily['event_date'] >= '2023-10-15')
]
if len(anomaly_check) > 0:
    max_rate = anomaly_check['auto_reject_rate_pct'].max()
    print(f"\n🔥 МАКСИМАЛЬНАЯ ДОЛЯ AUTO_REJECT В АНОМАЛИИ: {max_rate}%")
    if max_rate > 80:
        print("✅ SQL-витрина корректно выявила аномалию!")
    else:
        print("⚠️ Аномалия в витрине слабее ожидаемой.")
else:
    print("\n❌ Аномалия не найдена в витрине! Проверьте SQL-запрос.")

con.close()
print("\n" + "=" * 50)
print("✅ ВСЕ ВИТРИНЫ ПОСТРОЕНЫ УСПЕШНО")
print("=" * 50)