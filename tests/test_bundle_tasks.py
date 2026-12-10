"""Regression checks for the Databricks job: every task passes --src_dir, and task files do not
depend on __file__ alone (Databricks runs task files via exec, where __file__ is undefined)."""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from common import base_parser  # noqa: E402


def job() -> dict:
    data = yaml.safe_load((ROOT / "resources" / "ai_examples.job.yml").read_text())
    return data["resources"]["jobs"]["sql_llm_ml_examples"]


def test_every_task_passes_src_dir():
    for task in job()["tasks"]:
        params = task["spark_python_task"]["parameters"]
        assert any(p.startswith("--src_dir=") for p in params), task["task_key"]


def test_src_dir_parameter_is_declared():
    names = [p["name"] for p in job()["parameters"]]
    assert "src_dir" in names


def test_task_files_use_src_dir_before_file_fallback():
    for f in (ROOT / "src").glob("*.py"):
        text = f.read_text()
        if "__file__" in text:
            assert "SRC_DIR = next(" in text, f"{f.name} uses __file__ without the --src_dir boot block"


def test_common_parser_accepts_src_dir():
    args = base_parser("x").parse_args(["--src_dir=/tmp/src"])
    assert args.src_dir == "/tmp/src"
