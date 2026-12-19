-- Africa/Cairo is UTC+2 in winter and UTC+3 while daylight saving is in force.
-- The local hour must always be the UTC hour plus one of those offsets.
select observed_at_utc, observed_at_local, local_hour
from {{ ref('fct_hourly_air_quality') }}
where ((local_hour - cast(extract(hour from observed_at_utc) as integer)) + 24) % 24 not in (2, 3)
