#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Entry point: same as run but defaults to config.DST_DATA_PATH if no path given."""

import sys
from pathlib import Path


def main():
    from . import config
    # If no path was given (only options like --no-cuts), use default DST path
    path_args = [a for a in sys.argv[1:] if not a.startswith("-") and not a.isdigit()]
    if not path_args and getattr(config, "DST_DATA_PATH", None) and Path(config.DST_DATA_PATH).exists():
        sys.argv.append(str(config.DST_DATA_PATH))
    from .run import main as run_main
    run_main()


if __name__ == "__main__":
    main()
