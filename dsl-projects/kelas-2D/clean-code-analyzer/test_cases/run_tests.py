import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
MAIN = HERE.parent / "main.py"
ROW = re.compile(r"\|\s*(TC\d+)\s*\|\s*`(.*)`\s*\|\s*(.*?)\s*\|\s*$")

total = passed = 0
for line in (HERE / "test-cases.md").read_text().splitlines():
    match = ROW.match(line)
    if not match:
        continue
    name, source, expected = match.groups()
    path = HERE / f"{name}.dsl"
    path.write_text(source + "\n")
    output = subprocess.run([sys.executable, str(MAIN), str(path)],
                            capture_output=True, text=True).stdout
    if output.startswith("VALID"):
        actual = "VALID"
    elif output.startswith("SYNTAX ERROR"):
        actual = "SYNTAX ERROR"
    else:
        codes = sorted(set(re.findall(r"\[(\w+)\]", output)))
        actual = f"INVALID ({', '.join(codes)})"
    ok = expected.startswith(actual)
    total += 1
    passed += ok
    print(f"{name}: {actual:18} {'SESUAI' if ok else 'BEDA'}")

print(f"\n{passed} dari {total} test case sesuai.")
sys.exit(0 if total and passed == total else 1)