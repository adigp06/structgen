"""Command-line entry point for constrained number generation."""

import argparse

from openrouter_client import generate_number


def main():
    """Parse command-line arguments and generate a number."""
    parser = argparse.ArgumentParser(description="Generate a constrained three-digit number.")
    parser.parse_args()
    generated_text = generate_number()
    print()
    print(generated_text)


if __name__ == "__main__":
    main()
