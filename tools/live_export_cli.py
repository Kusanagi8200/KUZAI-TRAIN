"""Read-only training telemetry export entrypoint."""
import json
from pathlib import Path
from tools.live_guard import guarded_export


def main():
    payload = guarded_export(
        Path("/root/Mini-Kuzai/runs/v62-margin-001"),
        Path("/var/lib/kuzai-train-export"),
    )
    print(json.dumps({
        "state": payload["observation"]["state"],
        "live": payload["observation"]["live"],
        "training_authority": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
