connection: "portfolio_warehouse"

include: "/views/*.view.lkml"

# The five tables below are the dbt marts. In DuckDB they live in the analytics schema;
# a Looker instance needs a connection to a copy of them in a dialect Looker speaks.

explore: fct_hourly_air_quality {
  label: "Air quality by hour"
  description: "One row per hour. Use this when the question is about hours: the morning peak, dust hours, guideline hours."
}

explore: mart_daily_air_quality {
  label: "Air quality by day"
  description: "One row per local day. Use this for guideline breaches and for counting dust days."
}

explore: mart_hour_of_day {
  label: "Hourly profile"
  description: "24 rows, one per local hour, averaged across the whole window. The shape of a day."
}

explore: mart_monthly_air_quality {
  label: "Air quality by month"
  description: "One row per month. Use this for the seasonal picture."
}

explore: mart_dust_episodes {
  label: "Dust episodes"
  description: "One row per continuous run of dust hours, with duration and peaks."
}
