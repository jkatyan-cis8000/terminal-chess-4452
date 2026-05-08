#!/usr/bin/env python3
"""Terminal Chess - Main entry point."""

from src.ui.cli import CLI


def main() -> None:
    """Start the terminal chess game."""
    cli = CLI()
    cli.start()


if __name__ == "__main__":
    main()
