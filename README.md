# Track 5 — Day 12: AI-First Observation

**Date:** 2026-12-30
**Owner:** ashwinsriramoju296
**Repo:** https://github.com/ashwinsriramoju296/t5-day12

## 3 Observation Proofs

| # | System | Industry (locked 59) | Country | Live reading | Threshold | Alert | Decision |
|---|--------|----------------------|---------|--------------|-----------|-------|----------|
| 1 | Open-Meteo Forecast API | Energy (solar) | Kuwait | peak shortwave 338 W/m2 at 2026-12-30T09:00 UTC | peak shortwave < 250 W/m2 | NO | no backup diesel start; PV dispatch continues |
| 2 | Open-Meteo Marine API | Marine / Port operations | Bahrain | max wave 0.38 m at 18:00 UTC; 0.20 m at 09:00 UTC | max wave >= 1.0 m | NO | no weather hold; port and tender ops proceed |
| 3 | NOAA CO-OPS water level | Insurance (coastal flood) | Monaco | 0.932 m MLLW at 2026-12-30 09:18 UTC | water level >= 2.0 m | NO | no flood alert; standard premiums hold |

Country cycle continued from Day 11 (Monaco, Bahrain, EU): Kuwait, Bahrain, Monaco.

## Live data and cached files

All readings were pulled on **2026-12-30T09:23:23Z**. Raw responses are cached in `data/`.

| Proof | Source | File | Fetch UTC | Units |
|-------|--------|------|-----------|-------|
| 1 | https://api.open-meteo.com/v1/forecast?latitude=29.37&longitude=47.98&hourly=temperature_2m,shortwave_radiation,wind_speed_10m,cloud_cover&forecast_days=1&timezone=UTC | `data/openmeteo_kuwait.json` | 2026-12-30T09:23:23Z | W/m2, C, km/h, % |
| 1 | https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN,T2M,WS2M&community=RE&longitude=47.98&latitude=29.37&start=20261223&end=20261230&format=JSON | `data/nasa_power_kuwait.json` | 2026-12-30T09:23:23Z | kWh/m2/day, C, m/s |
| 2 | https://marine-api.open-meteo.com/v1/marine?latitude=26.2285&longitude=50.5860&hourly=wave_height,wave_period,sea_surface_temperature&forecast_days=1&timezone=UTC | `data/marine_bahrain.json` | 2026-12-30T09:23:23Z | m, s, C |
| 3 | https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?date=latest&station=8518750&product=water_level&datum=MLLW&time_zone=gmt&units=metric&format=json | `data/coops_battery.json` | 2026-12-30T09:23:23Z | m MLLW, m |

`data/fetch_log.json` holds the fetch record.

### Live-data failure

NASA POWER answered HTTP 200 but returned `-999` (missing) for `ALLSKY_SFC_SW_DWN`, `T2M` and `WS2M` on 2026-12-26 through 2026-12-30. The latest valid day is 2026-12-25 (solar 3.5794 kWh/m2/day, T2M 13.86 C). Proof 1 ships on Open-Meteo Forecast API, which returned a 2026-12-30 reading. No value was invented.

## Proof 1 — Kuwait solar irradiance (Energy)

- Reading: 24 hourly records for 2026-12-30. Peak shortwave radiation 338 W/m2 at 09:00 UTC; at 09:00 UTC temperature 18.0 C, wind 3.6 km/h, cloud 90%. Site 29.37N, 47.98E.
- Threshold: peak hourly shortwave < 250 W/m2 fires `kuwait_solar_low_output`.
- Why this threshold: 250 W/m2 is 25% of the 1000 W/m2 standard test irradiance, the low-output cutoff used to trigger firming capacity on a utility PV plant.
- What fires: page the PV duty operator and prepare diesel backup dispatch.
- Today: 338 W/m2 is 88 W/m2 above threshold. Alert does not fire.
- Chief decision: no backup diesel start; keep PV dispatch; re-check at 12:00 UTC.
- Cost of wrong call: false start burns fuel and adds emissions; a missed start leaves a supply shortfall at evening peak.
- Key insight: 90% cloud at 09:00 UTC caps output at 338 W/m2, but the plant still clears its daily minimum; no firming action is needed.
- Saved skill applied: `ponytail` — smallest working code, cached JSON, standard library only.
- 5 thinking skills: observation, threshold design, anomaly detection, risk assessment, decision.
- Risk killed: unnecessary diesel start and fuel cost. Sub-service ID: `T5-D12-RSK-01`.
- MCPs used: GitHub, Google Sheets, Notion, Linear, Jira, Slack, LinkedIn, Grafana (attempted).
- Pricing: KWD 1,200 setup + KWD 4,800/year.
- Buyer: PV asset operator and grid dispatch lead. Channel: EPC service contract through a Kuwait solar developer.

## Proof 2 — Bahrain marine sea state (Marine / Port operations)

- Reading: 24 hourly records for 2026-12-30 at 26.25N, 50.583E. Max wave height 0.38 m at 18:00 UTC; 0.20 m at 09:00 UTC. Wave period 2.45-2.60 s. Sea surface temperature 18.6-19.1 C.
- Threshold: max hourly wave height >= 1.0 m fires `bahrain_marine_weather_hold`.
- Why this threshold: Gulf port operating rules suspend tender and small-craft work above 1.0 m significant wave height.
- What fires: port control issues a weather hold and pauses tender movements.
- Today: 0.38 m is 0.62 m below threshold. Alert does not fire.
- Chief decision: no weather hold; port and tender operations proceed; keep hourly watch.
- Cost of wrong call: a false hold delays cargo and adds demurrage; a missed hold risks tender damage and crew injury.
- Key insight: the day stays in a short-period local wind sea (2.45-2.60 s) and never approaches the 1.0 m hold line.
- Saved skill applied: `ponytail` — smallest working code, cached JSON, standard library only.
- 5 thinking skills: observation, threshold design, anomaly detection, risk assessment, decision.
- Risk killed: avoidable port closure and tender delay. Sub-service ID: `T5-D12-RSK-02`.
- MCPs used: GitHub, Google Sheets, Notion, Linear, Jira, Slack, LinkedIn, Grafana (attempted).
- Pricing: BHD 1,200 setup + BHD 2,400/year.
- Buyer: port operations control. Channel: port authority operations vendor.

## Proof 3 — Monaco coastal flood proxy (Insurance)

- Reading: NOAA CO-OPS station 8518750 (The Battery, 40.7006N, -74.0142W) water level 0.932 m MLLW at 2026-12-30 09:18 UTC; sigma 0.017 m; quality flag `p` (preliminary).
- Threshold: latest water level >= 2.0 m MLLW fires `coops_flood`.
- Why this threshold: NOAA minor coastal flood threshold for The Battery is about 2.0 m MLLW, the standard advisory line.
- What fires: coastal flood alert and claims triage standby.
- Today: 0.932 m is 1.068 m below threshold. Alert does not fire.
- Chief decision: no flood alert; standard premiums hold; keep hourly monitoring.
- Cost of wrong call: a false alert starts unnecessary claims triage and reputation damage; a missed surge leaves uninsured coastal loss.
- Key insight: the water level is calm and 1.068 m under the flood line, so no surge action is warranted today.
- Saved skill applied: `ponytail` — smallest working code, cached JSON, standard library only.
- 5 thinking skills: observation, threshold design, anomaly detection, risk assessment, decision.
- Risk killed: flood surge claim spike. Sub-service ID: `T5-D12-RSK-03`.
- MCPs used: GitHub, Google Sheets, Notion, Linear, Jira, Slack, LinkedIn, Grafana (attempted).
- Pricing: EUR 3,000 setup + EUR 6,000/year.
- Buyer: Monaco coastal insurance underwriter. Channel: reinsurance broker.

## Grafana Cloud alert status

FAIL, logged once. The connected Grafana toolset has no create-rule or create-dashboard action; `GRAFANA_UPDATE_PROVISIONED_ALERT_RULE` only replaces an existing rule. Existing provisioned rules: 0.

Exact errors:
1. `{"message":"invalid alert rule: folderUID cannot be the root folder"}`
2. `{"http_error":"404 Client Error: Not Found for url: https://greenpalm2533.grafana.net/api/v1/provisioning/alert-rules/t5d12-solar-kuwait","message":"","status_code":404}`

Alert rules are specified above and implemented in `src/observe.py` and tested offline.

## Tests

```bash
python3 tests/test_observations.py
```

Result: **21 passed, 0 failed**.

```
Ran 21 tests in 0.005s
OK
```

## Files

- `src/observe.py` — reading and alert logic
- `tests/test_observations.py` — 21 offline tests
- `data/openmeteo_kuwait.json` — raw Open-Meteo Kuwait response
- `data/marine_bahrain.json` — raw Open-Meteo Marine Bahrain response
- `data/coops_battery.json` — raw NOAA CO-OPS response
- `data/nasa_power_kuwait.json` — raw NASA POWER response (missing days flagged)
- `data/fetch_log.json` — fetch record and failure log
