view: mart_daily_air_quality {
  sql_table_name: analytics.mart_daily_air_quality ;;

  dimension: local_date {
    label: "Date (local)"
    type: date
    sql: ${TABLE}.local_date ;;
    primary_key: yes
  }

  dimension: dust_class {
    label: "Dust class"
    type: string
    sql: ${TABLE}.dust_class ;;
    description: "dust event (six or more dust hours), dust-influenced (one to five), no dust signal."
  }

  dimension: breaches_pm25_daily_guideline {
    label: "Over the 24-hour PM2.5 guideline"
    type: yesno
    sql: ${TABLE}.breaches_pm25_daily_guideline ;;
  }

  dimension: breaches_pm10_daily_guideline {
    label: "Over the 24-hour PM10 guideline"
    type: yesno
    sql: ${TABLE}.breaches_pm10_daily_guideline ;;
  }

  dimension: pm2_5_mean_ugm3 {
    label: "Daily mean PM2.5 (µg/m³)"
    type: number
    sql: ${TABLE}.pm2_5_mean_ugm3 ;;
  }

  dimension: dust_hours {
    label: "Dust hours in the day"
    type: number
    sql: ${TABLE}.dust_hours ;;
  }

  measure: days {
    type: count
    description: "365 in the committed window."
  }

  measure: days_over_pm25_guideline {
    label: "Days over the 24-hour guideline"
    type: sum
    sql: case when ${TABLE}.breaches_pm25_daily_guideline then 1 else 0 end ;;
    description: "120 in the committed window, 32.9% of the days."
  }

  measure: share_days_over_pm25_guideline {
    label: "Share of days over the guideline"
    type: number
    sql: 100.0 * ${days_over_pm25_guideline} / nullif(${days}, 0) ;;
    value_format_name: decimal_1
  }

  measure: mean_of_daily_pm2_5 {
    label: "Mean of the daily means (µg/m³)"
    type: average
    sql: ${TABLE}.pm2_5_mean_ugm3 ;;
    value_format_name: decimal_2
    description: "An unweighted mean of daily averages, so it can differ slightly from the hourly mean on a short day."
  }

  measure: worst_day_pm2_5 {
    label: "Worst daily mean (µg/m³)"
    type: max
    sql: ${TABLE}.pm2_5_mean_ugm3 ;;
    value_format_name: decimal_1
    description: "78.1 µg/m³ on 7 January 2026 in the committed window."
  }

  measure: dust_days {
    label: "Days with modelled dust"
    type: sum
    sql: case when ${TABLE}.dust_hours > 0 then 1 else 0 end ;;
    description: "45 in the committed window."
  }
}
