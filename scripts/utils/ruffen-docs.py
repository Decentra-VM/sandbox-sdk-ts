"""Format Python code blocks in documentation files using ruff."""

from __future__ import annotations

import re
import sys
import subprocess


def format_code_block(code: str) -> str:
    """Format a Python code block using ruff."""
    try:
        result = subprocess.run(
            ["rye", "run", "ruff", "format", "--stdin-filename", "example.py", "-"],
            input=code,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return result.stdout
    except FileNotFoundError:
        pass
    return code


def process_file(filename: str) -> None:
    """Process a markdown file, formatting Python code blocks."""
    with open(filename) as f:
        content = f.read()

    def replacer(match: re.Match[str]) -> str:
        prefix = match.group(1)
        code = match.group(2)
        formatted = format_code_block(code)
        return f"{prefix}{formatted}```"

    new_content = re.sub(
        r"(```python\n)(.*?)(```)",
        replacer,
        content,
        flags=re.DOTALL,
    )

    if new_content != content:
        with open(filename, "w") as f:
            f.write(new_content)


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        process_file(filename)
