view: mart_dust_episodes {
  sql_table_name: analytics.mart_dust_episodes ;;

  dimension: episode_id {
    type: number
    sql: ${TABLE}.episode_id ;;
    primary_key: yes
  }

  dimension: first_local_date {
    label: "First day"
    type: date
    sql: ${TABLE}.first_local_date ;;
  }

  dimension: duration_hours {
    label: "Duration (hours)"
    type: number
    sql: ${TABLE}.duration_hours ;;
  }

  dimension: dominant_wind_sector {
    label: "Dominant wind"
    type: string
    sql: ${TABLE}.dominant_wind_sector ;;
  }

  measure: episodes {
    type: count
    description: "41 in the committed window."
  }

  measure: episode_hours {
    label: "Hours inside episodes"
    type: sum
    sql: ${TABLE}.duration_hours ;;
    description: "561, which is the dust hour count from the hourly fact."
  }

  measure: longest_episode {
    label: "Longest episode (hours)"
    type: max
    sql: ${TABLE}.duration_hours ;;
    description: "60 hours, starting 31 January 2026."
  }

  measure: mean_duration {
    label: "Mean duration (hours)"
    type: average
    sql: ${TABLE}.duration_hours ;;
    value_format_name: decimal_1
  }

  measure: peak_dust {
    label: "Peak dust (µg/m³)"
    type: max
    sql: ${TABLE}.peak_dust_ugm3 ;;
    value_format_name: decimal_0
  }

  measure: peak_pm10 {
    label: "Peak PM10 (µg/m³)"
    type: max
    sql: ${TABLE}.peak_pm10_ugm3 ;;
    value_format_name: decimal_0
  }
}
