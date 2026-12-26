# Анализ утечек в воронке кредитного конвейера

*[English version](README.en.md)*

Учебный аналитический проект: SQL-витрины и дашборд Power BI, который находит аномалию в воронке выдачи кредитов и отвечает на вопрос «Что чинить?».

**Аудитория:** Head of Credit Risk / Product Owner кредитного конвейера.

## Бизнес-вопросы

1. На каком этапе воронки максимальный отток?
2. Какой канал показывает аномально высокую долю автоматических отказов?
3. Сколько выручки теряется из-за аномалии на этапе скоринга?

## Главные выводы

- **Максимальный отток — на скоринге:** 21,06% всех заявок получают автоотказ (`scored / auto_reject`).
- **Аномалия в канале `partner_api_X`:** с 15 октября 2023 доля автоотказов в канале выросла с ~16% до ~86% (717 из 835 заявок). У остальных каналов она держится около 15%.
- **Оценка потерь:** сверх обычного уровня отказов канал потерял около 590 заявок на ~161 млн (сумма запрошенных кредитов, валюта в данных не указана).
- **Рекомендация:** приостановить приём заявок от партнёра `partner_api_X`, провести аудит API-интеграции и качества трафика.

## Стек

- Python (pandas, numpy) — генерация данных и проверка качества
- SQL на DuckDB — расчёт витрин
- Power BI Desktop — дашборд

## Структура репозитория

```
notebooks/
  00_project_context.md     бизнес-контекст, вопросы, описание данных
  01_generate_data.py       генерация синтетических данных (10 000 заявок, с аномалией)
  02_data_quality_check.py  проверка качества данных
sql/
  03_build_marts.py         SQL-витрины (DuckDB) → data/marts/
data/
  raw/credit_funnel_raw.csv
  marts/                    mart_funnel_summary, mart_channel_performance, mart_daily_rejections
dashboard/
  credit_funnel_dashboard.pbix
  screenshots/
```

## Данные

Синтетический датасет `credit_funnel_raw.csv`: одна строка на заявку, записанная на **последнем достигнутом этапе** воронки.

| Поле | Описание |
|---|---|
| `application_id` | ID заявки |
| `event_date` | дата события (1–30 октября 2023) |
| `channel` | `mobile_app`, `branch`, `partner_api_X`, `website` |
| `region` | регион |
| `funnel_step` | `applied`, `scored`, `manual_review`, `approved`, `disbursed` |
| `status` | `success`, `drop_off`, `auto_reject`, `manual_reject` |
| `requested_amount` | запрошенная сумма |

Так как заявка записана только на последнем этапе, доля автоотказов считается от **всех заявок канала за день**, а не только от строк с `funnel_step = 'scored'`.

## Витрины

| Витрина | Вопрос |
|---|---|
| `mart_funnel_summary` | Где максимальный отток? |
| `mart_channel_performance` | Какой канал даёт больше всего отказов? |
| `mart_daily_rejections` | Когда и где началась аномалия? |

## Как запустить

```bash
pip install pandas numpy duckdb
cd notebooks
python 01_generate_data.py
python 02_data_quality_check.py
cd ../sql
python 03_build_marts.py
```

Затем откройте `dashboard/credit_funnel_dashboard.pbix` в Power BI Desktop. Источники данных — CSV из `data/marts/`; если папка проекта лежит в другом месте, обновите путь в Power Query («Преобразовать данные» → «Источник»).

## Дашборд

![Дашборд](dashboard/screenshots/dashboard.png)
