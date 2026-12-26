select
    channel,
    count(*)                            as total_applications,
    count(*) filter (where is_success)  as success_count,
    count(*) filter (where is_rejected) as rejected_count,
    round(100.0 * count(*) filter (where is_success)  / count(*), 2) as success_rate_pct,
    round(100.0 * count(*) filter (where is_rejected) / count(*), 2) as rejection_rate_pct,
    sum(requested_amount)               as total_requested_amount
from {{ ref('int_applications_flagged') }}
group by channel
order by total_applications desc
