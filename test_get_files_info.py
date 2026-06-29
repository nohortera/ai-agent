from functions.get_files_info import get_files_info

def format_message(dir: str, files_info: str) -> str:
    is_current_dir = dir == "."
    dir_name = "current" if is_current_dir else dir
    return f"""Result for {dir_name} directory:
{files_info}"""

test_cases = [".", "pkg", "/bin", "../"]

for case in test_cases:
    print(format_message(case, get_files_info("calculator", case)))
