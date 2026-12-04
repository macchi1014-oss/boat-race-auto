#!/usr/bin/env python3
"""Unit tests for empirical-Bayes shrinkage of course-specific ST."""
import math
from course_st_live_shadow import shrink_course_st


def close(actual, expected):
    assert actual is not None and math.isclose(actual, expected, rel_tol=1e-9), (actual, expected)


def main():
    assert shrink_course_st([], 0.17) is None
    assert shrink_course_st([0.12], None) is None
    close(shrink_course_st([0.12], 0.18, 5), (0.12 + 5 * 0.18) / 6)
    close(shrink_course_st([0.12] * 5, 0.18, 5), 0.15)
    close(shrink_course_st([0.12, 0, 1.4], 0.18, 5), (0.12 + 5 * 0.18) / 6)
    print("Course-ST shrinkage tests passed.")


if __name__ == "__main__":
    main()
