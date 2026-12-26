select
    application_id,
    cast(event_date as date)                 as event_date,
    channel,
    region,
    funnel_step,
    status,
    cast(requested_amount as decimal(12, 2)) as requested_amount
from {{ source('raw', 'credit_funnel_raw') }}
