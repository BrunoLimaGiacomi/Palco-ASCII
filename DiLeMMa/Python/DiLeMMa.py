"""Start the DiLeMMa performance."""
import os

os.environ["QUARTET_TRACK"] = "dilemma"

from player import main

if __name__ == "__main__":
    raise SystemExit(main())
