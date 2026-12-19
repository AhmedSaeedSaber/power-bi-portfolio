view: mart_hour_of_day {
  sql_table_name: analytics.mart_hour_of_day ;;

  dimension: local_hour {
    label: "Local hour"
    type: number
    sql: ${TABLE}.local_hour ;;
    primary_key: yes
    description: "0 to 23, Africa/Cairo."
  }

  measure: hours_observed {
    label: "Hours observed"
    type: sum
    sql: ${TABLE}.hours_observed ;;
  }

  measure: pm2_5_mean {
    label: "Mean PM2.5 (µg/m³)"
    type: average
    sql: ${TABLE}.pm2_5_mean_ugm3 ;;
    value_format_name: decimal_2
    description: "Averaged across the 24 rows, so this is the mean of the hourly means, not of the raw hours."
  }

  measure: no2_mean {
    label: "Mean NO2 (µg/m³)"
    type: average
    sql: ${TABLE}.nitrogen_dioxide_mean_ugm3 ;;
    value_format_name: decimal_2
  }

  measure: share_hours_over_guideline {
    label: "Share of hours over the guideline"
    type: average
    sql: ${TABLE}.share_hours_over_pm25_guideline ;;
    value_format_name: percent_1
  }

  measure: share_dust_hours {
    label: "Share of dust hours"
    type: average
    sql: ${TABLE}.share_dust_hours ;;
    value_format_name: percent_1
  }
}
