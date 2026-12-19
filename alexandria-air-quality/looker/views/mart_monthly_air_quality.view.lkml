view: mart_monthly_air_quality {
  sql_table_name: analytics.mart_monthly_air_quality ;;

  dimension: month {
    label: "Month"
    type: string
    sql: ${TABLE}.month ;;
    primary_key: yes
    description: "YYYY-MM."
  }

  dimension: month_start {
    type: date
    sql: ${TABLE}.month_start ;;
  }

  measure: days_observed {
    label: "Days observed"
    type: sum
    sql: ${TABLE}.days_observed ;;
  }

  measure: pm2_5_mean {
    label: "Monthly mean PM2.5 (µg/m³)"
    type: average
    sql: ${TABLE}.pm2_5_mean_ugm3 ;;
    value_format_name: decimal_1
    description: "January 2026 is the heaviest month at 24.0 µg/m³."
  }

  measure: pm10_mean {
    label: "Monthly mean PM10 (µg/m³)"
    type: average
    sql: ${TABLE}.pm10_mean_ugm3 ;;
    value_format_name: decimal_1
  }

  measure: days_over_guideline {
    label: "Days over the guideline"
    type: sum
    sql: ${TABLE}.days_over_pm25_guideline ;;
  }

  measure: dust_hours {
    type: sum
    sql: ${TABLE}.dust_hours ;;
  }
}
