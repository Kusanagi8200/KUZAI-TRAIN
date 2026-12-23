"""Pure synthetic resource and telemetry contract; never performs live I/O."""
from tools import adapter_contract as a

SCOPE = a.SCOPE
RESOURCE_KEYS = {"scope", "observed_at", "gpu_total_mib", "gpu_free_mib",
                 "ram_total_mib", "ram_available_mib", "storage_free_mib",
                 "inference_healthy", "target_gpu_in_use", "active_training",
                 "lock_state"}
POLICY_KEYS = {"scope", "gpu_required_mib", "gpu_reserve_mib", "ram_required_mib",
               "ram_reserve_mib", "storage_required_mib", "storage_reserve_mib"}
SAMPLE_KEYS = {"scope", "run_id", "sequence", "observed_at", "state",
               "optimizer_steps", "exposure_tokens", "elapsed_seconds",
               "gpu_total_mib", "gpu_used_mib", "ram_total_mib", "ram_used_mib",
               "stop_category"}
TRANSITIONS = {"PREPARING": {"PREPARING", "RUNNING", "FAILED"},
               "RUNNING": {"RUNNING", "STOP_REQUESTED", "FINISHED", "FAILED"},
               "STOP_REQUESTED": {"STOP_REQUESTED", "FINISHED", "FAILED"},
               "FINISHED": set(), "FAILED": set()}
STOP_CATEGORIES = {"NONE", "BUDGET", "OPERATOR", "RESOURCE", "ENGINE", "COMPLETED"}


def require(condition, reason):
    a.require(condition, reason)


def bounded(value, minimum=0, maximum=10**12):
    return a.int_range(value, minimum, maximum)


def fresh(observed, now):
    return (bounded(now, 1) and bounded(observed, 1)
            and 0 <= now - observed <= a.MAX_RESOURCE_AGE_SECONDS)


def response(status, reason, **extra):
    return {"status": status, "reason": reason, **extra,
            "execution_authorized": False, "training_authorized": False,
            "training_started": False, "v87_started": False,
            "reservation_created": False, "lock_acquired": False,
            "stop_dispatched": False, "service_modified": False,
            "blind_access": False, "checkpoint_access": False}


def review_resource(snapshot, policy, *, now):
    """Review imagined capacity and contention, without acquiring any resource."""
    try:
        a.exact(snapshot, RESOURCE_KEYS, "RESOURCE_SCHEMA")
        a.exact(policy, POLICY_KEYS, "POLICY_SCHEMA")
        require(snapshot["scope"] == SCOPE and policy["scope"] == SCOPE, "SCOPE_DENIED")
        require(fresh(snapshot["observed_at"], now), "RESOURCE_STALE")
        require(all(bounded(snapshot[k], 1, 10**9)
                    for k in ("gpu_total_mib", "ram_total_mib")), "CAPACITY_INVALID")
        require(bounded(snapshot["gpu_free_mib"], 0, snapshot["gpu_total_mib"])
                and bounded(snapshot["ram_available_mib"], 0, snapshot["ram_total_mib"])
                and bounded(snapshot["storage_free_mib"], 0, 10**9), "CAPACITY_INVALID")
        require(all(bounded(policy[k], 1, 10**9) for k in POLICY_KEYS - {"scope"}),
                "POLICY_INVALID")
        require(policy["gpu_reserve_mib"] >= a.RESERVE_MIB, "GPU_RESERVE_TOO_LOW")
        require(snapshot["inference_healthy"] is True, "INFERENCE_UNHEALTHY_OR_UNKNOWN")
        require(snapshot["target_gpu_in_use"] is False, "GPU_CONTENTION_OR_UNKNOWN")
        require(snapshot["active_training"] is False, "TRAINING_ACTIVE_OR_UNKNOWN")
        require(snapshot["lock_state"] == "FREE", "LOCK_UNAVAILABLE")
        for resource, free in (("gpu", "gpu_free_mib"), ("ram", "ram_available_mib"),
                               ("storage", "storage_free_mib")):
            require(snapshot[free] >= policy[resource + "_required_mib"]
                    + policy[resource + "_reserve_mib"], resource.upper() + "_INSUFFICIENT")
    except a.Denied as error:
        return response("DENIED", str(error))
    except (TypeError, ValueError, KeyError, OverflowError, RecursionError):
        return response("DENIED", "INVALID_METADATA")
    return response("RESOURCE_REVIEW_PASS", "FIXTURE_ONLY")


def validate_sample(sample):
    a.exact(sample, SAMPLE_KEYS, "TELEMETRY_SCHEMA")
    require(sample["scope"] == SCOPE and sample["run_id"] == "fixture-0001", "SCOPE_DENIED")
    require(sample["state"] in TRANSITIONS and sample["stop_category"] in STOP_CATEGORIES,
            "LIFECYCLE_INVALID")
    require(bounded(sample["observed_at"], 1) and all(bounded(sample[k]) for k in
            ("sequence", "optimizer_steps", "exposure_tokens", "elapsed_seconds")),
            "COUNTER_INVALID")
    require(bounded(sample["gpu_total_mib"], 1, 10**9)
            and bounded(sample["gpu_used_mib"], 0, sample["gpu_total_mib"])
            and bounded(sample["ram_total_mib"], 1, 10**9)
            and bounded(sample["ram_used_mib"], 0, sample["ram_total_mib"]),
            "CAPACITY_INVALID")
    state, category = sample["state"], sample["stop_category"]
    require(state != "PREPARING" or (sample["optimizer_steps"] == 0 and sample["exposure_tokens"] == 0),
            "PREPARATION_COUNTER_INVALID")
    require((state in ("PREPARING", "RUNNING") and category == "NONE")
            or (state == "STOP_REQUESTED" and category in {"BUDGET", "OPERATOR", "RESOURCE", "ENGINE"})
            or (state == "FINISHED" and category in {"COMPLETED", "BUDGET", "OPERATOR"})
            or (state == "FAILED" and category in {"RESOURCE", "ENGINE", "OPERATOR"}),
            "STOP_CATEGORY_INVALID")


def project_telemetry(previous, current, budget, *, now):
    """Project two invented ordered samples; advise review, never dispatch stop."""
    try:
        validate_sample(previous)
        validate_sample(current)
        a.exact(budget, set(a.MAX_BUDGET), "BUDGET_SCHEMA")
        require(all(bounded(budget[k], 1, limit) for k, limit in a.MAX_BUDGET.items()),
                "BUDGET_INVALID")
        require(fresh(current["observed_at"], now), "TELEMETRY_STALE")
        require(current["sequence"] == previous["sequence"] + 1
                and current["observed_at"] >= previous["observed_at"], "TELEMETRY_ORDER")
        require(current["state"] in TRANSITIONS[previous["state"]], "LIFECYCLE_TRANSITION")
        require(all(current[k] >= previous[k] for k in
                    ("optimizer_steps", "exposure_tokens", "elapsed_seconds")), "COUNTER_REGRESSION")
        require(all(current[k] == previous[k] for k in ("gpu_total_mib", "ram_total_mib")),
                "CAPACITY_CHANGED")
    except a.Denied as error:
        return response("DENIED", str(error), stop_review_required=True)
    except (TypeError, ValueError, KeyError, OverflowError, RecursionError):
        return response("DENIED", "INVALID_METADATA", stop_review_required=True)
    reached = (current["optimizer_steps"] >= budget["optimizer_steps"]
               or current["exposure_tokens"] >= budget["exposure_tokens"]
               or current["elapsed_seconds"] >= budget["wall_seconds"]
               or current["state"] in {"STOP_REQUESTED", "FAILED"})
    projection = {k: current[k] for k in ("sequence", "state", "optimizer_steps", "exposure_tokens",
                   "elapsed_seconds", "gpu_total_mib", "gpu_used_mib", "ram_total_mib",
                   "ram_used_mib", "stop_category")}
    return response("TELEMETRY_REVIEW_PASS", "FIXTURE_ONLY",
                    stop_review_required=reached, telemetry=projection)
