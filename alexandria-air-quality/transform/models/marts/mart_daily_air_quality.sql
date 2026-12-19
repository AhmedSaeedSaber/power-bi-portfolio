with hourly as (

    select * from {{ ref('fct_hourly_air_quality') }}

),

daily as (

    select
        local_date,
        count(*) as hours_observed,
        avg(pm2_5_ugm3) as pm2_5_mean_ugm3,
        max(pm2_5_ugm3) as pm2_5_max_ugm3,
        avg(pm10_ugm3) as pm10_mean_ugm3,
        max(pm10_ugm3) as pm10_max_ugm3,
        avg(nitrogen_dioxide_ugm3) as nitrogen_dioxide_mean_ugm3,
        avg(ozone_ugm3) as ozone_mean_ugm3,
        avg(european_aqi) as european_aqi_mean,
        max(european_aqi) as european_aqi_max,
        count(*) filter (where is_dust_hour) as dust_hours,
        count(*) filter (where pm2_5_ugm3 > {{ var("pm25_24h_guideline") }}) as hours_over_pm25_guideline,
        avg(wind_speed_kmh) as wind_speed_mean_kmh
    from hourly
    group by local_date

),

peak as (

    select
        local_date,
        arg_max(local_hour, pm2_5_ugm3) as peak_pm2_5_hour,
        arg_max(wind_sector, dust_ugm3) as dustiest_wind_sector
    from hourly
    group by local_date

)

select
    daily.*,
    peak.peak_pm2_5_hour,
    peak.dustiest_wind_sector,
    daily.pm2_5_mean_ugm3 > {{ var("pm25_24h_guideline") }} as breaches_pm25_daily_guideline,
    daily.pm10_mean_ugm3 > {{ var("pm10_24h_guideline") }} as breaches_pm10_daily_guideline,
    daily.dust_hours > 0 as has_dust_hour,
    case
        when daily.dust_hours >= 6 then 'dust event'
        when daily.dust_hours > 0 then 'dust-influenced'
        else 'no dust signal'
    end as dust_class
from daily
left join peak using (local_date)
