# Goalie Athlete Data Plugin

Plugin Antigravity dan MCP Server (`stdio` JSON-RPC 2.0) untuk menghubungkan data atlet **Goalie (AI Endurance Coach)** ke AI agent secara langsung.

## Kapabilitas MCP (`goalie-athlete-data`)

Server berada di `app/mcp_server.py` (tanpa dependensi eksternal tambahan di luar stdlib + service Goalie) dan menyediakan tool berikut:

- `get_athlete_profile`: Profil fisiologis, zona HR Karvonen, target lomba, dan status Garmin/Strava.
- `list_recent_workouts`: Riwayat sesi lari beserta pace, HR, GAP, training load, dan aerobic efficiency.
- `get_health_readiness`: Metrik pemulihan Garmin/HRV, ACWR (7d vs 28d), dan Readiness Score.
- `get_marathon_plan`: Roadmap periodisasi maraton 31 minggu yang terhubung dengan profil atlet.
- `calculate_vdot_and_zones`: Perhitungan deterministik VDOT Jack Daniels dan pace latihan.
- `calculate_weather_pace`: Penyesuaian pace tropis dengan Magnus-Tetens Dew Point dan penalti termal.
- `get_running_shoes`: Daftar rotasi sepatu lari, kilometer kumulatif, dan persentase keausan.
- `log_workout_session`: Mencatat sesi lari baru sekaligus menambah kilometer sepatu default.

## Pakai di Claude Code / Klien MCP Lain

Jika ingin menghubungkan server MCP yang sama ke Claude Code (`.mcp.json`), tambahkan konfigurasi berikut sesuai lokasi Python virtualenv proyek:

```json
{
  "mcpServers": {
    "goalie-athlete-data": {
      "command": "C:/Users/rizky/Documents/Dev/ai-endurance-coach/venv/Scripts/python.exe",
      "args": ["C:/Users/rizky/Documents/Dev/ai-endurance-coach/app/mcp_server.py"]
    }
  }
}
```
