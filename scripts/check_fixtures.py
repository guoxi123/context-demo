"""Check acceptance references without importing them as platform facts."""

import ast
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def checked_path(value: str) -> Path:
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing or unsafe fixture reference: {value}")
    return path


def python_symbols(path: Path) -> set[str]:
    symbols: set[str] = set()

    def visit(node: ast.AST, prefix: str = "") -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + child.name
                symbols.add(name)
                visit(child, name + ".")
            else:
                visit(child, prefix)

    visit(ast.parse(path.read_text()))
    return symbols


def check_selector(path: Path, selector: dict[str, str]) -> None:
    value = selector["value"]
    kind = selector["type"]
    if kind == "text":
        assert value in path.read_text(), f"Missing text {value} in {path}"
    elif kind == "symbol":
        if selector["language"] == "python":
            assert value in python_symbols(path), (
                f"Missing Python symbol {value} in {path}"
            )
        else:
            assert re.search(
                r"\bfunction\s+" + re.escape(value) + r"\s*\(", path.read_text()
            ), f"Missing TypeScript function {value} in {path}"
    elif kind == "json_pointer":
        current: Any = json.loads(path.read_text())
        for part in value.lstrip("/").split("/"):
            current = current[part.replace("~1", "/").replace("~0", "~")]
    else:
        raise ValueError(f"Unknown selector type: {kind}")


def main() -> None:
    fixture = json.loads(
        (ROOT / "fixtures/graphcontext/expected-context.json").read_text()
    )
    objects = {item["id"]: item for item in fixture["objects"]}
    assert len(objects) == len(fixture["objects"]), "Duplicate stable object IDs"
    for item in objects.values():
        path = checked_path(item["source_path"])
        if selector := item.get("selector"):
            check_selector(path, selector)
        for criterion in item.get("criterion_keys", []):
            assert criterion in path.read_text(), f"Missing criterion {criterion}"
    seen: set[tuple[str, str, str]] = set()
    parents: dict[str, str] = {}
    for relation in fixture["relations"]:
        source, target, kind = relation["from"], relation["to"], relation["type"]
        assert source in objects and target in objects, f"Dangling relation: {relation}"
        key = (source, kind, target)
        assert key not in seen, f"Duplicate relation {key}"
        seen.add(key)
        checked_path(relation["evidence_path"])
        if kind == "part_of":
            assert source not in parents, f"Multiple primary parents for {source}"
            assert objects[source]["kind"] == objects[target]["kind"] == "capability"
            parents[source] = target
    for child in parents.copy():
        ancestors: set[str] = set()
        while child in parents:
            assert child not in ancestors, "Capability hierarchy cycle"
            ancestors.add(child)
            child = parents[child]
    counts = Counter(
        item["capability_kind"]
        for item in objects.values()
        if item["kind"] == "capability"
    )
    for level, field in [
        ("domain", "capability_domains"),
        ("capability", "capabilities"),
        ("subcapability", "subcapabilities"),
    ]:
        assert counts[level] == fixture["expected_counts"][field], (
            f"Count mismatch: {field}"
        )
    for check in fixture["checks"]:
        assert objects[check["validation_id"]]["kind"] == "validation"
        path = checked_path(check["path"])
        if "symbol" in check:
            check_selector(
                path,
                {
                    "type": "symbol",
                    "language": check["language"],
                    "value": check["symbol"],
                },
            )
        else:
            check_selector(path, {"type": "text", "value": check["text"]})
    for relative in fixture["evidence_files"]:
        path = checked_path(relative)
        rows = (
            [json.loads(line) for line in path.read_text().splitlines()]
            if path.suffix == ".jsonl"
            else [json.loads(path.read_text())]
        )
        assert all(row["synthetic"] is True for row in rows), (
            "Unlabeled synthetic observation"
        )
        assert all(row["incident_id"] == "INC-DEMO-001" for row in rows)
    print(
        f"Acceptance oracle references resolve: {len(objects)} objects, {len(seen)} relations."
    )
    print(
        "This check does not verify extraction, review, publication, or GraphContext execution."
    )


if __name__ == "__main__":
    main()
