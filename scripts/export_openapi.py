"""Export the actual FastAPI contract without starting its lifespan or network."""

import argparse
import json
from pathlib import Path

from context_demo_api.main import create_app

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "packages/contracts/openapi.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    schema = create_app().openapi()
    if args.check:
        if not TARGET.is_file() or json.loads(TARGET.read_text()) != schema:
            raise SystemExit("OpenAPI snapshot is stale. Run pnpm contracts:export.")
        print("OpenAPI matches the application.")
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(
        json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(TARGET.relative_to(ROOT))


if __name__ == "__main__":
    main()
