"""应用工厂：老年痴呆量表输入系统（环境验证用最小骨架）。"""
from __future__ import annotations

import platform
import sqlite3
from importlib.metadata import version
from pathlib import Path

from flask import Flask, jsonify, render_template


def _environment_info() -> dict[str, str]:
    return {
        "python_version": platform.python_version(),
        "flask_version": version("Flask"),
        "jinja2_version": version("Jinja2"),
        "sqlite_version": sqlite3.sqlite_version,
    }


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=str(Path(app.root_path).parent / "data" / "ad_chart.db"),
    )
    if test_config:
        app.config.update(test_config)

    @app.route("/")
    def index():
        return render_template("index.html", **_environment_info())

    @app.route("/healthz")
    def healthz():
        return jsonify(status="ok", **_environment_info())

    return app
