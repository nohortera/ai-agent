from functions.run_python_file import run_python_file

test_cases = [
    ("main.py",),
    ("main.py", ["3 + 5"]),
    ("tests.py",),
    ("../main.py",),
    ("nonexistent.py",),
    ("lorem.txt",)
]

for case in test_cases:
    print(run_python_file("calculator", *case))