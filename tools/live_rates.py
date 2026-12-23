"""Derived rates from consecutive verified observations."""
import math


def derive_rates(previous, current):
    result = {
        "tokens_per_second": None,
        "steps_per_second": None,
        "seconds_per_step": None,
        "eta_seconds": None,
        "rate_status": "UNAVAILABLE",
    }

    try:
        for sample in (previous, current):
            if sample["state"] != "RUNNING_OBSERVED":
                return result
            if sample["live"] is not True:
                return result

        for key in ("run_id", "pid", "start_ticks", "boot_id"):
            if not previous[key] or previous[key] != current[key]:
                return result

        for key in ("max_optimizer_steps", "max_exposure_tokens"):
            if previous[key] != current[key]:
                return result

        fields = (
            "observed_monotonic",
            "optimizer_steps",
            "exposure_tokens",
            "max_optimizer_steps",
            "max_exposure_tokens",
        )

        for sample in (previous, current):
            for key in fields:
                value = sample[key]
                if type(value) not in (int, float):
                    return result
                if not math.isfinite(value) or value < 0:
                    return result
                if key != "observed_monotonic" and type(value) is not int:
                    return result

        elapsed = (
            current["observed_monotonic"]
            - previous["observed_monotonic"]
        )

        if not 1 <= elapsed <= 120:
            return result

        steps = (
            current["optimizer_steps"]
            - previous["optimizer_steps"]
        )

        tokens = (
            current["exposure_tokens"]
            - previous["exposure_tokens"]
        )

        if steps <= 0 or tokens <= 0:
            return result

        remaining_steps = (
            current["max_optimizer_steps"]
            - current["optimizer_steps"]
        )

        remaining_tokens = (
            current["max_exposure_tokens"]
            - current["exposure_tokens"]
        )

        if remaining_steps < 0 or remaining_tokens < 0:
            return result

        step_rate = steps / elapsed
        token_rate = tokens / elapsed

        eta = min(
            remaining_steps / step_rate,
            remaining_tokens / token_rate,
        )

        result.update(
            tokens_per_second=round(token_rate, 3),
            steps_per_second=round(step_rate, 6),
            seconds_per_step=round(elapsed / steps, 3),
            eta_seconds=round(eta, 1),
            rate_status="ESTIMATED",
        )

    except (KeyError, TypeError, ValueError, OverflowError):
        pass

    return result
