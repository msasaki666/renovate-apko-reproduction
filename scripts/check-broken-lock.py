import json
import sys
from pathlib import Path

path = Path("broken-lock/apko.lock.json")
try:
    json.loads(path.read_text())
except json.JSONDecodeError:
    print("OK broken-lock stayed invalid")
    sys.exit(0)
except OSError as err:
    print(f"FAIL broken-lock check: {err}")
    sys.exit(1)
print("FAIL broken-lock/apko.lock.json became valid JSON")
sys.exit(1)
