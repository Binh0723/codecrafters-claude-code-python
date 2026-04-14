import argparse
import json
import os
import subprocess
import sys

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    tools = [{
            "type": "function",
            "function": {
                "name": "Read",
                "description": "Read and return the contents of a file",
                "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                    "type": "string",
                    "description": "The path to the file to read"
                    }
                },
                "required": ["file_path"]
                }
            }
            },
            {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write content to a file",
                "parameters": {
                "type": "object",
                "required": ["file_path", "content"],
                "properties": {
                    "file_path": {
                    "type": "string",
                    "description": "The path of the file to write to"
                    },
                    "content": {
                    "type": "string",
                    "description": "The content to write to the file"
                    }
                }
                }
            }
            },
            {
            "type": "function",
            "function": {
                "name": "Bash",
                "description": "Execute a shell command",
                "parameters": {
                "type": "object",
                "required": ["command"],
                "properties": {
                    "command": {
                    "type": "string",
                    "description": "The command to execute"
                    }
                }
                }
            }
            }
            ]
   

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage

    # if chat.choices[0].message.tool_calls:
    #     function_name = chat.choices[0].message.tool_calls[0].function.name
    #     function_args = chat.choices[0].message.tool_calls[0].function.arguments

    #     if function_name == "Read":
    #         file_path = json.loads(function_args).get("file_path")
    #         with open(file_path, "r") as f:
    #             content = f.read()
    #         print(content)
    # else:
    #     print(chat.choices[0].message.content)
    messages=[{"role": "user", "content": args.p}]
    while True:
        chat = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=messages,
        tools=tools,)


        message = chat.choices[0].message

        assistant_message =  {
            "role": "assistant",
            "content": message.content,
        }
        if message.tool_calls:
            assistant_message["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in message.tool_calls
            ]
            messages.append(assistant_message)

        else:
            print(message.content)
            break
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = tool_call.function.arguments
            content = None
            if function_name == "Read":
                file_path = json.loads(function_args).get("file_path")
                with open(file_path, "r") as f:
                    content = f.read()
            elif function_name == "Write":
                file_path = json.loads(function_args).get("file_path")
                content = json.loads(function_args).get("content")
                with open(file_path, "w") as f:
                    f.write(content)
            elif function_name == "Bash":
                command = json.loads(function_args).get("command")
                result = subprocess.run(command, shell=True, capture_output=True, text=True)
                content = result.stdout if result.returncode == 0 else result.stderr
            tool_result = {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": content,
            }
            messages.append(tool_result)

if __name__ == "__main__":
    main()
