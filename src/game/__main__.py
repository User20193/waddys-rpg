"""Entry point: ``python -m game``."""

from __future__ import annotations

from game.app import App


def main() -> int:
    App().run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
