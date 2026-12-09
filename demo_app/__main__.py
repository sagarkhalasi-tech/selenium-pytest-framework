"""Run the demo app: python -m demo_app --port 5000"""

from __future__ import annotations

import argparse

from demo_app.app import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the demo shop")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    create_app().run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
