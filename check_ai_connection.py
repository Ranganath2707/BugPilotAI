from ai_engine.llm_client import GeminiClient


def main():

    print("=" * 50)
    print("BUGPILOT AI - GEMINI CONNECTION TEST")
    print("=" * 50)

    try:

        ai = GeminiClient()

        print("Model:", ai.model)

        prompt = """
        You are a software testing assistant.

        Generate five short test scenarios
        for a login page containing:

        1. Username field
        2. Password field
        3. Login button

        Include positive and negative scenarios.
        """

        print("\nSending prompt to Gemini...")

        response = ai.generate_response(prompt)

        print("\nAI GENERATED TEST SCENARIOS")
        print("-" * 50)

        print(response)

        print("\nAI Connection Status: SUCCESS")

        return 0

    except Exception as error:

        print("\nAI Connection Status: FAILED")
        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())