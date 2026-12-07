import argparse
from agent import CodingAgent
from pathlib import Path

def main() -> None:

    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("path", type=Path, help="Path to the file",default=Path.cwd(), nargs="?")
    args = arg_parser.parse_args()
    root_path = args.path.resolve()

    if not root_path.exists():
        arg_parser.error(f"Path {root_path} does not exist")
    if not root_path.is_dir():
        arg_parser.error(f"Path {root_path} is not a directory")

    
    resolved_sanbox_root = root_path.resolve(strict=True)

    coding_agent = CodingAgent(root_path=resolved_sanbox_root)
    print("Agent> How can I help you today")
    while(True):
        user_input = input("User> ")
        if user_input in ("exit", "quit"):
            break
        if not user_input.strip():
            continue
        print(f"Agent > {coding_agent.run(user_input)}")
    print("Exiting the app")

if __name__ == "__main__":
    main()