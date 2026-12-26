{% macro export_marts() %}
  {% for m in ['mart_funnel_summary', 'mart_channel_performance', 'mart_daily_rejections'] %}
    {% set sql %}
      copy (select * from {{ ref(m) }}) to '../data/marts/{{ m }}.csv' (header, delimiter ',')
    {% endset %}
    {% do run_query(sql) %}
    {{ log('exported ' ~ m, info=True) }}
  {% endfor %}
{% endmacro %}
