"""Start the Palette of Passion performance."""
import os

os.environ["QUARTET_TRACK"] = "palette"

from player import main

if __name__ == "__main__":
    raise SystemExit(main())
