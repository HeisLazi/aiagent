import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", help="Prompt to send to the model")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENROUTER_API_KEY in the project's .env file.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    max_turns = 20
    for _ in range(max_turns):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )
        if args.verbose:
            usage = response.usage
            if usage is None:
                raise RuntimeError("OpenRouter returned no token usage metadata.")
            print(f"Prompt tokens: {usage.prompt_tokens}")
            print(f"Response tokens: {usage.completion_tokens}")

        message = response.choices[0].message
        messages.append(message.model_dump(exclude_none=True))
        if not message.tool_calls:
            print("Final response:")
            print(message.content or "")
            return

        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                raise RuntimeError(f"Unsupported tool call type: {tool_call.type}")
            result_message = call_function(tool_call, verbose=args.verbose)
            if not result_message.get("content"):
                raise RuntimeError("The function returned an empty result.")
            messages.append(result_message)
            if args.verbose:
                print(f"-> {result_message['content']}")

    raise SystemExit(f"No final response after {max_turns} model turns.")


if __name__ == "__main__":
    main()
