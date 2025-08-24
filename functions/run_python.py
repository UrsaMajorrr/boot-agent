import subprocess
import os
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    file = file_path.split("/")
    if file[0] not in os.listdir(working_directory) and len(file) > 1:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    if full_path[-3:] != ".py":
        return f'Error: "{file_path}" is not a Python file.'

    try:
        agent_run = subprocess.run(["python3", f"{full_path}"] + args, capture_output=True, timeout=30, check=True)
        return f"STDOUT: {agent_run.stdout} \n STDERR: {agent_run.stderr}"
    except subprocess.CalledProcessError as e:
        return f"Process exited with code: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a specified python file with arguments if provided",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The python file to run",
            ),
        },
    ),
)
