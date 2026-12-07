"""Carve complete JPEG and PDF candidates from a small raw disk image."""

import argparse
import csv
from datetime import datetime, timezone
import json
from hashlib import file_digest, sha256
from pathlib import Path
import re

SIGNATURES = {
    "jpg": (b"\xff\xd8\xff", b"\xff\xd9"),
    "pdf": (b"%PDF-", b"%%EOF"),
}


def find_candidates(image, file_types):
    for file_type in file_types:
        header, footer = SIGNATURES[file_type]
        starts = [match.start() for match in re.finditer(re.escape(header), image)]
        for start, limit in zip(starts, starts[1:] + [len(image)]):
            end = image.find(footer, start + len(header), limit)
            if end == -1:
                yield start, file_type, None
                continue
            end += len(footer)
            if file_type == "pdf":
                # Keep the line ending immediately after the PDF EOF marker.
                if image.startswith(b"\r\n", end, limit):
                    end += 2
                elif end < limit and image[end] in (10, 13):
                    end += 1
            yield start, file_type, image[start:end]


def recover(image_path, output_dir, file_types):
    if not image_path.is_file():
        raise ValueError("Choose a regular disk image file.")
    file_types = tuple(file_types)
    image = image_path.read_bytes()
    hash_before = sha256(image).hexdigest()
    started = datetime.now(timezone.utc)
    output_dir.mkdir()

    rows = []
    for offset, file_type, payload in sorted(find_candidates(image, file_types)):
        name = ""
        digest = ""
        size = ""
        status = "missing_footer"
        if payload is not None:
            name = f"recovered_{offset:08x}.{file_type}"
            (output_dir / name).write_bytes(payload)
            digest = sha256(payload).hexdigest()
            size = len(payload)
            status = "recovered"
        rows.append((offset, file_type, status, size, name, digest))
        print(f"{file_type.upper()} at byte {offset}: {status}")

    with (output_dir / "recovery_log.csv").open("w", newline="", encoding="utf-8") as log:
        writer = csv.writer(log)
        writer.writerow(("offset", "type", "status", "size_bytes", "filename", "sha256"))
        writer.writerows(rows)

    with image_path.open("rb") as source:
        hash_after = file_digest(source, "sha256").hexdigest()
    integrity = {
        "source_image": image_path.name,
        "source_size_bytes": len(image),
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "file_types": list(file_types),
        "sha256_before": hash_before,
        "sha256_after": hash_after,
        "hashes_match": hash_before == hash_after,
    }
    (output_dir / "evidence_integrity.json").write_text(
        json.dumps(integrity, indent=2) + "\n", encoding="utf-8"
    )
    print(f"SHA-256 before: {hash_before}")
    print(f"SHA-256 after:  {hash_after}")
    if hash_before != hash_after:
        raise ValueError("The disk image content changed during analysis.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path, help="New directory for the recovery results")
    parser.add_argument("--types", nargs="+", choices=SIGNATURES, default=list(SIGNATURES))
    args = parser.parse_args()
    try:
        recover(args.image, args.output, dict.fromkeys(args.types))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Recovery failed: {error}\n")


if __name__ == "__main__":
    main()

