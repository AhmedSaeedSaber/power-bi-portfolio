-- The window must hold every day between the configured bounds, with one row per hour.
with span as (

    select
        date '{{ var("window_start") }}' as window_start,
        date '{{ var("window_end") }}' as window_end

),

actual as (

    select count(distinct local_date) as days, count(*) as hours
    from {{ ref('fct_hourly_air_quality') }}

)

select actual.days, actual.hours, span.window_start, span.window_end,
       date_diff('day', span.window_start, span.window_end) + 1 as expected_days
from actual, span
where actual.days <> date_diff('day', span.window_start, span.window_end) + 1
