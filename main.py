import argparse
import os
from dotenv import load_dotenv
import sys

from google import genai
from google.genai import types

from prompts import system_prompt
from call_functions import available_functions, call_function


load_dotenv()

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()


messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
model = "gemini-2.5-flash"
# model = "gemini-3-flash-preview"

# print(available_functions)


def main():
    for _ in range(20):
        response = client.models.generate_content(
            model=model,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0,
            ),
        )

        if response.candidates:
            for c in response.candidates:
                messages.append(c.content)

        if not response.usage_metadata:
            raise RuntimeError("usage_metadata is empty. something went wrong.")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        function_responses = []

        print("Response:")
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception(
                        "function_call_result.parts should be empty but isn't"
                    )

                if function_call_result.parts[0].function_response == None:
                    raise Exception("function response object is None")

                if function_call_result.parts[0].function_response.response == None:
                    raise Exception("function response is None")

                function_responses.append(function_call_result.parts[0])

                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

                messages.append(types.Content(role="user", parts=function_responses))
        else:
            print(response.text)
            return

    print("Maximum iterations reached. Exiting 1")
    sys.exit(1)

if __name__ == "__main__":
    main()
