# Goalie Athlete Data Plugin Rules

- Always read real athlete profile, readiness, workouts, and shoe mileage through `goalie-athlete-data` MCP tools before making coaching recommendations.
- Keep physiological calculations (VDOT, Karvonen HR zones, ACWR, heat-adjusted pace) deterministic via the MCP tools rather than approximating in prose.
- Never introduce mock or dummy runner profiles; default to the real owner profile when `user_id` is omitted.
- Avoid the em-dash character in all Indonesian responses; use commas, parentheses, or regular hyphens (`-`).
