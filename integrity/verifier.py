def compare(old_files, new_files):
    old_paths = set(old_files)
    new_paths = set(new_files)

    modified = sorted(
        p for p in old_paths & new_paths
        if old_files[p]["sha256"] != new_files[p]["sha256"]
    )
    missing = sorted(old_paths - new_paths)
    added = sorted(new_paths - old_paths)

    # Renamed: missing at the old path, new at another path, same hash.
    renamed = []
    missing_by_hash = {}
    for p in missing:
        missing_by_hash.setdefault(old_files[p]["sha256"], []).append(p)
    for p in list(added):
        candidates = missing_by_hash.get(new_files[p]["sha256"])
        if candidates:
            old_path = candidates.pop(0)
            renamed.append((old_path, p))
            missing.remove(old_path)
            added.remove(p)

    clean = not (modified or missing or added or renamed)
    return {"modified": modified, "missing": missing, "added": added,
            "renamed": renamed, "clean": clean}


def format_report(result):
    lines = ["INTEGRITY REPORT", "================"]
    for p in result["modified"]:
        lines.append(f"[MODIFIED] {p}")
    for p in result["missing"]:
        lines.append(f"[MISSING]  {p}")
    for p in result["added"]:
        lines.append(f"[NEW]      {p}")
    for old, new in result["renamed"]:
        lines.append(f"[RENAMED]  {old} -> {new}")
    if result["clean"]:
        lines.append("OK: no changes found. All files match the baseline.")
    else:
        total = (len(result["modified"]) + len(result["missing"])
                 + len(result["added"]) + len(result["renamed"]))
        lines.append(f"CHANGES FOUND: {total} difference(s).")
    return "\n".join(lines)
