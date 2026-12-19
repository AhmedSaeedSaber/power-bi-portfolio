with source as (

    select * from {{ source('raw', 'air_quality_hourly') }}

),

localised as (

    select
        observed_at_utc,
        cast(timezone('{{ var("local_timezone") }}', observed_at_utc at time zone 'UTC') as timestamp)
            as observed_at_local,
        cast(date_trunc('day', timezone('{{ var("local_timezone") }}', observed_at_utc at time zone 'UTC')) as date)
            as local_date,
        cast(extract(hour from timezone('{{ var("local_timezone") }}', observed_at_utc at time zone 'UTC')) as integer)
            as local_hour,
        cast(extract(isodow from timezone('{{ var("local_timezone") }}', observed_at_utc at time zone 'UTC')) as integer)
            as local_day_of_week,
        pm2_5,
        pm10,
        nitrogen_dioxide,
        ozone,
        sulphur_dioxide,
        carbon_monoxide,
        european_aqi,
        us_aqi,
        dust
    from source

),

windowed as (

    select *
    from localised
    where local_date between date '{{ var("window_start") }}' and date '{{ var("window_end") }}'

)

select
    observed_at_utc,
    observed_at_local,
    local_date,
    local_hour,
    local_day_of_week,
    pm2_5 as pm2_5_ugm3,
    pm10 as pm10_ugm3,
    nitrogen_dioxide as nitrogen_dioxide_ugm3,
    ozone as ozone_ugm3,
    sulphur_dioxide as sulphur_dioxide_ugm3,
    carbon_monoxide as carbon_monoxide_ugm3,
    european_aqi,
    us_aqi,
    dust as dust_ugm3
from windowed
