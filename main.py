import os
import sys
from email import message_from_bytes

from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    user_prompt = args.user_prompt
    verbose = args.verbose

    if verbose:
        print(f"User prompt: {user_prompt}")

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Google Gemini API key was not provided. Please, make sure it's specified in your .env")

    client = genai.Client(api_key=api_key)

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                thinking_config=types.ThinkingConfig(
                    include_thoughts=False,
                    thinking_budget=0,
                )
            ),
        )
        if response.candidates:
            for message in response.candidates:
                messages.append(message.content)

        metadata = response.usage_metadata
        if metadata is None:
            raise RuntimeError("Usage metadata is not available likely due to the failed request")
        if verbose:
            print(f"Prompt tokens: {metadata.prompt_token_count}")
            print(f"Response tokens: {metadata.candidates_token_count}")

        if response.function_calls:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose)
                if not function_call_result.parts:
                    raise Exception("function_call_result has no .parts")

                function_response = function_call_result.parts[0].function_response
                if function_response is None:
                    raise Exception("function_response is None")

                if function_response.response is None:
                    raise Exception("function_response.response is None")

                function_results.append(function_call_result.parts[0])
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print(response.text)
            return
    print("Maximum loop iterations exceeded")
    sys.exit(1)

if __name__ == "__main__":
    main()