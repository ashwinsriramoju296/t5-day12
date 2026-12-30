import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import observe as o


class TestKuwaitSolar(unittest.TestCase):
    def test_kuwait_24_hourly_records(self):
        rows = o.kuwait_series()
        self.assertEqual(len(rows), 24)

    def test_kuwait_peak_value(self):
        peak = o.kuwait_peak()
        self.assertAlmostEqual(peak["shortwave_w_m2"], 338.0)
        self.assertEqual(peak["time"], "2026-12-30T09:00")

    def test_kuwait_reading_at_09_utc(self):
        r = o.kuwait_at("2026-12-30T09:00")
        self.assertAlmostEqual(r["temp_c"], 18.0)
        self.assertAlmostEqual(r["wind_kmh"], 3.6)
        self.assertEqual(r["cloud_pct"], 90)

    def test_kuwait_alert_does_not_fire(self):
        self.assertFalse(o.kuwait_alert(250.0))

    def test_kuwait_margin_positive(self):
        self.assertGreater(o.kuwait_peak()["shortwave_w_m2"] - 250.0, 0)

    def test_kuwait_alert_would_fire_below_threshold(self):
        self.assertTrue(o.kuwait_alert(400.0))


class TestBahrainMarine(unittest.TestCase):
    def test_bahrain_24_hourly_records(self):
        self.assertEqual(len(o.bahrain_series()), 24)

    def test_bahrain_max_wave(self):
        self.assertAlmostEqual(o.bahrain_stats()["max_wave_m"], 0.38)

    def test_bahrain_wave_at_09_utc(self):
        row = [r for r in o.bahrain_series() if r["time"] == "2026-12-30T09:00"][0]
        self.assertAlmostEqual(row["wave_m"], 0.2)

    def test_bahrain_sst_range(self):
        s = o.bahrain_stats()
        self.assertAlmostEqual(s["min_sst_c"], 18.6)
        self.assertAlmostEqual(s["max_sst_c"], 19.1)

    def test_bahrain_alert_does_not_fire(self):
        self.assertFalse(o.bahrain_alert(1.0))

    def test_bahrain_margin_positive(self):
        self.assertGreater(1.0 - o.bahrain_stats()["max_wave_m"], 0)

    def test_bahrain_alert_would_fire_at_lower_threshold(self):
        self.assertTrue(o.bahrain_alert(0.25))


class TestMonacoCoastal(unittest.TestCase):
    def test_coops_station(self):
        r = o.coops_reading()
        self.assertEqual(r["station"], "8518750")
        self.assertEqual(r["name"], "The Battery")

    def test_coops_reading_value_and_time(self):
        r = o.coops_reading()
        self.assertAlmostEqual(r["water_level_m"], 0.932)
        self.assertEqual(r["time_utc"], "2026-12-30 09:18")

    def test_coops_sigma_and_quality(self):
        r = o.coops_reading()
        self.assertAlmostEqual(r["sigma_m"], 0.017)
        self.assertEqual(r["quality"], "p")

    def test_coops_alert_does_not_fire(self):
        self.assertFalse(o.coops_alert(2.0))

    def test_coops_margin_positive(self):
        self.assertGreater(2.0 - o.coops_reading()["water_level_m"], 0)

    def test_coops_alert_would_fire_at_lower_threshold(self):
        self.assertTrue(o.coops_alert(0.9))


class TestNasaPowerGap(unittest.TestCase):
    def test_power_missing_days_flagged(self):
        p = o.load_json("nasa_power_kuwait.json")["properties"]["parameter"]
        self.assertEqual(p["ALLSKY_SFC_SW_DWN"]["20261230"], -999.0)
        self.assertEqual(p["ALLSKY_SFC_SW_DWN"]["20261229"], -999.0)

    def test_power_latest_valid_day(self):
        self.assertEqual(o.power_latest_valid()["ALLSKY_SFC_SW_DWN"]["latest_valid_day"], "20261225")


if __name__ == "__main__":
    unittest.main(verbosity=2)
