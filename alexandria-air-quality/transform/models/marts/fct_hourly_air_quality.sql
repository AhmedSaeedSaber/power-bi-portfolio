with conditions as (

    select * from {{ ref('int_hourly_conditions') }}

)

select
    observed_at_utc,
    observed_at_local,
    local_date,
    local_hour,
    local_day_of_week,
    pm2_5_ugm3,
    pm10_ugm3,
    nitrogen_dioxide_ugm3,
    ozone_ugm3,
    sulphur_dioxide_ugm3,
    carbon_monoxide_ugm3,
    dust_ugm3,
    european_aqi,
    us_aqi,
    european_aqi_band,
    pm10_pm25_ratio,
    is_dust_hour,
    wind_sector,
    wind_speed_kmh,
    wind_direction_deg,
    temperature_c,
    relative_humidity_pct,
    precipitation_mm,
    pm2_5_ugm3 > {{ var("pm25_24h_guideline") }} as is_pm25_over_daily_guideline,
    pm10_ugm3 > {{ var("pm10_24h_guideline") }} as is_pm10_over_daily_guideline
from conditions
