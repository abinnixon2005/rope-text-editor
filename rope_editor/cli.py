"""Interactive Command-Line Interface (CLI) for the Rope Text Editor."""

import argparse
from rope_editor.editor import Editor

HELP_TEXT = """Commands:
  :i <pos> <text>   Insert text at position
  :d <pos> <len>    Delete len characters from pos
  :u                Undo last edit
  :r                Redo last undone edit
  :f <pattern>      Find all match positions
  :s <old> <new>    Replace all occurrences
  :p                Print current text
  :l <path>         Load a file
  :w <path>         Save to a file
  :h                Show this help
  :q                Quit"""


def handle_command(editor: Editor, line: str) -> bool:
    """Process one CLI command. Return False to quit, True to continue."""
    line = line.strip()
    if not line:
        return True

    parts = line.split(" ", 2)
    cmd = parts[0]

    if cmd == ":q":
        return False
    if cmd == ":h":
        print(HELP_TEXT)
    elif cmd == ":p":
        print(editor.get_text())
    elif cmd == ":u":
        print("Undone." if editor.undo() else "Nothing to undo.")
    elif cmd == ":r":
        print("Redone." if editor.redo() else "Nothing to redo.")
    elif cmd == ":i":
        if len(parts) < 3:
            print("Usage: :i <pos> <text>")
            return True
        pos = int(parts[1])
        editor.insert(pos, parts[2])
        print(f"Inserted at {pos}.")
    elif cmd == ":d":
        if len(parts) < 3:
            print("Usage: :d <pos> <len>")
            return True
        pos, length = int(parts[1]), int(parts[2])
        editor.delete(pos, length)
        print(f"Deleted {length} chars from {pos}.")
    elif cmd == ":f":
        if len(parts) < 2:
            print("Usage: :f <pattern>")
            return True
        pattern = line[3:]
        matches = editor.find(pattern)
        print(f"Matches ({len(matches)}): {matches}" if matches else "No matches found.")
    elif cmd == ":s":
        if len(parts) < 3:
            print("Usage: :s <old> <new>")
            return True
        count = editor.replace_all(parts[1], parts[2])
        print(f"Replaced {count} occurrence(s).")
    elif cmd == ":l":
        if len(parts) < 2:
            print("Usage: :l <path>")
            return True
        editor.load_file(line[3:].strip())
        print("File loaded.")
    elif cmd == ":w":
        if len(parts) < 2:
            print("Usage: :w <path>")
            return True
        editor.save_file(line[3:].strip())
        print("File saved.")
    else:
        print(f"Unknown command '{cmd}'. Type :h for help.")
    return True


def main() -> None:
    """Run the interactive Rope Editor CLI."""
    parser = argparse.ArgumentParser(description="Rope-Based Text Editor CLI")
    parser.add_argument("--file", "-f", help="Optional file to load on startup")
    args = parser.parse_args()

    editor = Editor()
    if args.file:
        try:
            editor.load_file(args.file)
            print(f"Loaded '{args.file}'.")
        except OSError as exc:
            print(f"Could not load file: {exc}")

    print("Rope Text Editor. Type :h for help, :q to quit.")
    while True:
        try:
            line = input("> ")
            if not handle_command(editor, line):
                break
        except (ValueError, IndexError) as exc:
            print(f"Error: {exc}")
        except OSError as exc:
            print(f"File error: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
