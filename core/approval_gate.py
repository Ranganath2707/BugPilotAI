class ApprovalGate:

    def is_ai_generated(self, data):

        return (
            data.get("source") == "AI_GENERATED"
            or "generation_id" in data
            or "source_generation_id" in data
            or "ai_model" in data
            or any(
                "approval_status" in case
                or "automation_supported" in case
                or "scenario_id" in case
                for case in data.get("test_cases", [])
            )
        )

    def validate(self, data):

        test_cases = data.get("test_cases", [])

        if not test_cases:
            raise ValueError("No test cases available")

        if not self.is_ai_generated(data):

            print("Approval Gate: Standard test cases")

            return True

        print("\nChecking AI test case approvals...")

        if data.get("source") != "AI_GENERATED":

            raise PermissionError(
                "Execution blocked: Use an approved execution report."
            )

        required_fields = [
            "source_generation_id",
            "source_review_id",
            "reviewed_by",
            "exported_at"
        ]

        for field in required_fields:

            if not data.get(field):

                raise PermissionError(
                    f"Missing approval information: {field}"
                )

        allowed_url = (
            "http://127.0.0.1:8000/registration.html"
        )

        if data.get("base_url") != allowed_url:

            raise PermissionError(
                "AI execution is restricted to the local demo."
            )

        for case in test_cases:

            test_id = case.get("test_case_id", "UNKNOWN")

            if case.get("approval_status") != "APPROVED":

                raise PermissionError(
                    f"Test case is not approved: {test_id}"
                )

            if case.get("automation_supported") is not True:

                raise PermissionError(
                    f"Manual-only test case: {test_id}"
                )

            if not case.get("reviewed_by"):

                raise PermissionError(
                    f"Missing reviewer: {test_id}"
                )

            if not case.get("reviewed_at"):

                raise PermissionError(
                    f"Missing review timestamp: {test_id}"
                )

            steps = case.get("steps", [])

            if not steps:

                raise PermissionError(
                    f"No automation steps: {test_id}"
                )

            if steps[0].get("action") != "navigate":

                raise PermissionError(
                    f"First step must navigate: {test_id}"
                )

            for step in steps:

                if step.get("action") == "navigate":

                    if step.get("url") != allowed_url:

                        raise PermissionError(
                            f"Unauthorized URL: {test_id}"
                        )

        print("Approval Gate: PASSED")

        print(
            "Approved automation cases:",
            len(test_cases)
        )

        return True