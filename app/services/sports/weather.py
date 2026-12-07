"""
Goalie Sports Science Engine - Psychrometrics & Weather Pace Normalization
Canonical Magnus-Tetens dew point and Mark Hadley / Hanson quadratic thermal penalty model.
"""
import math
from typing import Dict, Any


def _format_mmss(sec_float: float) -> str:
    sec_int = max(0, int(round(sec_float)))
    return f"{sec_int // 60:02d}:{sec_int % 60:02d}"


def calculate_dew_point(temp_c: float, rh_percent: float) -> float:
    """Menghitung Titik Embun (Dew Point °C) menggunakan rumus Magnus-Tetens."""
    a, b = 17.625, 243.04
    t = float(temp_c or 0.0)
    rh_clamped = max(1.0, min(100.0, float(rh_percent if rh_percent is not None else 50.0)))
    denom = b + t
    if denom == 0:
        denom = 0.0001
    gamma = math.log(rh_clamped / 100.0) + (a * t) / denom
    if a - gamma == 0:
        return round(t, 2)
    return round((b * gamma) / (a - gamma), 2)


def adjust_pace_for_weather(
    base_pace_sec_per_km: float,
    temp_c: float,
    rh_percent: float,
    workout_type: str = "long_run",
    is_heat_acclimatized: bool = True,
    direct_sunlight: bool = False,
) -> Dict[str, Any]:
    """
    Menyesuaikan target pace lari berdasarkan Suhu (°C) dan Dew Point (°C)
    menggunakan model kuadratik Mark Hadley / Hanson untuk iklim tropis.
    """
    t = float(temp_c or 0.0)
    rh = float(rh_percent if rh_percent is not None else 50.0)
    dew_point_c = calculate_dew_point(t, rh)
    effective_temp_c = t + (2.5 if direct_sunlight else 0.0)
    thermal_sum_c = effective_temp_c + dew_point_c

    excess_heat = max(0.0, thermal_sum_c - 20.0)
    base_penalty_pct = 0.00625 * (excess_heat ** 2)

    duration_modifiers = {
        "interval": 0.40,
        "tempo": 0.75,
        "easy": 0.85,
        "long_run": 1.00,
    }
    m_duration = duration_modifiers.get(workout_type, 1.0)
    m_accl = 0.78 if is_heat_acclimatized else 1.00

    final_penalty_pct = round(base_penalty_pct * m_duration * m_accl, 2)
    adjusted_pace_sec = round(base_pace_sec_per_km * (1.0 + final_penalty_pct / 100.0))

    if thermal_sum_c < 40.0:
        status = "Optimal"
        advice = "Kondisi ideal untuk sesi kualitas atau latihan berkecepatan tinggi."
    elif thermal_sum_c < 50.0:
        status = "Moderate Load"
        advice = "Sedikit beban termal. Tetap terhidrasi dan perhatikan sinyal tubuh."
    elif thermal_sum_c <= 60.0:
        status = "High Heat Strain"
        advice = "Beban panas tinggi. Kurangi target pace dan jaga asupan cairan serta elektrolit."
    else:
        status = "Extreme Environmental Stress"
        advice = "Kondisi ekstrem. Turunkan intensitas dan utamakan lari pagi atau malam hari."

    return {
        "temperature_c": round(t, 1),
        "relative_humidity_pct": round(rh, 1),
        "dew_point_c": dew_point_c,
        "effective_temp_c": round(effective_temp_c, 1),
        "thermal_sum_c": round(thermal_sum_c, 1),
        "thi_index": round(thermal_sum_c, 1),
        "base_penalty_pct": round(base_penalty_pct, 2),
        "final_penalty_pct": final_penalty_pct,
        "penalty_percentage": final_penalty_pct,
        "base_pace_sec": base_pace_sec_per_km,
        "base_pace_str": f"{_format_mmss(base_pace_sec_per_km)} /km",
        "adjusted_pace_sec": adjusted_pace_sec,
        "adjusted_pace_sec_per_km": adjusted_pace_sec,
        "adjusted_pace_str": f"{_format_mmss(adjusted_pace_sec)} /km",
        "delta_seconds_per_km": adjusted_pace_sec - base_pace_sec_per_km,
        "warning_flag": thermal_sum_c > 60.0,
        "thermal_status": status,
        "coaching_advice": advice,
    }
