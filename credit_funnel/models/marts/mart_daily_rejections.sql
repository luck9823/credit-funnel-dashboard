-- Когда и где началась аномалия.
-- Знаменатель: все заявки канала за день, без фильтра по funnel_step.
select
    event_date,
    channel,
    count(*)                               as total_applications,
    count(*) filter (where is_auto_reject) as auto_reject_count,
    round(100.0 * count(*) filter (where is_auto_reject) / count(*), 2) as auto_reject_rate_pct
from {{ ref('int_applications_flagged') }}
group by event_date, channel
order by event_date, channel
