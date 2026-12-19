-- A 23-hour local day must start at 01:00 and a 25-hour day must run 00:00-23:00
-- with one repeated hour. Anything else means the timezone conversion is wrong.
with daily as (

    select * from {{ ref('mart_daily_air_quality') }}

),

hourly as (

    select
        local_date,
        min(local_hour) as first_hour,
        max(local_hour) as last_hour,
        count(*) as hours,
        count(distinct local_hour) as distinct_hours
    from {{ ref('fct_hourly_air_quality') }}
    group by local_date

)

select hourly.*
from hourly
join daily using (local_date)
where (daily.hours_observed = 23 and (hourly.first_hour <> 1 or hourly.last_hour <> 23))
   or (daily.hours_observed = 25 and (hourly.first_hour <> 0 or hourly.last_hour <> 23 or hourly.distinct_hours <> 24))
