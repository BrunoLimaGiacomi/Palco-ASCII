"""Start the Dizzy Giddy performance."""
import os

os.environ["QUARTET_TRACK"] = "dizzy"

from player import main

if __name__ == "__main__":
    raise SystemExit(main())
