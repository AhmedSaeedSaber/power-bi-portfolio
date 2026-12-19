-- Episode durations must add up to the number of dust hours in the hourly fact.
with episodes as (

    select coalesce(sum(duration_hours), 0) as episode_hours
    from {{ ref('mart_dust_episodes') }}

),

hourly as (

    select count(*) filter (where is_dust_hour) as dust_hours
    from {{ ref('fct_hourly_air_quality') }}

)

select episodes.episode_hours, hourly.dust_hours
from episodes, hourly
where episodes.episode_hours <> hourly.dust_hours
