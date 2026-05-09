"""Entry helpers for IDE / `python -m deepcoderesearch`."""

from __future__ import annotations

import uvicorn


def serve() -> None:
    from pathlib import Path

    from deepcoderesearch.api.server import create_app

    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8765)


if __name__ == "__main__":
    serve()
