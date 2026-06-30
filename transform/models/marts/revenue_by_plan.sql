-- The mart drt activates: revenue and order count per plan.
select
    plan,
    sum(amount) as revenue,
    count(*) as orders
from {{ ref('stg_orders') }}
group by plan
order by revenue desc
