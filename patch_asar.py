#!/usr/bin/env python3
"""Apply F_ckCensor inject.js to a Yandex Music app.asar (Linux port of asarpatch.Build).

Based on internal/asarpatch/asarpatch.go from S4YN3X/F_ckCensor (MIT).
"""
import hashlib
import json
import struct
import sys

MARKER = b"/* FkCensor patched */"
BLOCK = 4 * 1024 * 1024  # 4 MB ASAR integrity block size


def split_asar(data):
    if len(data) < 16:
        raise ValueError("file too small")
    _, _, _, json_size = struct.unpack("<IIII", data[:16])
    padded = (json_size + 3) & ~3
    if 16 + padded > len(data):
        raise ValueError("invalid header size")
    return data[16:16 + json_size], data[16 + padded:]


def write_asar(header_json, file_data):
    padded = (len(header_json) + 3) & ~3
    inner = padded + 4
    outer = inner + 4
    out = bytearray()
    out += struct.pack("<IIII", 4, outer, inner, len(header_json))
    out += header_json
    out += b"\x00" * (padded - len(header_json))
    out += file_data
    return bytes(out)


def integrity(content):
    return {
        "algorithm": "SHA256",
        "hash": hashlib.sha256(content).hexdigest(),
        "blockSize": BLOCK,
        "blocks": [
            hashlib.sha256(content[i:i + BLOCK]).hexdigest()
            for i in range(0, len(content), BLOCK)
        ] or [hashlib.sha256(b"").hexdigest()],
    }


def find_entry(tree, path):
    parts = [p for p in path.lstrip("./").split("/") if p]
    node = tree
    for part in parts:
        node = node["files"][part]
    return node


def read_entry(header, file_data, path):
    entry = find_entry(header, path)
    off = int(entry["offset"])
    return file_data[off:off + entry["size"]]


def update_tree(node, target_off, delta, new_size, new_content):
    if isinstance(node, dict):
        if "offset" in node and isinstance(node["offset"], str):
            off = int(node["offset"])
            if off == target_off:
                node["size"] = new_size
                node["integrity"] = integrity(new_content)
            elif off > target_off:
                node["offset"] = str(off + delta)
        for v in node.values():
            if isinstance(v, dict):
                update_tree(v, target_off, delta, new_size, new_content)


def main(asar_path, inject_path):
    raw = open(asar_path, "rb").read()
    header_json, file_data = split_asar(raw)
    if MARKER in file_data:
        raise SystemExit("already patched; restore the original app.asar first")
    header = json.loads(header_json)
    pkg = json.loads(read_entry(header, file_data, "package.json"))
    main_rel = pkg.get("main", "./index.js").lstrip("./")
    entry = find_entry(header, main_rel)
    off = int(entry["offset"])
    size = entry["size"]
    orig = file_data[off:off + size]
    inject = open(inject_path, "rb").read()
    new_content = orig + b"\n" + inject + b"\n"
    new_file_data = file_data[:off] + new_content + file_data[off + size:]
    delta = len(new_content) - size
    update_tree(header, off, delta, len(new_content), new_content)
    new_header = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    patched = write_asar(new_header, new_file_data)
    with open(asar_path, "wb") as f:
        f.write(patched)
    print(f"patched {main_rel}: {size} -> {len(new_content)} bytes; asar {len(raw)} -> {len(patched)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(f"usage: {sys.argv[0]} APP_ASAR INJECT_JS")
    main(sys.argv[1], sys.argv[2])
