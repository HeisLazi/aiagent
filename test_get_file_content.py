from config import MAX_CHARS
from functions.get_file_content import get_file_content


if __name__ == "__main__":
    result = get_file_content("calculator", "lorem.txt")
    marker = f'[...File "lorem.txt" truncated at {MAX_CHARS} characters]'
    print(f"lorem.txt length: {len(result)}")
    print(f"lorem.txt truncated: {result[MAX_CHARS:] == marker}")

    for file_path in ("main.py", "pkg/calculator.py", "/bin/cat", "pkg/does_not_exist.py"):
        print(get_file_content("calculator", file_path))
