-- Clean pass over the dlt-loaded raw orders.
select
    order_id,
    customer,
    plan,
    amount,
    country
from {{ source('raw', 'orders') }}
