
import os
import re
from pathlib import Path


def get_readme_data():
    """Read and format problem_description.txt."""

    with open('problem_description.txt', 'r', encoding='utf-8') as file:
        lines = file.readlines()

    cleaned_lines = []
    for line in lines:
        if line.strip():
            cleaned_lines.append(line.strip())
        elif cleaned_lines and cleaned_lines[-1]:
            cleaned_lines.append(line.strip())

    add_new_lines = []
    add_code_tags = False

    for line in cleaned_lines:
        if line == 'Example 1:':
            add_new_lines.append('### ' + line)
            add_code_tags = True

        elif re.match(r'^Example \d+:', line):
            add_new_lines.append('```')
            add_new_lines.append('')
            add_new_lines.append('### ' + line)
            add_code_tags = True

        elif re.match(r'Constraints:', line):
            if add_new_lines:
                add_new_lines.pop()

            add_new_lines.append('```')
            add_new_lines.append('')
            add_new_lines.append('### ' + line)
            add_code_tags = True

        else:
            add_new_lines.append(line)

            if add_code_tags:
                add_new_lines.append('```')
                add_code_tags = False

    add_new_lines.append('```')

    text = '\n'.join(add_new_lines)
    text += '\n\n## Code\n\n```python\n\n```'

    return text


def list_directories(path):
    """Return directories in the given path."""
    return sorted(
        [entry for entry in path.iterdir() if entry.is_dir()],
        key=lambda p: p.name.lower()
    )


def choose_directory(path):
    """Display directories and let the user navigate."""

    directories = list_directories(path)

    print(f"\nCurrent Directory: {path}")

    for i, directory in enumerate(directories, 1):
        print(f"{i}. {directory.name}")

    print("\nc. Create README in current directory")
    print("b. Go back to parent directory")

    choice = input("\nChoose a directory, 'c', or 'b': ").lower()

    if choice == 'b':
        return 'back'

    elif choice == 'c':
        return 'create'

    elif choice.isdigit() and 1 <= int(choice) <= len(directories):
        return directories[int(choice) - 1]

    print("Invalid choice.")
    return 'invalid'



def create_readme(path):
    """Create a Markdown file with a user-specified name."""

    filename = input('\nMarkdown filename (without .md): ').strip()

    if not filename:
        print("Filename cannot be empty.")
        return

    # Allow users to enter the extension or omit it
    if not filename.lower().endswith('.md'):
        filename += '.md'

    file_path = path / filename

    if file_path.exists():
        overwrite = input(f"{filename} already exists. Overwrite? (y/n): ")
        if overwrite.lower() != 'y':
            print("Cancelled.")
            return

    title = input('Title: ')
    link = input('LeetCode Link: ')

    try:
        readme_data = get_readme_data()
    except FileNotFoundError:
        print("problem_description.txt not found.")
        return

    readme_header = f"# {title}\n{link}\n\n"

    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(readme_header)
        file.write(readme_data)

    print(f"\nCreated: {file_path}")

    relative_path = os.path.relpath(file_path, Path.cwd()).replace("\\", "/")

    print(f"[{title}]({relative_path})")

def main():
    current_path = Path('..').resolve()

    while True:
        choice = choose_directory(current_path)

        if choice == 'back':
            if current_path.parent == current_path:
                print("Reached filesystem root. Exiting.")
                break

            current_path = current_path.parent

        elif choice == 'create':
            create_readme(current_path)

        elif choice == 'invalid':
            continue

        else:
            current_path = choice


if __name__ == "__main__":
    main()
