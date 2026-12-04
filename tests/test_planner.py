"""Regression tests for honest offline planning and malformed-input handling."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from orchestrator import WorkflowPlanner
from utils import load_json, validate_agent_output, validate_cadastral_number, validate_client_request

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/client_request_example.json"


class RequestValidationTests(unittest.TestCase):
    def setUp(self):
        self.request = load_json(EXAMPLE)

    def test_example_is_valid_but_not_verified(self):
        self.assertEqual(validate_client_request(self.request), (True, None))
        self.assertIsNone(self.request["purchase_rate_percent"])
        self.assertEqual(self.request["procedure"]["status"], "unverified")

    def test_non_objects_and_missing_fields_fail(self):
        for value in (None, [], "request", True, 4, {}):
            with self.subTest(value=value):
                self.assertFalse(validate_client_request(value)[0])

    def test_numeric_strings_booleans_and_nonfinite_numbers_fail(self):
        for path in (("area", "min"), ("area", "max"), ("budget", "max")):
            for value in ("10", True, False, None, 0, -1, float("nan"), float("inf"), []):
                with self.subTest(path=path, value=value):
                    request = copy.deepcopy(self.request)
                    request[path[0]][path[1]] = value
                    self.assertFalse(validate_client_request(request)[0])

    def test_invalid_nested_types_fail_without_raising(self):
        for key in ("area", "budget", "region"):
            for value in (None, [], "value", 3):
                with self.subTest(key=key, value=value):
                    request = copy.deepcopy(self.request)
                    request[key] = value
                    self.assertFalse(validate_client_request(request)[0])

    def test_area_order_unit_and_currency(self):
        for key, field, value in (
            ("area", "min", 16), ("area", "unit", "acres"),
            ("budget", "currency", "USD"), ("budget", "scope", "everything"),
            ("region", "subject", "  "),
        ):
            with self.subTest(key=key, field=field):
                request = copy.deepcopy(self.request)
                request[key][field] = value
                self.assertFalse(validate_client_request(request)[0])

    def test_optional_values_have_explicit_types(self):
        for key, value in (
            ("benefits", "многодетная семья"), ("utilities", [True]),
            ("target_date", "2026-02-30"), ("target_date", "20261204"),
            ("purchase_rate_percent", True), ("purchase_rate_percent", 101),
            ("procedure", "verified"), ("procedure", {"status": "success"}),
            ("extra", {"amount": float("inf")}),
        ):
            with self.subTest(key=key, value=value):
                request = copy.deepcopy(self.request)
                request[key] = value
                self.assertFalse(validate_client_request(request)[0])
        self.request["target_date"] = "2027-02-28"
        self.assertTrue(validate_client_request(self.request)[0])

    def test_cadastral_check_is_syntax_only_and_accepts_six_digit_quarter(self):
        for value in ("00:00:000000:1", "00:00:0000000:123456789"):
            self.assertTrue(validate_cadastral_number(value))
        for value in (None, True, 123, "00:00:123:1", "00:00:000000:1\n", "０0:00:000000:1"):
            self.assertFalse(validate_cadastral_number(value))

    def test_agent_handoff_rejects_old_success_status(self):
        output = {"status": "needs_verification", "facts": [], "sources": [], "blockers": [], "next_actions": []}
        self.assertTrue(validate_agent_output("legal_analysis", output)[0])
        output["status"] = "success"
        self.assertFalse(validate_agent_output("legal_analysis", output)[0])
        output["status"] = "ready_for_review"
        del output["sources"]
        self.assertFalse(validate_agent_output("legal_analysis", output)[0])


class PlannerTests(unittest.TestCase):
    def test_plan_never_claims_search_or_legal_completion(self):
        request = load_json(EXAMPLE)
        request["purchase_rate_percent"] = 3
        request["procedure"]["status"] = "verified"
        plan = WorkflowPlanner().build_plan(request)
        self.assertEqual(plan["status"], "planned")
        self.assertFalse(plan["execution_performed"])
        self.assertEqual(plan["legal_status"], "needs_verification")
        self.assertIsNone(plan["purchase_rate_percent"])
        self.assertEqual(plan["candidates"], [])
        self.assertEqual(plan["evidence"], [])
        self.assertEqual(len(plan["workflow"]), 8)
        self.assertTrue(all(stage["status"] == "pending" for stage in plan["workflow"]))
        self.assertNotIn("success_rate", plan)

    def test_search_precedes_cadastre_and_legal_confirmation_precedes_finance(self):
        stages = WorkflowPlanner().build_plan(load_json(EXAMPLE))["workflow"]
        names = [stage["name"] for stage in stages]
        self.assertLess(names.index("land_search"), names.index("cadastral_review"))
        self.assertLess(names.index("cadastral_review"), names.index("legal_confirmation"))
        self.assertLess(names.index("legal_confirmation"), names.index("financial_analysis"))
        self.assertLess(names.index("financial_analysis"), names.index("document_drafts"))

    def test_plan_does_not_mutate_input_or_reuse_mutable_state(self):
        planner = WorkflowPlanner()
        request = load_json(EXAMPLE)
        original = copy.deepcopy(request)
        first = planner.build_plan(request)
        first["client_request"]["region"]["subject"] = "changed"
        first["workflow"][0]["status"] = "finished"
        self.assertEqual(request, original)
        self.assertEqual(planner.build_plan(request)["workflow"][0]["status"], "pending")

    def test_default_config_is_independent_of_working_directory(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                self.assertEqual(WorkflowPlanner().build_plan(load_json(EXAMPLE))["status"], "planned")
            finally:
                os.chdir(previous)

    def test_invalid_request_cannot_be_planned(self):
        with self.assertRaises(ValueError):
            WorkflowPlanner().build_plan({})

    def test_invalid_configuration_is_rejected(self):
        original = load_json(ROOT / "config/agents_config.json")
        invalid = []
        invalid.append([])
        missing = copy.deepcopy(original)
        missing["agents"]["coordinator"]["prompt_path"] = "missing-file.md"
        invalid.append(missing)
        escaped = copy.deepcopy(original)
        escaped["agents"]["coordinator"]["prompt_path"] = "../outside.md"
        invalid.append(escaped)
        unknown = copy.deepcopy(original)
        unknown["workflow"]["stages"][0]["agents"] = ["does-not-exist"]
        invalid.append(unknown)
        future_dependency = copy.deepcopy(original)
        future_dependency["workflow"]["stages"][0]["depends_on"] = ["final_review"]
        invalid.append(future_dependency)
        parallel = copy.deepcopy(original)
        parallel["workflow"]["stages"][0]["parallel"] = True
        invalid.append(parallel)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            for value in invalid:
                with self.subTest(value=value):
                    path.write_text(json.dumps(value), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        WorkflowPlanner(path)


class CLITests(unittest.TestCase):
    def run_cli(self, *arguments, cwd=ROOT):
        return subprocess.run(
            [sys.executable, str(ROOT / "main.py"), *map(str, arguments)],
            cwd=cwd, text=True, capture_output=True, check=False,
        )

    def test_validate_and_plan_are_machine_readable(self):
        result = self.run_cli("validate", "--request", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["validation"], "structure_only")
        result = self.run_cli("plan", "--request", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "planned")

    def test_output_file_and_arbitrary_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "plan.json"
            result = self.run_cli("plan", "--request", EXAMPLE, "--output", output, cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertFalse(load_json(output)["execution_performed"])

    def test_request_file_cannot_be_overwritten_by_plan(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            original = EXAMPLE.read_text(encoding="utf-8")
            path.write_text(original, encoding="utf-8")
            result = self.run_cli("plan", "--request", path, "--output", path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_hardlink_output_cannot_overwrite_the_request(self):
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "request.json"
            output = Path(directory) / "plan.json"
            original = EXAMPLE.read_text(encoding="utf-8")
            request.write_text(original, encoding="utf-8")
            try:
                os.link(request, output)
            except OSError as exc:
                self.skipTest(f"Hard links are unavailable: {exc}")
            result = self.run_cli("plan", "--request", request, "--output", output)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(request.read_text(encoding="utf-8"), original)
            self.assertEqual(output.read_text(encoding="utf-8"), original)

    def test_malformed_missing_duplicate_and_nonfinite_json_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            result = self.run_cli("validate", "--request", path)
            self.assertEqual(result.returncode, 2)
            for content in ('{broken', '[]', '{"purpose": "ИЖС", "purpose": "ЛПХ"}', '{"amount": NaN}', '{"amount": Infinity}', '{"amount": 1e999}'):
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    result = self.run_cli("plan", "--request", path)
                    self.assertEqual(result.returncode, 2)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_no_implicit_search_without_arguments(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
