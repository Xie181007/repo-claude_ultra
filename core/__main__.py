"""Start a loopback-only Core and print its temporary bearer token."""

from __future__ import annotations

import secrets

import uvicorn

from core.app import create_app


def main() -> None:
    token = secrets.token_urlsafe(32)
    app = create_app(token=token)
    print("Local Core API: http://127.0.0.1:8765")
    print(f"Temporary bearer token (keep private): {token}")
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")


if __name__ == "__main__":
    main()
