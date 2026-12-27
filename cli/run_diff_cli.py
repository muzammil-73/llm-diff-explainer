import argparse
import os
import sys

# Add the project root to Python's path so 'app' can be found
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.genai import errors as genai_errors

from app.services.summarizer import summarize_diff


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a git diff and get an LLM-powered summary."
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a .patch or diff file to analyze"
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read diff from stdin instead of a file (e.g. git diff HEAD~1 | python cli/run_diff_cli.py --stdin)"
    )
    args = parser.parse_args()

    # Read the diff text from file or stdin
    if args.file:
        with open(args.file, "r") as f:
            diff_text = f.read()
    elif args.stdin:
        diff_text = sys.stdin.read()
    else:
        print("Error: provide --file <path> or --stdin")
        sys.exit(1)

    # Run it through the same pipeline the API uses
    try:
        result = summarize_diff(diff_text)
    except (RuntimeError, ValueError, genai_errors.APIError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Print clean output
    print("\n=== Diff Analysis ===\n")
    print(f"Summary:     {result['summary']}")
    print(f"Risk Level:  {result['risk_level']}")
    print(f"Files:       {result['files_changed']}")
    print(f"Lines Added: {result['added_lines']}  Removed: {result['removed_lines']}")
    print(f"Risk Keywords: {', '.join(result['risk_keywords'])}")
    print("\nKey Changes:")
    for change in result["key_changes"]:
        print(f"  - {change}")
    print("\nReviewer Checks:")
    for check in result["reviewer_checks"]:
        print(f"  - {check}")


if __name__ == "__main__":
    main()
