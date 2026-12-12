
import json
import time

from core.browser_manager import BrowserManager
from core.actions import BrowserActions
from pathlib import Path
from datetime import datetime
from core.approval_gate import ApprovalGate

class TestExecutionEngine:

    
    SUPPORTED_ACTIONS = {

        "navigate": ("url",),

        "fill": ("selector", "value"),

        "click": ("selector",),

        "select": ("selector", "value"),

        "check": ("selector",),

        "uncheck": ("selector",),

        "clear": ("selector",),

        "press": ("selector", "value"),

        "assert_url": ("value",),

        "assert_text": ("selector", "value"),

        "assert_visible": ("selector",),

        "assert_hidden": ("selector",),

        "assert_enabled": ("selector",),

        "assert_disabled": ("selector",),

        "assert_value": ("selector", "value"),

        "assert_checked": ("selector",),

        "assert_valid": ("selector",),

        "assert_invalid": ("selector",),

        "assert_unchecked": ("selector",)
    }


    def __init__(self, headless=True):

        self.headless = headless
        self.results = []

        self.screenshot_dir = Path("screenshots")

        self.screenshot_dir.mkdir(
            parents=True,
            exist_ok=True
    )

    def load_test_cases(self, file_path):

        with open(file_path, "r", encoding="utf-8") as file:

            data = json.load(file)

        approval_gate = ApprovalGate()

        approval_gate.validate(data)

        self.validate_test_cases(data)

        return data

    def validate_test_cases(self, data):

        test_cases = data.get("test_cases")

        if not isinstance(test_cases, list) or not test_cases:

            raise ValueError("No valid test cases found")

        seen_ids = set()

        for test_case in test_cases:

            for field in [
                "test_case_id",
                "scenario",
                "expected_result",
                "steps"
            ]:

                if field not in test_case:

                    raise ValueError(
                        f"Missing test case field: {field}"
                    )

            test_id = test_case["test_case_id"]

            if test_id in seen_ids:

                raise ValueError(
                    f"Duplicate test case ID: {test_id}"
                )

            seen_ids.add(test_id)

            steps = test_case["steps"]

            if not isinstance(steps, list) or not steps:

                raise ValueError(
                    f"No valid steps in {test_id}"
                )

            has_assertion = False

            for step in steps:

                action = step.get("action")

                if action not in self.SUPPORTED_ACTIONS:

                    raise ValueError(
                        f"Unsupported action: {action}"
                    )

                for field in self.SUPPORTED_ACTIONS[action]:

                    if field not in step:

                        raise ValueError(
                            f"Missing {field} in {action}"
                        )

                    if not isinstance(step[field], str):

                        raise ValueError(
                            f"{field} must be a string"
                        )

                if action.startswith("assert_"):

                    has_assertion = True

            if not has_assertion:

                raise ValueError(
                    f"No assertion found in {test_id}"
                )

    
    def execute_step(self, actions, step):

        action = step["action"]

        if action == "navigate":

            actions.navigate(step["url"])

        elif action == "fill":

            actions.fill(
                step["selector"],
                step["value"]
            )

        elif action == "click":

            actions.click(step["selector"])

        elif action == "select":

            actions.select(
                step["selector"],
                step["value"]
            )

        elif action == "check":

            actions.check(step["selector"])

        elif action == "uncheck":

            actions.uncheck(step["selector"])

        elif action == "clear":

            actions.clear(step["selector"])

        elif action == "press":

            actions.press(
                step["selector"],
                step["value"]
            )

        elif action == "assert_url":

            actions.assert_url(step["value"])

        elif action == "assert_text":

            actions.assert_text(
                step["selector"],
                step["value"]
            )

        elif action == "assert_visible":

            actions.assert_visible(
                step["selector"]
            )

        elif action == "assert_hidden":

            actions.assert_hidden(
                step["selector"]
            )

        elif action == "assert_enabled":

            actions.assert_enabled(
                step["selector"]
            )

        elif action == "assert_disabled":

            actions.assert_disabled(
                step["selector"]
            )

        elif action == "assert_value":

            actions.assert_value(
                step["selector"],
                step["value"]
            )

        elif action == "assert_checked":

            actions.assert_checked(
                step["selector"]
            )

        elif action == "assert_unchecked":

            actions.assert_unchecked(
                step["selector"]
            )
        elif action == "assert_valid":
            actions.assert_valid(step["selector"])

        elif action == "assert_invalid":
            actions.assert_invalid(step["selector"])

        else:

            raise ValueError(
                f"Unsupported action: {action}"
            )
    
    def capture_evidence(self, actions, test_id, status):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        safe_id = "".join(
            char if char.isalnum() or char in "-_"
            else "_"
            for char in str(test_id)
        )[:80]

        screenshot_path = self.screenshot_dir / (
            f"{safe_id}_{status}_{timestamp}.png"
        )

        actions.screenshot(str(screenshot_path))

        return str(screenshot_path)


    
    def execute_test_case(self, test_case):

        manager = BrowserManager(
            headless=self.headless
        )

        start_time = time.perf_counter()

        test_id = test_case["test_case_id"]

        result = {
            "test_case_id": test_id,
            "scenario": test_case["scenario"],
            "type": test_case.get("type", ""),
            "priority": test_case.get("priority", ""),
            "expected_result": test_case["expected_result"],
            "actual_result": "",
            "status": "NOT_EXECUTED",
            "duration_seconds": 0,
            "error": "",
            "failed_step": None,
            "failed_action": "",
            "screenshot_path": "",
            "evidence_error": ""
        }

        current_step = None
        current_action = ""
        actions = None

        print("\n" + "=" * 50)
        print("Executing:", test_id)
        print("Scenario:", test_case["scenario"])

        try:

            page = manager.start()

            actions = BrowserActions(page)

            for index, step in enumerate(
                test_case["steps"], start=1
            ):

                current_step = index
                current_action = step["action"]

                print(
                    f"Step {index}: {current_action}"
                )

                self.execute_step(actions, step)

            result["status"] = "PASS"

            result["actual_result"] = (
                "All test steps and assertions passed"
            )

        except AssertionError as error:

            result["status"] = "FAIL"

            result["actual_result"] = (
                "Expected result was not satisfied"
            )

            result["error"] = str(error)
            result["failed_step"] = current_step
            result["failed_action"] = current_action

        except Exception as error:

            result["status"] = "ERROR"

            result["actual_result"] = (
                "Test execution encountered an error"
            )

            result["error"] = str(error)
            result["failed_step"] = current_step
            result["failed_action"] = current_action

        finally:

            # Capture screenshot before closing browser

            if actions is not None:

                try:

                    result["screenshot_path"] = (
                        self.capture_evidence(
                            actions,
                            test_id,
                            result["status"]
                        )
                    )

                except Exception as error:

                    result["evidence_error"] = str(error)

            else:

                result["evidence_error"] = (
                    "Browser page was not available"
                )

            # Close browser

            try:

                manager.close()

            except Exception as error:

                result["status"] = "ERROR"

                result["error"] += (
                    f"\nBrowser cleanup error: {error}"
                )

            result["duration_seconds"] = round(
                time.perf_counter() - start_time,
                2
            )

        print("Status:", result["status"])

        print(
            "Duration:",
            result["duration_seconds"],
            "seconds"
        )

        if result["screenshot_path"]:

            print(
                "Screenshot:",
                result["screenshot_path"]
            )

        if result["evidence_error"]:

            print(
                "Evidence Error:",
                result["evidence_error"]
            )

        if result["failed_step"] is not None:

            print(
                "Failed Step:",
                result["failed_step"]
            )

            print(
                "Failed Action:",
                result["failed_action"]
            )

        return result


    def run(self, file_path):

        self.results = []

        data = self.load_test_cases(file_path)

        print("\nBUGPILOT AI - DYNAMIC TEST ENGINE")

        print("Application:", data.get("application_name"))

        print("Module:", data.get("module"))

        print("Total Test Cases:", len(data["test_cases"]))

        for test_case in data["test_cases"]:

            result = self.execute_test_case(test_case)

            self.results.append(result)

        return self.results
