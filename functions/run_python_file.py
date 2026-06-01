import os
import subprocess


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target = os.path.commonpath([working_dir_abs, target]) == working_dir_abs
        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target]
        if args:
            command.extend(args)

        result = subprocess.run(
            command, cwd=working_dir_abs, text=True, capture_output=True, timeout=30
        )

        if result.returncode != 0:
            return f"Process exited with code {result.returncode}"

        if not result.stdout and not result.stderr:
            return "No output produced"

        return f"""STDOUT: {result.stdout}
{f"STDERR: {result.stderr}" if result.stderr != "" else ""}"""
    except Exception as err:
        return f"Error: {err}"


from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified python file using subprocess. Python file must end with .py",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the file to run.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of arguments to call the python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)
