import fs from 'node:fs';
import path from 'node:path';

// Synthetic hourly extracts with the same columns as the committed Open-Meteo snapshot.
// Used by the PostgreSQL reconciliation workflow so load.sql and reconcile.sql run
// without network access and without shipping a second copy of the real extract.
const AIR_QUALITY_COLUMNS = [
  'observed_at_utc', 'pm2_5', 'pm10', 'nitrogen_dioxide', 'ozone', 'sulphur_dioxide',
  'carbon_monoxide', 'european_aqi', 'us_aqi', 'dust'
];
const WEATHER_COLUMNS = [
  'observed_at_utc', 'temperature_2m', 'relative_humidity_2m', 'precipitation',
  'wind_speed_10m', 'wind_direction_10m'
];

const pad = (value) => String(value).padStart(2, '0');

function stamp(hourIndex) {
  const start = Date.UTC(2026, 0, 1, 0, 0, 0);
  const at = new Date(start + hourIndex * 3600 * 1000);
  return `${at.getUTCFullYear()}-${pad(at.getUTCMonth() + 1)}-${pad(at.getUTCDate())} ${pad(at.getUTCHours())}:00:00`;
}

export function airQuality(out) {
  const airQualityRows = [];
  const weatherRows = [];
  const hours = 72;
  for (let i = 0; i < hours; i += 1) {
    const hour = i % 24;
    const dustEvent = i >= 30 && i < 36;
    const pm25 = dustEvent ? 60 + (i % 6) * 8 : 8 + hour * 0.4;
    const pm10 = dustEvent ? 180 + (i % 6) * 25 : 20 + hour * 0.6;
    airQualityRows.push([
      stamp(i),
      pm25.toFixed(1),
      pm10.toFixed(1),
      (6 + hour * 0.7).toFixed(1),
      (70 - hour * 1.5).toFixed(1),
      (4 + (i % 5)).toFixed(1),
      (120 + (i % 40)).toFixed(1),
      String(dustEvent ? 90 : 25 + (hour % 20)),
      String(dustEvent ? 150 : 45 + (hour % 30)),
      (dustEvent ? 260 : 6 + (i % 12)).toFixed(1)
    ]);
    weatherRows.push([
      stamp(i),
      (16 + Math.sin(i / 6) * 4).toFixed(1),
      String(55 + (i % 25)),
      i % 17 === 0 ? '0.4' : '0.0',
      (10 + (i % 8)).toFixed(1),
      String(dustEvent ? 225 : 315)
    ]);
  }

  const target = path.join(out, 'alexandria-air-quality', 'data', 'raw');
  fs.mkdirSync(target, { recursive: true });
  fs.writeFileSync(
    path.join(target, 'air_quality_hourly.csv'),
    AIR_QUALITY_COLUMNS.join(',') + '\n' + airQualityRows.map((row) => row.join(',')).join('\n') + '\n'
  );
  fs.writeFileSync(
    path.join(target, 'weather_hourly.csv'),
    WEATHER_COLUMNS.join(',') + '\n' + weatherRows.map((row) => row.join(',')).join('\n') + '\n'
  );
  return { airQualityRows: airQualityRows.length, weatherRows: weatherRows.length };
}
