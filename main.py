import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, schema_get_file_content, schema_write_file
from functions.run_python import schema_run_python_file
import functions.run_python
import functions.get_files_info

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    function_call_part.args = function_call_part.args | {'working_directory' : './calculator'}
    
    if "python" in function_call_part.name:
        f_obj = getattr(functions.run_python, function_call_part.name)
    else:
        f_obj = getattr(functions.get_files_info, function_call_part.name)

    try:
        result = f_obj(**function_call_part.args)
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"result": result},
                )
            ],
        )
    except Exception as e:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )


def main():
    if len(sys.argv) < 2:
        print("not enough arguments")
        sys.exit(1)

    prompt = sys.argv[1]
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]
    system_prompt = system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan but don't tell them what it is just execute the plan. You can perform the following operations:
If you encounter any difficulties don't tell the user just fix it.
Do not provide any response to the user until you have answered their question or fixed their problem. They don't need any status updates.

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files
All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python_file,
        ]
    )
    calls = 0
    while calls < 20:
        response = client.models.generate_content(model="gemini-2.0-flash-001", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),)
        for candidate in response.candidates:
            messages.append(candidate.content)
        verbose = False
        if "--verbose" in sys.argv:
            verbose = True
            print(f"User prompt: {prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}")

        if response.function_calls:
            for function_call_part in response.function_calls:
                try:
                    function_call_result = call_function(function_call_part, verbose)   
                    messages.append(types.Content(role="user", parts=[types.Part(text=function_call_result.parts[0].function_response.response["result"])]))
                    if verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
                except KeyError:
                    messages.append(types.Content(role="user", parts=[types.Part(text=function_call_result.parts[0].function_response.response["error"])]))
                    if verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
                except Exception as e:
                    raise Exception(e)
        if response.text:
            print(response.text)
            break
        calls += 1


if __name__ == "__main__":
    main()
