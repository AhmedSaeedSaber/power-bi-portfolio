view: fct_hourly_air_quality {
  sql_table_name: analytics.fct_hourly_air_quality ;;

  dimension: observed_at_utc {
    label: "Observed at (UTC)"
    type: date_time
    sql: ${TABLE}.observed_at_utc ;;
  }

  dimension_group: observed {
    label: "Observed (local)"
    type: time
    timeframes: [raw, time, hour_of_day, date, week, month, year]
    datatype: datetime
    sql: ${TABLE}.observed_at_local ;;
    description: "Africa/Cairo wall clock. Two days in the window are 23 and 25 hours long because of daylight saving."
  }

  dimension: local_hour {
    label: "Local hour"
    type: number
    sql: ${TABLE}.local_hour ;;
    description: "0 to 23, Africa/Cairo."
  }

  dimension: wind_sector {
    type: string
    sql: ${TABLE}.wind_sector ;;
    description: "Eight point compass sector of the wind direction."
  }

  dimension: european_aqi_band {
    label: "European AQI band"
    type: string
    sql: ${TABLE}.european_aqi_band ;;
  }

  dimension: is_dust_hour {
    label: "Dust hour"
    type: yesno
    sql: ${TABLE}.is_dust_hour ;;
    description: "Modelled dust at or above 50 µg/m³."
  }

  dimension: pm2_5_ugm3 {
    label: "PM2.5 (µg/m³)"
    type: number
    sql: ${TABLE}.pm2_5_ugm3 ;;
  }

  dimension: pm10_ugm3 {
    label: "PM10 (µg/m³)"
    type: number
    sql: ${TABLE}.pm10_ugm3 ;;
  }

  dimension: nitrogen_dioxide_ugm3 {
    label: "NO2 (µg/m³)"
    type: number
    sql: ${TABLE}.nitrogen_dioxide_ugm3 ;;
  }

  dimension: dust_ugm3 {
    label: "Dust (µg/m³)"
    type: number
    sql: ${TABLE}.dust_ugm3 ;;
  }

  dimension: pm10_pm25_ratio {
    label: "PM10 to PM2.5 ratio"
    type: number
    sql: ${TABLE}.pm10_pm25_ratio ;;
    description: "Coarse against fine particles. Around 3.7 in dust hours, 1.9 otherwise."
  }

  dimension: wind_speed_kmh {
    label: "Wind speed (km/h)"
    type: number
    sql: ${TABLE}.wind_speed_kmh ;;
  }

  measure: hours {
    type: count
    description: "Number of hourly rows. 8,760 for the full window."
  }

  measure: pm2_5_mean {
    label: "Annual mean PM2.5 (µg/m³)"
    type: average
    sql: ${TABLE}.pm2_5_ugm3 ;;
    value_format_name: decimal_2
    description: "15.65 µg/m³ across the committed window, against a WHO annual guideline of 5."
  }

  measure: pm10_mean {
    label: "Mean PM10 (µg/m³)"
    type: average
    sql: ${TABLE}.pm10_ugm3 ;;
    value_format_name: decimal_2
  }

  measure: no2_mean {
    label: "Mean NO2 (µg/m³)"
    type: average
    sql: ${TABLE}.nitrogen_dioxide_ugm3 ;;
    value_format_name: decimal_2
  }

  measure: dust_hours {
    type: sum
    sql: case when ${TABLE}.is_dust_hour then 1 else 0 end ;;
    description: "561 in the committed window."
  }

  measure: share_dust_hours {
    label: "Share of dust hours"
    type: number
    sql: 100.0 * ${dust_hours} / nullif(${hours}, 0) ;;
    value_format_name: decimal_1
  }

  measure: hours_over_pm25_guideline {
    label: "Hours over the 24-hour PM2.5 guideline"
    type: sum
    sql: case when ${TABLE}.pm2_5_ugm3 > 15 then 1 else 0 end ;;
    description: "2,836 in the committed window. The 15 µg/m³ value is a 24-hour guideline applied here as an hourly flag."
  }
}
