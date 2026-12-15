import argparse
from pathlib import Path

from .baseline import create_baseline, load_baseline
from .hasher import hash_file, hash_directory
from .verifier import compare, format_report


def cmd_hash(args):
    target = Path(args.path)
    if target.is_file():
        print(f"{hash_file(target)}  {target}")
    elif target.is_dir():
        for rel, info in hash_directory(target).items():
            print(f"{info['sha256']}  {rel}")
    else:
        print(f"Error: {target} does not exist")
        return 2
    return 0


def cmd_baseline(args):
    data = create_baseline(args.directory, args.output)
    print(f"Baseline saved to {args.output} ({len(data['files'])} files)")
    return 0


def cmd_verify(args):
    baseline = load_baseline(args.baseline)
    current = hash_directory(args.directory)
    result = compare(baseline["files"], current)
    report = format_report(result)
    print(report)
    if args.report:
        Path(args.report).write_text(report + "\n")
    return 0 if result["clean"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="integrity", description="SHA-256 file integrity checker")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("hash", help="hash one file or a whole folder")
    p.add_argument("path")
    p.set_defaults(func=cmd_hash)

    p = sub.add_parser("baseline", help="create a trusted baseline")
    p.add_argument("directory")
    p.add_argument("-o", "--output", required=True)
    p.set_defaults(func=cmd_baseline)

    p = sub.add_parser("verify", help="compare a folder with a baseline")
    p.add_argument("directory")
    p.add_argument("-b", "--baseline", required=True)
    p.add_argument("--report", help="also save the report to a text file")
    p.set_defaults(func=cmd_verify)

    args = parser.parse_args(argv)
    return args.func(args)
