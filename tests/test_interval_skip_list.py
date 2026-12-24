import random

import pytest

from interval_skip_list import IntervalSkipList


def _brute_force_stabbing_query(intervals, point):
    return sorted(iv for iv in intervals if iv[0] <= point <= iv[1])


class TestIntervalSkipList:
    def test_search_start_finds_an_inserted_start(self):
        skip_list = IntervalSkipList()
        skip_list.insert(10, 20)
        assert skip_list.search_start(10)
        assert not skip_list.search_start(999)

    def test_stabbing_query_finds_overlapping_intervals(self):
        skip_list = IntervalSkipList()
        for start, end in [(1, 5), (2, 6), (10, 15), (12, 20), (3, 4)]:
            skip_list.insert(start, end)

        assert sorted(skip_list.stabbing_query(4)) == [(1, 5), (2, 6), (3, 4)]
        assert sorted(skip_list.stabbing_query(13)) == [(10, 15), (12, 20)]

    def test_stabbing_query_with_no_overlap_returns_empty(self):
        skip_list = IntervalSkipList()
        skip_list.insert(1, 5)
        skip_list.insert(10, 15)
        assert skip_list.stabbing_query(7) == []

    def test_to_sorted_list_is_ordered_by_start(self):
        skip_list = IntervalSkipList()
        for start, end in [(10, 20), (1, 2), (5, 8)]:
            skip_list.insert(start, end)
        starts = [interval[0] for interval in skip_list.to_sorted_list()]
        assert starts == sorted(starts)

    def test_rejects_an_interval_with_end_before_start(self):
        skip_list = IntervalSkipList()
        with pytest.raises(ValueError):
            skip_list.insert(10, 5)

    def test_len_tracks_the_number_of_intervals(self):
        skip_list = IntervalSkipList()
        skip_list.insert(1, 2)
        skip_list.insert(3, 4)
        assert len(skip_list) == 2

    def test_a_point_before_every_interval_has_no_matches(self):
        skip_list = IntervalSkipList()
        skip_list.insert(10, 20)
        assert skip_list.stabbing_query(5) == []


class TestRandomStressAgainstBruteForce:
    def test_many_random_intervals_match_a_brute_force_stabbing_query(self):
        """The core correctness property: stabbing_query must
        return exactly the same set of intervals as a brute-force
        scan over every inserted interval, across many random
        interval sets and query points - this exercises the
        prefix-max-end pruning under real, varied data."""
        rng = random.Random(1)
        for _ in range(30):
            skip_list = IntervalSkipList()
            reference_intervals = []
            for _ in range(100):
                start = rng.randint(0, 200)
                end = start + rng.randint(0, 30)
                skip_list.insert(start, end)
                reference_intervals.append((start, end))

            for _ in range(20):
                point = rng.randint(0, 230)
                expected = _brute_force_stabbing_query(reference_intervals, point)
                assert sorted(skip_list.stabbing_query(point)) == expected

            assert sorted(skip_list.to_sorted_list()) == sorted(reference_intervals)
