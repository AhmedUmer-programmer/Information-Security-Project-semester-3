# File Integrity Verification and Tamper Detection using SHA-256

A Python command-line tool that detects changes to files. It calculates SHA-256 hashes, saves them as a trusted baseline, and later reports which files were modified, missing, new or renamed. Built for the 3rd-semester Information Security course (BS AI).

The project is for use on test data in an authorized local or virtual lab.

## Features

- Hash one file or a whole folder with SHA-256
- Create a baseline (a JSON file of trusted hashes)
- Verify a folder against the baseline and report MODIFIED, MISSING, NEW and RENAMED files
- Exit code 0 when everything matches and 1 when changes are found, so it works in scripts
- Optional signed baseline using an Ed25519 key pair (OpenSSL)
- Human-readable change report saved to a text file
- Scheduled checks with cron

## Requirements

- Python 3.10 or newer (only the standard library is used)
- OpenSSL 3.0 or newer (only for the signing feature)

## Usage

Hash a file or a folder:

    python3 -m integrity hash testdata/notes.txt
    python3 -m integrity hash testdata

Create a baseline. Keep it outside the folder you are checking:

    python3 -m integrity baseline testdata -o ~/secure-baseline/baseline.json

Verify the folder against the baseline and save a report:

    python3 -m integrity verify testdata -b ~/secure-baseline/baseline.json --report report.txt

Sign the baseline and verify with the signature check:

    python3 -m integrity sign ~/secure-baseline/baseline.json --key ~/secure-keys/private.pem --sig ~/secure-baseline/baseline.sig
    python3 -m integrity verify testdata -b ~/secure-baseline/baseline.json --sig ~/secure-baseline/baseline.sig --pubkey ~/secure-keys/public.pem

Exit codes for verify: 0 = no changes, 1 = changes found, 2 = bad arguments, 3 = signature check failed.

## How changes are detected

- MODIFIED: the path is in the baseline and in the folder, but the hash is different.
- MISSING: the path is in the baseline but not in the folder.
- NEW: the path is in the folder but not in the baseline.
- RENAMED: one path is missing and another is new, and both have the same hash.

## Tests

    python3 -m unittest discover -s tests -t . -v

The tests cover a known SHA-256 value, repeatable hashes, unchanged files, and modified, missing, new and renamed files.

## What hashes can and cannot do

- Integrity: any change to a file, even one bit, gives a completely different hash, so tampering is detected.
- Confidentiality: a hash does not hide or protect the file contents.
- Authenticity: a hash has no secret key, so it cannot prove who made a file or a baseline. An attacker who can change a file and also rebuild the baseline will fool the tool.
- Collisions: no collision is known for SHA-256. MD5 and SHA-1 are broken, so they are not used.

## Protecting the baseline

1. Store the baseline outside the monitored folder and make it read-only (chmod 400).
2. Keep a copy on separate media, such as a USB drive.
3. Sign the baseline with a private key that is kept away from the monitored machine. Without the private key, an attacker cannot create a valid signature, so a replaced baseline is detected.

## Project structure

    integrity/
        hasher.py      SHA-256 for a file and a folder
        baseline.py    save and load the baseline
        verifier.py    compare and build the report
        signing.py     sign and verify the baseline (OpenSSL)
        cli.py         command-line commands
    tests/             unit tests
    testdata/          sample files for demos

## Limitations

- Symbolic links are skipped.
- The tool detects changes only when it runs, so use cron for regular checks.
- Signing depends on the private key staying secret.
