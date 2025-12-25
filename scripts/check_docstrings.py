import subprocess
import sys
from pathlib import Path

GREEN = "\x1b[0;32m"
YELLOW = "\x1b[0;33m"
RED = "\x1b[0;31m"
NC = "\x1b[0m"


def main() -> int:
    project_root = Path(__file__).parent.parent
    print(f"{GREEN}Проверка docstrings...{NC}")
    print(f"{YELLOW}Используется ruff с правилами pydocstyle (D){NC}\n")
    result = subprocess.run(
        ["uv", "run", "ruff", "check", ".", "--select", "D"], check=False, cwd=project_root, capture_output=False
    )
    if result.returncode == 0:
        print(f"\n{GREEN}✓ Все docstrings в порядке!{NC}")
        return 0
    print(f"\n{RED}✗ Найдены проблемы с docstrings{NC}")
    print(f"{YELLOW}Используйте 'make docstrings-fix' для автоматического исправления некоторых проблем{NC}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
