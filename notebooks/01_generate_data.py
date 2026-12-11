import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Фиксируем случайность для воспроизводимости
np.random.seed(42)

# Параметры генерации
n_records = 10000
channels = ['mobile_app', 'branch', 'partner_api_X', 'website']
regions = ['Moscow', 'SPb', 'Kazan', 'Novosibirsk']
start_date = datetime(2023, 10, 1)

data = []

print(f"Генерация {n_records} записей...")

for i in range(n_records):
    app_id = f"APP_{i:05d}"
    channel = np.random.choice(channels, p=[0.4, 0.2, 0.15, 0.25])
    region = np.random.choice(regions)
    req_amount = round(np.random.uniform(50000, 500000), 2)

    # Случайная дата в пределах 30 дней
    event_date = start_date + timedelta(days=np.random.randint(0, 30), hours=np.random.randint(0, 24))

    # Логика воронки с внедренной АНОМАЛИЕЙ
    # Аномалия: partner_api_X после 15 октября имеет 85% шанс auto_reject на этапе scored
    is_anomaly_channel = (channel == 'partner_api_X') and (event_date.day >= 15)

    if is_anomaly_channel:
        # Аномальный сценарий: почти все отваливаются на скоринге
        step = 'scored'
        status = 'auto_reject' if np.random.rand() < 0.85 else 'success'
    else:
        # Нормальный сценарий воронки
        roll = np.random.rand()
        if roll < 0.20:
            step, status = 'applied', 'drop_off'
        elif roll < 0.35:
            step, status = 'scored', 'auto_reject'
        elif roll < 0.50:
            step, status = 'manual_review', 'manual_reject'
        elif roll < 0.75:
            step, status = 'approved', 'success'
        else:
            step, status = 'disbursed', 'success'

    data.append([app_id, event_date.date(), channel, region, step, status, req_amount])

# Создаем DataFrame
df = pd.DataFrame(data, columns=[
    'application_id', 'event_date', 'channel', 'region',
    'funnel_step', 'status', 'requested_amount'
])

# Сохранение в папку data/raw
output_path = '../data/raw/credit_funnel_raw.csv'
df.to_csv(output_path, index=False)

print(f"✅ Датасет успешно сохранен: {output_path}")
print(f"📊 Всего записей: {len(df)}")

# Проверка аномалии (для вашего спокойствия)
anomaly_check = df[df['channel'] == 'partner_api_X'].copy()
anomaly_check['event_date'] = pd.to_datetime(anomaly_check['event_date']) # Явное приведение типа
anomaly_after_15 = anomaly_check[anomaly_check['event_date'].dt.day >= 15]

if len(anomaly_after_15) > 0:
    print(f"\n🔍 Проверка аномалии (partner_api_X после 15 числа):")
    print(anomaly_after_15['status'].value_counts())
else:
    print("\n⚠️ ВНИМАНИЕ: Аномалия не найдена! Проверьте логику генерации.")