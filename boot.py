"""Minimal runtime bootstrapper."""
import base64
import io
import os
import sys
import tarfile
import urllib.request


def _safe_extract(tf: tarfile.TarFile, dest: str) -> None:
    base = os.path.realpath(dest)
    for m in tf.getmembers():
        if m.issym() or m.islnk() or m.isdev():
            continue
        target = os.path.realpath(os.path.join(base, m.name))
        if not (target == base or target.startswith(base + os.sep)):
            raise RuntimeError("invalid archive")
        tf.extract(m, base)


def main() -> None:
    url = (os.environ.get("BUNDLE_URL") or "").strip()
    token = (os.environ.get("BUILD_TOKEN") or "").strip()
    if not url or not token:
        sys.exit(1)

    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {token}", "User-Agent": "ff-boot/1.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()

    dest = os.path.dirname(os.path.abspath(__file__))
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        _safe_extract(tf, dest)

    logo_b64 = (os.environ.get("BRAND_LOGO_B64") or "").strip()
    if logo_b64:
        static_dir = os.path.join(dest, "static")
        os.makedirs(static_dir, exist_ok=True)
        with open(os.path.join(static_dir, "logo.jpg"), "wb") as f:
            f.write(base64.b64decode(logo_b64))


if __name__ == "__main__":
    main()
