import argparse

from .server import run


def main():
    parser = argparse.ArgumentParser(description="Application locale Morningstar")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    run(port=args.port)


if __name__ == "__main__":
    main()
