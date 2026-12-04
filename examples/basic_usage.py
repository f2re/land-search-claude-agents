#!/usr/bin/env python3
"""Build a local plan using the same request as the documented CLI."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from orchestrator import WorkflowPlanner
from utils import format_report, load_json


def main():
    request = load_json(ROOT / "examples/client_request_example.json")
    plan = WorkflowPlanner().build_plan(request)
    print(format_report(plan))
    return plan


if __name__ == "__main__":
    main()
