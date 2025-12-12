# main.py
from __future__ import annotations

from dotenv import load_dotenv

from src.core.server import create_server


def main() -> None:
    # .env 로딩 (DATABASE_URL 등)
    load_dotenv()

    server = create_server()
    server.run()


if __name__ == "__main__":
    main()
