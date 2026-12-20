#!/usr/bin/env python3
"""Prospective research-only 1.00x course-ST candidate ledger.

Reuses the validated forward-lock implementation while writing to an entirely
separate append-only ledger, so the existing 1.25x candidate history is kept
unchanged and both multipliers can be compared on the same eligible races.
"""
from pathlib import Path

import course_st_multiplier_forward_lock as forward

forward.MULTIPLIER = 1.00
forward.LOCK = Path("data/course_st_multiplier_1x_forward_lock.csv")
forward.SCORED = Path("data/course_st_multiplier_1x_forward_scored.csv")
forward.SUMMARY = Path("data/course_st_multiplier_1x_forward.json")


if __name__ == "__main__":
    forward.main()
