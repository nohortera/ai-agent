import os
import subprocess

from google.genai import types


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs
        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]
        if args:
            command.extend(args)

        completed_process = subprocess.run(command, text=True, timeout=30, capture_output=True)

        output = []
        if completed_process.returncode != 0:
            output.append(f"Process exited with code {completed_process.returncode}")

        if not (completed_process.stdout or completed_process.stderr):
            output.append("No output produced")

        completed_process.stdout and output.append(f"STDOUT: {completed_process.stdout}")
        completed_process.stderr and output.append(f"STDERR: {completed_process.stderr}")

        return "\n".join(output)

    except Exception as error:
        return f"Error: executing Python file: {error}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file and returns exit code, stdout, stderr or an execution error.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="A path to the python file, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of arguments to call the python file with",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Represents a single call argument"
                ),
            )
        },
        required=["file_path"],
    ),
)
