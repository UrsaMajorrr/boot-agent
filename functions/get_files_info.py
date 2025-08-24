import os
from .config import MAX_CHARS
from google.genai import types

def get_files_info(working_directory, directory="."):
    full_path = os.path.join(working_directory, directory)
    if directory not in os.listdir(working_directory) and directory != ".":
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'

    contents_str = []
    if directory == ".":
        contents_str.append(f"Results for current directory:")
    else:
        contents_str.append(f"Results for '{directory}' directory:")
    for item in os.listdir(full_path):
        contents_str.append(f"- {item}: file_size={os.path.getsize(f'{full_path}/{item}')} bytes, is_dir={os.path.isdir(f'{full_path}/{item}')}")

    return "\n".join(contents_str)

            
def get_file_content(working_directory, file_path):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    file = file_path.split("/")
    if file[-1] not in os.listdir("/".join(full_path.split("/")[:-1])):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(full_path):
        return f'Error: "{file_path}" is not a file'

    try:
        with open(full_path, 'r') as f:
            content = f.read(MAX_CHARS)
        if len(content) >= MAX_CHARS:
            content += f'[...File "{file_path}" truncated at 10000 characters]'
    except Exception as e:
        return f'Error: {e}'

    return content

def write_file(working_directory, file_path, content):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    file = file_path.split("/")
    if file[0] not in os.listdir(working_directory) and len(file) > 1:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    try:
        with open(full_path, "w") as f:
            f.write(content)
    except Exception as e:
        return f"Error: {e}"

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the content of the file in the specified directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read the contents of the file from.",
            ),
        },
    ),
)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write to a file in the specified directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to write content to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file.",
            )
        },
    ),
)
