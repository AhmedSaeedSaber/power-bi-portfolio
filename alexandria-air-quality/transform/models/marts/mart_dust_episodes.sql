with hourly as (

    select * from {{ ref('fct_hourly_air_quality') }}

),

marked as (

    select
        *,
        sum(case when is_dust_hour then 0 else 1 end)
            over (order by observed_at_utc rows between unbounded preceding and current row)
            as island
    from hourly

),

episodes as (

    select
        island,
        min(observed_at_utc) as started_at_utc,
        max(observed_at_utc) as ended_at_utc,
        count(*) as duration_hours,
        max(dust_ugm3) as peak_dust_ugm3,
        max(pm10_ugm3) as peak_pm10_ugm3,
        avg(pm2_5_ugm3) as pm2_5_mean_ugm3,
        max(pm2_5_ugm3) as pm2_5_max_ugm3,
        max(european_aqi) as peak_european_aqi,
        mode(wind_sector) as dominant_wind_sector,
        avg(wind_speed_kmh) as wind_speed_mean_kmh,
        min(local_date) as first_local_date
    from marked
    where is_dust_hour
    group by island

)

select
    row_number() over (order by started_at_utc) as episode_id,
    started_at_utc,
    ended_at_utc,
    first_local_date,
    duration_hours,
    peak_dust_ugm3,
    peak_pm10_ugm3,
    pm2_5_mean_ugm3,
    pm2_5_max_ugm3,
    peak_european_aqi,
    dominant_wind_sector,
    wind_speed_mean_kmh
from episodes
