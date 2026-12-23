import unittest

from tools.live_rates import derive_rates


class LiveRatesTests(unittest.TestCase):

    def setUp(self):
        self.previous = {
            "state": "RUNNING_OBSERVED",
            "live": True,
            "run_id": "synthetic-run",
            "pid": 1234,
            "start_ticks": 100,
            "boot_id": "synthetic-boot",
            "observed_monotonic": 100,
            "optimizer_steps": 10,
            "exposure_tokens": 1000,
            "max_optimizer_steps": 100,
            "max_exposure_tokens": 10000,
        }

        self.current = dict(
            self.previous,
            observed_monotonic=110,
            optimizer_steps=15,
            exposure_tokens=1500,
        )

    def rates(self, **changes):
        return derive_rates(
            self.previous,
            dict(self.current, **changes),
        )

    def test_rates(self):
        d = self.rates()
        self.assertEqual(d["tokens_per_second"], 50)
        self.assertEqual(d["steps_per_second"], 0.5)
        self.assertEqual(d["seconds_per_step"], 2)
        self.assertEqual(d["rate_status"], "ESTIMATED")

    def test_eta(self):
        self.assertEqual(self.rates()["eta_seconds"], 170)

    def test_other_run(self):
        self.assertIsNone(self.rates(run_id="other")["eta_seconds"])

    def test_pid_changed(self):
        self.assertIsNone(self.rates(pid=5678)["eta_seconds"])

    def test_pid_reused(self):
        self.assertIsNone(self.rates(start_ticks=200)["eta_seconds"])

    def test_boot_changed(self):
        self.assertIsNone(self.rates(boot_id="other")["eta_seconds"])

    def test_historical(self):
        self.assertIsNone(self.rates(state="HISTORICAL")["eta_seconds"])

    def test_not_live(self):
        self.assertIsNone(self.rates(live=False)["eta_seconds"])

    def test_no_progress(self):
        self.assertIsNone(self.rates(optimizer_steps=10)["eta_seconds"])

    def test_counter_regression(self):
        self.assertIsNone(self.rates(exposure_tokens=999)["eta_seconds"])

    def test_stale_interval(self):
        self.assertIsNone(self.rates(observed_monotonic=300)["eta_seconds"])

    def test_zero_interval(self):
        self.assertIsNone(self.rates(observed_monotonic=100)["eta_seconds"])

    def test_budget_changed(self):
        self.assertIsNone(self.rates(max_optimizer_steps=200)["eta_seconds"])

    def test_budget_exceeded(self):
        self.assertIsNone(self.rates(optimizer_steps=101)["eta_seconds"])

    def test_invalid_number(self):
        self.assertIsNone(
            self.rates(observed_monotonic=float("nan"))["eta_seconds"]
        )

    def test_missing_previous(self):
        self.assertIsNone(derive_rates(None, self.current)["eta_seconds"])

    def test_budget_reached(self):
        self.assertEqual(
            self.rates(optimizer_steps=100)["eta_seconds"], 0
        )
