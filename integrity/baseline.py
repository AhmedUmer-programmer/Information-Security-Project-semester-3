import json
from datetime import datetime, timezone
from pathlib import Path

from .hasher import hash_directory


def create_baseline(directory, output_path):
    data = {
        "algorithm": "sha256",
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": hash_directory(directory),
    }
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    return data


def load_baseline(path):
    return json.loads(Path(path).read_text())
