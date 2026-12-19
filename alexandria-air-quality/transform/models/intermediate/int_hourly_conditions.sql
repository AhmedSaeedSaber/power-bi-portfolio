with air_quality as (

    select * from {{ ref('stg_air_quality_hourly') }}

),

weather as (

    select * from {{ ref('stg_weather_hourly') }}

),

joined as (

    select
        air_quality.*,
        weather.temperature_c,
        weather.relative_humidity_pct,
        weather.precipitation_mm,
        weather.wind_speed_kmh,
        weather.wind_direction_deg
    from air_quality
    left join weather using (observed_at_utc)

),

flagged as (

    select
        *,
        pm10_ugm3 / nullif(pm2_5_ugm3, 0) as pm10_pm25_ratio,
        case when dust_ugm3 >= {{ var("dust_threshold") }} then true else false end as is_dust_hour,
        case
            when wind_direction_deg is null then 'unknown'
            when wind_direction_deg >= 337.5 or wind_direction_deg < 22.5 then 'N'
            when wind_direction_deg < 67.5 then 'NE'
            when wind_direction_deg < 112.5 then 'E'
            when wind_direction_deg < 157.5 then 'SE'
            when wind_direction_deg < 202.5 then 'S'
            when wind_direction_deg < 247.5 then 'SW'
            when wind_direction_deg < 292.5 then 'W'
            else 'NW'
        end as wind_sector,
        case
            when european_aqi <= 20 then 'Good'
            when european_aqi <= 40 then 'Fair'
            when european_aqi <= 60 then 'Moderate'
            when european_aqi <= 80 then 'Poor'
            when european_aqi <= 100 then 'Very poor'
            else 'Extremely poor'
        end as european_aqi_band
    from joined

)

select * from flagged
