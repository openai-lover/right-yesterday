"""Read-only checks of the bundled exhibits, in a fixed order. No network required."""
from pathlib import Path
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
PYTHON_CHECKS = ('reader-ledger.py', 'reader-validation.py', 'policy-audit.py',
                 'policy-page.py', 'room-build.py')
SCRIPT_CHECKS = ('reader-tests.js', 'room-tests.js', 'audit-file.js')


def validate():
    if not __debug__ or sys.version_info < (3, 12):
        raise SystemExit("Run with Python 3.12 or newer, assertions enabled.")
    node = shutil.which('node')
    for script in PYTHON_CHECKS:
        print('Checking', script, flush=True)
        subprocess.run([sys.executable, '-B', '-X', 'utf8', script], cwd=BASE, check=True)
    if not node:
        raise SystemExit("Five Python checks finished. Install Node 22+ to run the three remaining checks.")
    for script in SCRIPT_CHECKS:
        print('Checking', script, flush=True)
        subprocess.run([node, script], cwd=BASE, check=True)
    print("PASS 8 offline checks. Live clients and browser interactions are separate tests.")


if __name__ == '__main__':
    validate()
