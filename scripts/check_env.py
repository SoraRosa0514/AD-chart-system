"""检查本机环境是否与 requirements 锁定版本一致。

用法（在项目根目录）：
    .venv\\Scripts\\python.exe scripts\\check_env.py
"""
from __future__ import annotations

import importlib.metadata as md
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / "requirements.txt"
REQUIREMENTS_DEV = ROOT / "requirements-dev.txt"
EXPECTED_PY = "3.12"


def parse_pins(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        if "==" not in line:
            continue
        name, ver = line.split("==", 1)
        pins[name.strip()] = ver.strip()
    return pins


def check_pins(pins: dict[str, str], *, required: bool = True) -> bool:
    ok = True
    for name, want in pins.items():
        try:
            got = md.version(name)
        except md.PackageNotFoundError:
            got = None
        if got == want:
            print(f"[OK]   {name}=={want}")
        else:
            print(f"[FAIL] {name}=={want}  (本机: {got or '未安装'})")
            if required:
                ok = False
    return ok


def main() -> int:
    ok = True
    print(f"Python: {sys.version.split()[0]}  ({sys.executable})")
    if f"{sys.version_info.major}.{sys.version_info.minor}" != EXPECTED_PY:
        print(f"[FAIL] 需要 Python {EXPECTED_PY}.x")
        ok = False

    print("\n运行依赖：")
    ok = check_pins(parse_pins(REQUIREMENTS)) and ok

    try:
        import pytest  # noqa: F401
        print("\n开发依赖：")
        ok = check_pins(parse_pins(REQUIREMENTS_DEV)) and ok
    except ImportError:
        print("\n[提示] 未安装 pytest，跳过开发依赖检查（安装 requirements-dev.txt 即可）")

    print("\nSQLite（Python 内置 sqlite3）：", sqlite3.sqlite_version)
    con = sqlite3.connect(":memory:")
    try:
        con.execute("CREATE TABLE _t (id INTEGER PRIMARY KEY) STRICT")
        strict_ok = True
    except sqlite3.OperationalError:
        strict_ok = False
    json_ok = bool(con.execute("SELECT json_valid('{\"a\": 1}')").fetchone()[0])
    con.close()
    print(f"[{'OK' if strict_ok else 'FAIL'}]   STRICT 表")
    print(f"[{'OK' if json_ok else 'FAIL'}]   JSON 函数（json_valid）")
    if not (strict_ok and json_ok):
        ok = False

    print("\n环境检查" + ("通过" if ok else "未通过"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
