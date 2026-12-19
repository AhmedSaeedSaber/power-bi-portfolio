with hourly as (

    select * from {{ ref('fct_hourly_air_quality') }}

)

select
    local_hour,
    count(*) as hours_observed,
    avg(pm2_5_ugm3) as pm2_5_mean_ugm3,
    median(pm2_5_ugm3) as pm2_5_median_ugm3,
    avg(pm10_ugm3) as pm10_mean_ugm3,
    avg(nitrogen_dioxide_ugm3) as nitrogen_dioxide_mean_ugm3,
    avg(ozone_ugm3) as ozone_mean_ugm3,
    avg(european_aqi) as european_aqi_mean,
    count(*) filter (where pm2_5_ugm3 > {{ var("pm25_24h_guideline") }}) / count(*)::double
        as share_hours_over_pm25_guideline,
    count(*) filter (where is_dust_hour) / count(*)::double as share_dust_hours
from hourly
group by local_hour
