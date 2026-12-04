#!/usr/bin/env python3
"""Small deterministic tests for the decision-method shadow estimator."""
import math

import decision_method_live_shadow as shadow


def main():
    prior = {m: 1 / 6 for m in shadow.METHODS}
    empty = shadow.normalize({}, prior)
    assert all(math.isclose(empty[m], prior[m], abs_tol=1e-12) for m in shadow.METHODS)

    one = shadow.normalize({"3": 1}, prior, k=8.0)
    assert math.isclose(sum(one.values()), 1.0, abs_tol=1e-12)
    assert one["3"] > prior["3"]
    assert all(one[m] < prior[m] for m in shadow.METHODS if m != "3")

    history = [
        {"date": "2026-12-01", "rank_number": "6", "place_number": "1", "technique_number": "3",
         "course_number": "4", "racer_number": "1000"},
        # Non-winners must not be counted, even though the race method is repeated.
        {"date": "2026-12-01", "rank_number": "1", "place_number": "2", "technique_number": "3",
         "course_number": "2", "racer_number": "1001"},
        # Same-day and future results must not leak into a target-date forecast.
        {"date": "2026-12-04", "place_number": "1", "technique_number": "2",
         "course_number": "1", "racer_number": "1002"},
        {"date": "2026-12-05", "place_number": "1", "technique_number": "1",
         "course_number": "1", "racer_number": "1003"},
        # Invalid method and course codes are ignored.
        {"date": "2026-12-02", "place_number": "1", "technique_number": "9",
         "course_number": "1", "racer_number": "1004"},
    ]
    by_course, overall = shadow.prior_method_counts(history, "2026-12-04")
    assert by_course["4"]["3"] == 1
    assert sum(overall.values()) == 1
    assert shadow.valid_method("6") == "6"
    assert shadow.valid_method("7") is None
    assert shadow.valid_course("0") is None
    # Exhibition/preview course must not override the registered race entry lane.
    assert shadow.expected_profile_course("2") == "2"
    assert shadow.expected_profile_course("6") == "6"
    # A racer's overall style is a prior for their sparse course-specific history.
    all_prior = {m: 1 / 6 for m in shadow.METHODS}
    racer_counts = {"3": 4}
    course_counts = {"4": 1}
    hierarchical = shadow.hierarchical_method_probabilities(
        racer_counts, course_counts, all_prior, all_prior, k=8.0
    )
    assert math.isclose(sum(hierarchical.values()), 1.0, abs_tol=1e-12)
    assert hierarchical["3"] > hierarchical["4"]

    # Racer-wide and hierarchical distributions must both be normalized.
    racer_general = shadow.normalize(racer_counts, all_prior, k=8.0)
    assert math.isclose(sum(racer_general.values()), 1.0, abs_tol=1e-12)
    assert set(racer_general) == set(shadow.METHODS)
    assert set(hierarchical) == set(shadow.METHODS)

    # With no course-specific evidence, the hierarchical result must equal
    # the racer-wide prior exactly; sparse course data must then update it
    # without producing negative or non-finite probabilities.
    no_course = shadow.hierarchical_method_probabilities(
        racer_counts, {}, all_prior, all_prior, k=8.0
    )
    assert all(math.isclose(no_course[m], racer_general[m], abs_tol=1e-12)
               for m in shadow.METHODS)
    assert all(math.isfinite(v) and 0.0 <= v <= 1.0
               for v in hierarchical.values())
    assert math.isclose(sum(hierarchical.values()), 1.0, abs_tol=1e-12)
    print("Decision-method shadow validation passed.")


if __name__ == "__main__":
    main()
