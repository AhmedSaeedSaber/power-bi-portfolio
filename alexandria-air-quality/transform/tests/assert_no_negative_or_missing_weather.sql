-- Concentrations cannot be negative, and every air-quality hour needs its weather row.
select observed_at_utc, pm2_5_ugm3, pm10_ugm3, dust_ugm3, wind_speed_kmh
from {{ ref('fct_hourly_air_quality') }}
where pm2_5_ugm3 < 0
   or pm10_ugm3 < 0
   or dust_ugm3 < 0
   or wind_speed_kmh is null
