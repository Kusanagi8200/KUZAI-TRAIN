"""Conservative training state correlation."""


def correlate(*, manifest_state, process_verified,
              lock_present, source_verified,
              temporal_verified, metrics_fresh):
    if manifest_state == "STOPPED" and lock_present is False:
        return "HISTORICAL"

    if manifest_state != "RUNNING":
        return "UNKNOWN"

    if not all(value is True for value in (
        process_verified,
        lock_present,
        source_verified,
        temporal_verified,
    )):
        return "UNVERIFIED"

    if metrics_fresh is not True:
        return "PROCESS_VERIFIED_METRICS_UNCONFIRMED"

    return "RUNNING_OBSERVED"
