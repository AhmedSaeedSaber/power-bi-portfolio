-- Every local day must hold 23, 24 or 25 hourly rows; 23 and 25 only happen
-- on the two Africa/Cairo daylight-saving transition days.
select local_date, hours_observed
from {{ ref('mart_daily_air_quality') }}
where hours_observed not in (23, 24, 25)
