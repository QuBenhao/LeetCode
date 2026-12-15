"""Entry point: ``python3 -m coach <command>``."""

import sys

from coach.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
