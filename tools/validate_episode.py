#!/usr/bin/env python3
"""Validate a Fiqh in Motion episode before voice recording or rendering.

The validator is intentionally dependency-free. It checks the parts that can be
verified from source files and leaves source/reviewer approval as explicit open
items. Exit status is non-zero when an episode has an error.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path


TOKEN = re.compile(r"[\wÀ-ÿ'-]+", re.UNICODE)
REQUIRED = ("lines.json", "episode.json", "waktu.py", "adegan.py", "susun.py", "kartu-sumber.md")


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text.replace("|", " "))


def normalized_words(values: list[str]) -> list[str]:
    """Normalize punctuation and case while keeping word order significant."""
    return [re.sub(r"[^\wÀ-ÿ'-]", "", value, flags=re.UNICODE).casefold() for value in values]


def check_episode(root: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    info: list[str] = []

    for name in REQUIRED:
        if not (root / name).is_file():
            errors.append(f"berkas wajib tidak ada: {name}")
    waktu_file = root / "suara" / "waktu.json"
    if not waktu_file.is_file():
        errors.append("berkas wajib tidak ada: suara/waktu.json")
    if errors:
        return {"episode": root.name, "ok": False, "errors": errors, "warnings": warnings, "info": info}

    try:
        lines = json.loads((root / "lines.json").read_text(encoding="utf-8"))
        episode = json.loads((root / "episode.json").read_text(encoding="utf-8"))
        timing = json.loads(waktu_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"JSON tidak valid: {exc}")
        return {"episode": root.name, "ok": False, "errors": errors, "warnings": warnings, "info": info}

    if not all(isinstance(data, dict) for data in (lines, episode, timing)):
        return dict(episode=root.name, ok=False, errors=["Root JSON harus object"], warnings=[], info=[])
    line_map = lines.get("lines")
    order = lines.get("urutan")
    voices = lines.get("voices")
    if not isinstance(line_map, dict):
        errors.append("lines.json.lines harus berupa object")
        line_map = {}
    if not isinstance(order, list) or not order or not all(isinstance(k, str) and k for k in order):
        errors.append("lines.json.urutan harus berupa list yang tidak kosong")
        order = []
    if not isinstance(voices, dict) or not voices:
        errors.append("lines.json.voices harus berupa object yang tidak kosong")
        voices = {}

    if set(line_map) != set(order):
        errors.append("Daftar dialog dan urutan berbeda")
    unknown = [key for key in order if key not in line_map]
    if unknown:
        errors.append("urutan memuat dialog yang tidak ada: " + ", ".join(unknown))
    duplicated = sorted({key for key in order if order.count(key) > 1})
    if duplicated:
        errors.append("dialog berulang di urutan: " + ", ".join(duplicated))

    for key in order:
        if not isinstance(line_map.get(key), str):
            errors.append(f"dialog {key} harus berupa string")
            continue
        if key[0] not in voices:
            errors.append(f"Profil suara hilang untuk {key}")
        if key not in timing:
            errors.append(f"timing suara hilang untuk {key}")
            continue
        words = timing[key].get("words") if isinstance(timing[key], dict) else None
        if not isinstance(words, list) or not words:
            errors.append(f"timing {key}.words harus berupa list yang tidak kosong")
            continue
        expected = tokens(line_map.get(key, ""))
        actual = [str(row[0]) for row in words if isinstance(row, list) and len(row) >= 3]
        if len(actual) != len(expected):
            errors.append(f"jumlah kata {key} berbeda: lines={len(expected)}, waktu={len(actual)}")
        elif normalized_words(actual) != normalized_words(expected):
            errors.append(f"urutan atau ejaan kata {key} berbeda antara lines.json dan waktu.json")
        previous_end = 0.0
        for index, row in enumerate(words):
            if not isinstance(row, list) or len(row) < 3:
                errors.append(f"timing {key}[{index}] harus [kata, mulai, selesai]")
                continue
            try:
                start, end = float(row[1]), float(row[2])
            except (TypeError, ValueError):
                errors.append(f"timing {key}[{index}] punya angka waktu yang tidak valid")
                continue
            if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end):
                errors.append(f"timing {key}[{index}] rentang waktu tidak valid")
            if start < previous_end:
                errors.append(f"timing {key} tidak berurutan pada kata ke-{index + 1}")

            previous_end = end

    # Syntax only, without importing Blender.
    try:
        compile((root / "waktu.py").read_text(encoding="utf-8"), str(root / "waktu.py"), "exec")
        compile((root / "adegan.py").read_text(encoding="utf-8"), str(root / "adegan.py"), "exec")
        compile((root / "susun.py").read_text(encoding="utf-8"), str(root / "susun.py"), "exec")
    except SyntaxError as exc:
        errors.append(f"syntax error: {exc}")

    # Execute the timeline command because it is the canonical source of shot timing.
    try:
        run = subprocess.run([sys.executable, "waktu.py"], cwd=root, text=True, capture_output=True, timeout=20)
        if run.returncode:
            errors.append("waktu.py gagal dijalankan: " + (run.stderr.strip() or run.stdout.strip()))
        else:
            end_line = next((line for line in run.stdout.splitlines() if line.startswith("END ")), "")
            if end_line:
                duration = float(end_line.split()[1])
                info.append(f"durasi timeline {duration:.2f} detik")
                if not 35 <= duration <= 45:
                    warnings.append(f"durasi {duration:.2f} detik di luar target 35–45 detik")
            else:
                warnings.append("waktu.py tidak mencetak baris END")
    except (OSError, subprocess.TimeoutExpired) as exc:
        errors.append(f"tidak bisa menjalankan waktu.py: {exc}")

    if not isinstance(episode.get("sumber"), dict):
        errors.append("episode.json.sumber harus berupa object")
    if not episode.get("hadis"):
        warnings.append("episode.json.hadis kosong")
    if "Keputusan reviewer:" not in (root / "kartu-sumber.md").read_text(encoding="utf-8"):
        warnings.append("kartu-sumber.md belum memuat ruang keputusan reviewer")
    else:
        card = (root / "kartu-sumber.md").read_text(encoding="utf-8")
        if re.search(r"Keputusan reviewer:\s*(?:$|_+)", card, re.MULTILINE):
            warnings.append("keputusan reviewer masih kosong")
    info.append(f"{len(order)} dialog, {len(voices)} profil suara")
    info.append("suara fisik tidak dimuat di repo" if not list((root / "suara").glob("*.wav")) else "berkas suara tersedia")
    return {"episode": root.name, "ok": not errors, "errors": errors, "warnings": warnings, "info": info}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path, nargs="+", help="folder episode atau beberapa folder episode")
    parser.add_argument("--json", action="store_true", help="cetak laporan JSON")
    args = parser.parse_args()
    reports = [check_episode(path.resolve()) for path in args.episode]
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            status = "OK" if report["ok"] else "GAGAL"
            print(f"[{status}] {report['episode']}")
            for item in report["info"]:
                print("  info: " + item)
            for item in report["warnings"]:
                print("  peringatan: " + item)
            for item in report["errors"]:
                print("  error: " + item)
    return 0 if all(report["ok"] for report in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
