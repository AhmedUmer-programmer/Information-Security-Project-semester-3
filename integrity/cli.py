import argparse
from pathlib import Path

from .baseline import create_baseline, load_baseline
from .hasher import hash_file, hash_directory
from .signing import sign_baseline, verify_signature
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


def cmd_sign(args):
    sign_baseline(args.baseline, args.sig, args.key)
    print(f"Baseline signed. Signature saved to {args.sig}")
    return 0


def cmd_verify(args):
    if args.sig or args.pubkey:
        if not (args.sig and args.pubkey):
            print("Error: use --sig and --pubkey together")
            return 2
        if verify_signature(args.baseline, args.sig, args.pubkey):
            print("Signature OK: the baseline is authentic.")
        else:
            print("SIGNATURE CHECK FAILED: the baseline was changed or was "
                  "not signed by the key owner. Do not trust it.")
            return 3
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
    p.add_argument("--sig", help="signature file of the baseline")
    p.add_argument("--pubkey", help="public key used to check the signature")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("sign", help="sign a baseline with a private key")
    p.add_argument("baseline")
    p.add_argument("--key", required=True, help="private key file")
    p.add_argument("--sig", required=True, help="where to save the signature")
    p.set_defaults(func=cmd_sign)

    args = parser.parse_args(argv)
    return args.func(args)
