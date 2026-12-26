-- Где максимальный отток: доля каждой пары шаг + статус от всех заявок
select
    funnel_step,
    status,
    count(*) as applications_count,
    round(100.0 * count(*) / sum(count(*)) over (), 2) as share_of_total_pct
from {{ ref('int_applications_flagged') }}
group by funnel_step, status
order by applications_count desc
