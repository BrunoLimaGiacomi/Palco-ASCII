"""Start the RESIST-IST performance."""
import os

os.environ["QUARTET_TRACK"] = "resist"

from player import main

if __name__ == "__main__":
    raise SystemExit(main())
