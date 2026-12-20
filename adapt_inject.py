#!/usr/bin/env python3
"""Adapt upstream F_ckCensor inject.js for standalone Linux use (no companion app)."""
import sys


def adapt(src: str) -> str:
    old_dir = """    const DATA_DIR = process.platform === 'win32'
        ? require('path').join(process.env.LOCALAPPDATA || '', 'F_ckCensor')
        : require('path').join(require('os').homedir(), 'Library', 'Application Support', 'F_ckCensor');"""
    new_dir = """    const DATA_DIR = process.platform === 'win32'
        ? require('path').join(process.env.LOCALAPPDATA || '', 'F_ckCensor')
        : process.platform === 'linux'
            ? require('path').join(require('os').homedir(), '.local', 'share', 'F_ckCensor')
            : require('path').join(require('os').homedir(), 'Library', 'Application Support', 'F_ckCensor');"""
    if old_dir not in src:
        raise SystemExit("inject.js: DATA_DIR block not found (unsupported upstream version)")
    src = src.replace(old_dir, new_dir, 1)

    old_ipc = """            const info = readIpcInfo();
            if (!info) return reject(new Error('F_ckCensor не запущен'));"""
    new_ipc = """            const info = readIpcInfo();
            // Linux standalone build: no companion app, always enabled
            if (!info) return resolve({ enabled: true, likes: {}, likesRev: 1 });"""
    if old_ipc not in src:
        raise SystemExit("inject.js: IPC block not found (unsupported upstream version)")
    src = src.replace(old_ipc, new_ipc, 1)
    return src


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(f"usage: {sys.argv[0]} UPSTREAM_INJECT_JS OUT_JS")
    text = open(sys.argv[1], encoding="utf-8").read()
    open(sys.argv[2], "w", encoding="utf-8").write(adapt(text))
