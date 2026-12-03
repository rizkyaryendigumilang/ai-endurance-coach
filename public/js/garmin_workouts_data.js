// Garmin Connect Athlete Telemetry Dataset (Offline-First Store)
window.INITIAL_GARMIN_WORKOUTS = (() => {
  const buildPoly = (wps, steps) => {
    const pts = [];
    for (let i = 0; i < wps.length - 1; i++) {
      const [a0, o0] = wps[i], [a1, o1] = wps[i + 1];
      for (let t = 0; t < steps; t++) {
        pts.push([
          Math.round((a0 + ((a1 - a0) * t) / steps) * 1e6) / 1e6,
          Math.round((o0 + ((o1 - o0) * t) / steps) * 1e6) / 1e6,
        ]);
      }
    }
    pts.push(wps[wps.length - 1]);
    return pts;
  };

  const ROUTES = {
    '18k': [6, [
      [-6.2185, 106.8025], [-6.2195, 106.8145], [-6.2225, 106.813], [-6.217, 106.8185],
      [-6.211, 106.821], [-6.2025, 106.8228], [-6.195, 106.8231], [-6.1878, 106.8236],
      [-6.1812, 106.8239], [-6.1788, 106.8242], [-6.1755, 106.822], [-6.1718, 106.827],
      [-6.176, 106.8315], [-6.18, 106.828], [-6.1788, 106.8242], [-6.1878, 106.8236],
      [-6.195, 106.8231], [-6.2025, 106.8228], [-6.211, 106.821], [-6.217, 106.8185],
      [-6.2245, 106.8045], [-6.223, 106.802], [-6.2185, 106.8025],
    ]],
    '7k': [8, [
      [-6.2185, 106.8025], [-6.224, 106.799], [-6.2275, 106.7975], [-6.228, 106.794],
      [-6.224, 106.792], [-6.2135, 106.7985], [-6.211, 106.801], [-6.2135, 106.8075],
      [-6.2155, 106.8055], [-6.2185, 106.8025],
    ]],
    '2k': [10, [
      [-6.2183, 106.8018], [-6.216, 106.802], [-6.2165, 106.804], [-6.2195, 106.8038],
      [-6.2205, 106.8022], [-6.2195, 106.8015], [-6.2183, 106.8018],
    ]],
    '3k': [7, [
      [-6.2245, 106.8045], [-6.2268, 106.8075], [-6.2248, 106.8095], [-6.227, 106.812],
      [-6.231, 106.8115], [-6.2335, 106.813], [-6.232, 106.808], [-6.2295, 106.8055],
      [-6.2245, 106.8045],
    ]],
  };

  // [idx, title, type, distKm, durSec, startedAt, avgHr, maxHr, elevM, load, pace, gap, ae, routeKey, locName]
  const ROWS = [
    [1, 'Jakarta Running', 'run', 18.0, 9282, '2026-11-08 04:35:39', 164, 185, 68.0, 1082, 8.59, 8.54, 0.71, '18k', 'Gelora Bung Karno Senayan - Monas Corridor, Jakarta'],
    [2, 'Jakarta Running', 'run', 7.0, 3596, '2026-11-03 18:20:01', 153, 172, 14.0, 359, 8.56, 8.53, 0.76, '7k', 'Gelora Bung Karno Perimeter Loop, Jakarta'],
    [3, 'Jakarta Running', 'run', 2.43, 2228, '2026-11-01 06:40:41', 105, 139, 10.0, 148, 15.28, 15.22, 0.62, '2k', 'Stadion Utama GBK Ring 1 Track, Jakarta'],
    [4, 'Jakarta Running', 'run', 3.31, 1876, '2026-10-31 06:08:54', 128, 158, 11.0, 125, 9.45, 9.4, 0.83, '3k', 'Sudirman - SCBD Pedestrian Corridor, Jakarta'],
    [5, 'Strength', 'strength', 0.0, 2326, '2026-10-27 08:24:19', 94, 122, 0, 155, '00:00', '00:00', null],
    [6, 'Strength', 'strength', 0.0, 6360, '2026-10-27 02:23:25', 86, 122, 0, 424, '00:00', '00:00', null],
    [7, 'Jakarta - Jakarta Running Festival (5K)', 'run', 5.0, 1699, '2026-10-24 05:15:13', 174, 199, 18.0, 198, 5.66, 5.61, 1.01],
    [8, 'Jakarta Running', 'run', 6.0, 2696, '2026-10-21 06:56:24', 146, 183, 16.0, 269, 7.49, 7.45, 0.91],
    [9, 'Jakarta Running', 'run', 5.32, 2376, '2026-10-18 06:30:14', 153, 180, 32.0, 237, 7.44, 7.35, 0.88],
    [10, 'Jakarta Running', 'run', 5.0, 2227, '2026-10-17 06:44:34', 146, 170, 17.0, 222, 7.42, 7.37, 0.92],
    [11, 'Jakarta Running', 'run', 0.11, 104, '2026-10-13 20:16:34', 127, 161, 1.0, 6, 15.76, 15.62, 0.5],
    [12, 'Jakarta Running', 'run', 0.17, 63, '2026-10-13 20:14:10', 137, 144, 0, 4, 6.18, 6.18, 1.18],
    [13, 'Jakarta Running', 'run', 0.35, 116, '2026-10-13 20:10:47', 154, 157, 1.0, 11, 5.52, 5.48, 1.18],
    [14, 'Jakarta Running', 'run', 0.62, 211, '2026-10-13 20:02:06', 173, 186, 1.0, 24, 5.67, 5.65, 1.02],
    [15, 'Jakarta Running', 'run', 0.17, 138, '2026-10-13 19:59:16', 148, 152, 2.0, 13, 13.53, 13.35, 0.5],
    [16, 'Jakarta Running', 'run', 0.32, 145, '2026-10-13 19:53:48', 173, 188, 0, 16, 7.55, 7.55, 0.77],
    [17, 'Jakarta Running', 'run', 0.94, 353, '2026-10-13 19:46:47', 139, 190, 1.0, 23, 6.26, 6.24, 1.15],
    [18, 'Jakarta Running', 'run', 0.28, 100, '2026-10-13 19:43:42', 156, 162, 0, 10, 5.95, 5.95, 1.08],
    [19, 'Jakarta Running', 'run', 3.05, 1011, '2026-10-13 19:24:50', 143, 156, 3.0, 67, 5.52, 5.51, 1.27],
    [20, 'Strength', 'strength', 0.0, 2210, '2026-10-12 07:06:07', 107, 150, 0, 147, '00:00', '00:00', null],
  ];

  return ROWS.map(([idx, title, workout_type, distance_km, duration_seconds, started_at, avg_hr, max_hr, elevation_gain_m, training_load, avg_pace_min_per_km, grade_adjusted_pace, aerobic_efficiency, rkey, loc]) => {
    const item = {
      id: `w-garmin-rizky-${idx}`,
      title,
      workout_type,
      distance_km,
      duration_seconds,
      started_at,
      avg_hr,
      max_hr,
      elevation_gain_m,
      source: 'garmin_connect',
      activity_metrics: [{ training_load, avg_pace_min_per_km, grade_adjusted_pace, aerobic_efficiency }],
    };
    if (rkey && ROUTES[rkey]) {
      const [steps, wps] = ROUTES[rkey];
      item.start_lat = wps[0][0];
      item.start_lon = wps[0][1];
      item.location_name = loc;
      item.locationName = loc;
      item.gps_route = buildPoly(wps, steps);
      item.gpsRoute = item.gps_route;
    }
    return item;
  });
})();
