"""python -m kelick entry point."""
import sys

from .cli import entrypoint

if __name__ == "__main__":
    try:
        sys.exit(entrypoint())
    except BrokenPipeError:
        sys.exit(0)
