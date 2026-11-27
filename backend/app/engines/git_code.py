import ast
import os
import re
from pathlib import Path
from git import Repo, InvalidGitRepositoryError

MAX_FILES = 5000
MAX_FILE_BYTES = 1_000_000
SKIP = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}


def safe_repository_path(repository_root: str, supplied: str) -> Path:
    root = Path(repository_root).expanduser().resolve()
    candidate = (root / supplied).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError("Repository path must remain inside configured repository root")
    if not candidate.is_dir():
        raise ValueError("Repository directory does not exist")
    try:
        Repo(candidate, search_parent_directories=False)
    except InvalidGitRepositoryError as exc:
        raise ValueError("Path is not a Git repository") from exc
    return candidate


def list_files(path: Path) -> list[str]:
    found = []
    for root, dirs, files in os.walk(path, followlinks=False):
        dirs[:] = [name for name in dirs if name not in SKIP and not (Path(root) / name).is_symlink()]
        for name in files:
            file = Path(root) / name
            if file.is_symlink():
                continue
            if file.suffix.lower() in {".py", ".ts", ".tsx", ".js", ".jsx"} and file.stat().st_size <= MAX_FILE_BYTES:
                found.append(file.relative_to(path).as_posix())
                if len(found) >= MAX_FILES:
                    return sorted(found)
    return sorted(found)


def symbols(path: Path, rel: str) -> list[dict]:
    file = (path / rel).resolve()
    if path.resolve() not in file.parents or file.is_symlink():
        return []
    source = file.read_text(encoding="utf-8", errors="replace")
    result = []
    if file.suffix == ".py":
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return result
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                result.append({"name": node.name, "kind": "class" if isinstance(node, ast.ClassDef) else "function", "file": rel, "line": node.lineno, "relationship": "static symbol; runtime execution not established"})
    else:
        pattern = r"\b(?:export\s+)?(?:async\s+)?(?:function|class)\s+([A-Za-z_$][\w$]*)|\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>"
        for match in re.finditer(pattern, source):
            result.append({"name": match.group(1) or match.group(2), "kind": "symbol", "file": rel, "line": source.count("\n", 0, match.start()) + 1, "relationship": "static declaration; runtime execution not established"})
    return result


def commits(path: Path, limit: int = 30) -> list[dict]:
    repo = Repo(path)
    return [{"sha": c.hexsha, "short_sha": c.hexsha[:10], "message": c.message.strip(), "author": c.author.name, "committed_at": c.committed_datetime.isoformat()} for c in repo.iter_commits(max_count=min(max(limit, 1), 100))]
