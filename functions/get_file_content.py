import os

from google.genai import types

MAX_CHARACTERS_LIMIT = 10000

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs
        if not valid_target:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file_path, "r") as f:
            file_content = f.read(MAX_CHARACTERS_LIMIT)
            if f.read(1):
                file_content += f'[...File "{file_path}" truncated at {MAX_CHARACTERS_LIMIT} characters]'
            return file_content

    except Exception as error:
        return f"Error: {error}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns a specified file text content in utf-8 encoding",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="A path to the file, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)

