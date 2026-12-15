import hashlib
from pathlib import Path

CHUNK_SIZE = 64 * 1024


def hash_file(path):
    """Return the SHA-256 hash of one file as a hex string."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def hash_directory(directory):
    """Return {relative_path: {"sha256": ..., "size": ...}} for every file."""
    root = Path(directory).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"{directory} is not a folder")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            rel = path.relative_to(root).as_posix()
            result[rel] = {
                "sha256": hash_file(path),
                "size": path.stat().st_size,
            }
    return result
