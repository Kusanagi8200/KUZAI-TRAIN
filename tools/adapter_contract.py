"""Synthetic reference validator for the planned MINI-KUZAI adapter contract.

Pure in-memory metadata review only. No filesystem, runtime, subprocess,
network, environment or scientific execution interface is provided.
"""
import hashlib
import json

SCOPE = "SYNTHETIC_CPU_FIXTURE_ONLY"
PROJECT = "Mini-Kuzai"
VERSION = "FIXTURE-001"
SOURCE = "a" * 40
PROTOCOL = "b" * 64
DATA_MANIFEST = "c" * 64
CHECKPOINT = "d" * 64
ENTRYPOINT = "FIXTURE_NATIVE_TRAINER"
MAX_BUDGET = {"optimizer_steps": 5, "exposure_tokens": 100, "wall_seconds": 60}
RESERVE_MIB = 1024
MAX_PERMIT_SECONDS = 120
MAX_RESOURCE_AGE_SECONDS = 30

REQUEST_KEYS = {"schema_version", "scope", "project", "scientific_step", "request_id",
                "operation", "source_commit", "protocol_sha256", "data_manifest_sha256",
                "entrypoint_id", "budget", "checkpoint_sha256", "execution_requested"}
EVIDENCE_KEYS = {"schema_version", "scope", "project", "permit", "permit_sha256",
                 "start_receipt", "start_receipt_sha256", "source", "resource", "checkpoint",
                 "active_lock", "previously_consumed"}
PERMIT_KEYS = {"scope", "issuer", "request_sha256", "issued_at", "expires_at",
               "training_authorized", "status"}
RECEIPT_KEYS = {"scope", "project", "request_sha256", "status"}
SOURCE_KEYS = {"source_commit", "protocol_sha256", "data_manifest_sha256", "entrypoint_id"}
RESOURCE_KEYS = {"observed_at", "total_mib", "free_mib", "required_mib", "reserve_mib", "exclusive"}


class Denied(RuntimeError):
    pass


def require(condition, code):
    if not condition:
        raise Denied(code)


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                         allow_nan=False).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def exact(value, keys, code):
    require(type(value) is dict and set(value) == keys, code)


def int_range(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def request_digest(request):
    return canonical_digest(request)


def validate_request(request):
    exact(request, REQUEST_KEYS, "REQUEST_SCHEMA")
    require(type(request["schema_version"]) is int and request["schema_version"] == 1
            and request["scope"] == SCOPE and request["project"] == PROJECT,
            "REQUEST_IDENTITY")
    require(request["scientific_step"] == VERSION, "SCIENTIFIC_STEP_DENIED")
    require(type(request["request_id"]) is str and len(request["request_id"]) == 12
            and request["request_id"].startswith("fixture-")
            and request["request_id"][8:].isascii() and request["request_id"][8:].isdigit(),
            "REQUEST_ID")
    require(request["operation"] in ("REVIEW_START", "REVIEW_RESUME")
            and request["execution_requested"] is False, "EXECUTION_DENIED")
    require(request["source_commit"] == SOURCE and request["protocol_sha256"] == PROTOCOL
            and request["data_manifest_sha256"] == DATA_MANIFEST
            and request["entrypoint_id"] == ENTRYPOINT, "SOURCE_SCOPE")
    budget = request["budget"]
    exact(budget, set(MAX_BUDGET), "BUDGET_SCHEMA")
    require(all(int_range(budget[k], 1, limit) for k, limit in MAX_BUDGET.items()),
            "BUDGET_EXCEEDED")
    checkpoint = request["checkpoint_sha256"]
    require((request["operation"] == "REVIEW_START" and checkpoint is None)
            or (request["operation"] == "REVIEW_RESUME" and checkpoint == CHECKPOINT),
            "CHECKPOINT_SCOPE")


def validate_evidence(request, evidence, now):
    exact(evidence, EVIDENCE_KEYS, "EVIDENCE_SCHEMA")
    require(type(evidence["schema_version"]) is int and evidence["schema_version"] == 1
            and evidence["scope"] == SCOPE and evidence["project"] == PROJECT,
            "EVIDENCE_IDENTITY")
    require(int_range(now, 1, 10**12), "CLOCK_INVALID")
    digest = request_digest(request)

    permit = evidence["permit"]
    exact(permit, PERMIT_KEYS, "PERMIT_SCHEMA")
    require(permit["scope"] == SCOPE and permit["issuer"] == "FIXTURE_OPERATOR"
            and permit["status"] == "FIXTURE_REVIEW_ONLY"
            and permit["training_authorized"] is False,
            "PERMIT_SCOPE")
    require(permit["request_sha256"] == digest
            and evidence["permit_sha256"] == canonical_digest(permit),
            "PERMIT_BINDING")
    issued, expires = permit["issued_at"], permit["expires_at"]
    require(int_range(issued, 1, 10**12) and int_range(expires, 1, 10**12)
            and issued <= now < expires and 0 < expires - issued <= MAX_PERMIT_SECONDS,
            "PERMIT_EXPIRED_OR_INVALID")
    require(evidence["previously_consumed"] is False, "REPLAY_DENIED")

    receipt = evidence["start_receipt"]
    exact(receipt, RECEIPT_KEYS, "RECEIPT_SCHEMA")
    require(receipt["scope"] == SCOPE and receipt["project"] == PROJECT
            and receipt["status"] == "FIXTURE_NOT_PUBLISHED"
            and receipt["request_sha256"] == digest
            and evidence["start_receipt_sha256"] == canonical_digest(receipt),
            "RECEIPT_BINDING")

    source = evidence["source"]
    exact(source, SOURCE_KEYS, "SOURCE_SCHEMA")
    require(all(source[k] == request[k] for k in SOURCE_KEYS), "SOURCE_MISMATCH")
    require(evidence["active_lock"] is False, "LOCK_ACTIVE")

    resource = evidence["resource"]
    exact(resource, RESOURCE_KEYS, "RESOURCE_SCHEMA")
    require(int_range(resource["observed_at"], 1, 10**12)
            and 0 <= now - resource["observed_at"] <= MAX_RESOURCE_AGE_SECONDS,
            "RESOURCE_STALE")
    require(int_range(resource["total_mib"], 1, 10**7)
            and int_range(resource["free_mib"], 0, resource["total_mib"])
            and int_range(resource["required_mib"], 1, resource["total_mib"])
            and type(resource["reserve_mib"]) is int and resource["reserve_mib"] == RESERVE_MIB,
            "RESOURCE_INVALID")
    require(resource["exclusive"] is True, "RESOURCE_NOT_EXCLUSIVE")
    require(resource["free_mib"] >= resource["required_mib"] + resource["reserve_mib"],
            "RESOURCE_INSUFFICIENT")

    checkpoint = evidence["checkpoint"]
    if request["operation"] == "REVIEW_START":
        require(checkpoint is None, "CHECKPOINT_UNEXPECTED")
    else:
        exact(checkpoint, {"scope", "sha256", "identity_verified"}, "CHECKPOINT_SCHEMA")
        require(checkpoint["scope"] == SCOPE and checkpoint["identity_verified"] is True
                and checkpoint["sha256"] == request["checkpoint_sha256"],
                "CHECKPOINT_MISMATCH")


def review(request, evidence, *, now):
    """Return bounded synthetic review result; success never grants execution."""
    try:
        validate_request(request)
        validate_evidence(request, evidence, now)
    except Denied as error:
        status, reason = "DENIED", str(error)
    except (TypeError, ValueError, KeyError, OverflowError, RecursionError):
        status, reason = "DENIED", "INVALID_METADATA"
    else:
        status, reason = "METADATA_REVIEW_PASS", "FIXTURE_ONLY"
    return {"status": status, "reason": reason, "execution_authorized": False,
            "training_authorized": False, "training_started": False, "v87_started": False,
            "blind_access": False, "checkpoint_access": False}
