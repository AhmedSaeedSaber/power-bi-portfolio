with source as (

    select * from {{ source('raw', 'weather_hourly') }}

)

select
    observed_at_utc,
    temperature_2m as temperature_c,
    relative_humidity_2m as relative_humidity_pct,
    precipitation as precipitation_mm,
    wind_speed_10m as wind_speed_kmh,
    wind_direction_10m as wind_direction_deg
from source
