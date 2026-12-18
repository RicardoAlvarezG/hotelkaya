import json
from pathlib import Path

from test_inventory import (
    BOOTSTRAP,
    DEPLOYMENT,
    DIGEST,
    build_inventory,
)


def main():
    inventory = build_inventory(
        "dev",
        BOOTSTRAP,
        DEPLOYMENT,
        DIGEST,
    )

    output = (
        Path(__file__).resolve().parents[1]
        / "inventory"
        / "generated"
        / "test.json"
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output.write_text(
        json.dumps(inventory, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Inventario de prueba generado: {output}")


if __name__ == "__main__":
    main()