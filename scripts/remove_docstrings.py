import ast
import sys
from pathlib import Path


class DocstringRemover(ast.NodeTransformer):
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        if (
            ast.get_docstring(node)
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        ):
            node.body = node.body[1:]
        return self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        if (
            ast.get_docstring(node)
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        ):
            node.body = node.body[1:]
        return self.generic_visit(node)

    def visit_Module(self, node: ast.Module) -> ast.Module:
        if (
            node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        ):
            node.body = node.body[1:]
        return self.generic_visit(node)


def remove_docstrings_from_file(file_path: Path) -> bool:
    try:
        content = file_path.read_text(encoding="utf-8")
        tree = ast.parse(content, filename=str(file_path))
        remover = DocstringRemover()
        new_tree = remover.visit(tree)
        ast.fix_missing_locations(new_tree)
        new_content = ast.unparse(new_tree)
        if new_content != content:
            file_path.write_text(new_content, encoding="utf-8")
            return True
        return False
    except Exception as e:
        print(f"Ошибка при обработке {file_path}: {e}")
        return False


def main() -> int:
    project_root = Path(__file__).parent.parent
    exclude_dirs = {"__pycache__", ".venv", "venv", "node_modules", ".git", ".ruff_cache", ".mypy_cache", "migrations"}
    exclude_files = {"manage.py"}
    python_files = []
    for path in project_root.rglob("*.py"):
        if any(excluded in path.parts for excluded in exclude_dirs):
            continue
        if path.name in exclude_files:
            continue
        python_files.append(path)
    print(f"Найдено {len(python_files)} Python файлов")
    print("Удаление docstrings...\n")
    changed_count = 0
    for file_path in python_files:
        relative_path = file_path.relative_to(project_root)
        if remove_docstrings_from_file(file_path):
            print(f"✓ {relative_path}")
            changed_count += 1
    print(f"\nОбработано файлов: {changed_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
