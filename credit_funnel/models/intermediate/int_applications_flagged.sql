select
    *,
    status = 'success'                         as is_success,
    status in ('auto_reject', 'manual_reject') as is_rejected,
    status = 'auto_reject'                     as is_auto_reject
from {{ ref('stg_applications') }}
