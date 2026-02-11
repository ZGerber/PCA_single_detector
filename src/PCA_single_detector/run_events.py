#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Legacy entry point: forwards to run.py. Use: python -m PCA_single_detector.run path.parquet [path2.parquet ...]"""

if __name__ == "__main__":
    from .run import main
    main()
