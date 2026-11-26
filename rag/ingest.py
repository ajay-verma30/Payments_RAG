"""Full pipeline: python ingest.py [--skip-extract] [--skip-clean]"""
import sys

import extract, clean, chunk, embed

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--skip-extract" not in args:
        extract.run()
    if "--skip-clean" not in args:
        clean.run()
    chunk.run()
    embed.run()
