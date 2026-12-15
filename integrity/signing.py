import subprocess


def sign_baseline(baseline_path, sig_path, private_key_path):
    """Sign the baseline file with an Ed25519 private key (uses OpenSSL)."""
    subprocess.run(
        ["openssl", "pkeyutl", "-sign", "-rawin",
         "-inkey", str(private_key_path),
         "-in", str(baseline_path), "-out", str(sig_path)],
        check=True)


def verify_signature(baseline_path, sig_path, public_key_path):
    """Return True only if the signature matches the baseline file."""
    result = subprocess.run(
        ["openssl", "pkeyutl", "-verify", "-rawin", "-pubin",
         "-inkey", str(public_key_path),
         "-in", str(baseline_path), "-sigfile", str(sig_path)],
        capture_output=True, text=True)
    return result.returncode == 0
