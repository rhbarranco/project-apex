"""Download a new vintage of every reachable source. Identical bytes are not re-stored."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apex.data.acquire import SOURCES, fetch  # noqa: E402

if __name__ == "__main__":
    for sid in SOURCES:
        try:
            print(f"OK   {sid:32s} {fetch(sid)}")
        except Exception as e:  # keep going; report every failure
            print(f"FAIL {sid:32s} {type(e).__name__}: {e}")
