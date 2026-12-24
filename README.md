# interval-skip-list

An interval skip list - built entirely from scratch - combining a
classic randomized skip list (for O(log n) expected search by
interval start) with a prefix-maximum-end array (for pruning
overlap queries without scanning every candidate interval).

## Decisions worth knowing

- **A real interval skip list annotates every individual forward
  pointer at every level with the maximum end value reachable
  through it**, giving fully integrated O(log n + k) overlap
  queries. This project uses a single, simpler global prefix-max
  array instead - a deliberate scope reduction that still captures
  the central pruning idea without the more intricate incremental
  span-splitting the full algorithm needs on every insertion.
- **`prefix_max_end[i]` is the maximum end value among the `i+1`
  intervals with the smallest starts** - since it is non-
  decreasing by construction, a stabbing query at `point` can
  binary-search for the rightmost start `<= point`, then scan
  backward only as long as `prefix_max_end` stays `>= point`;
  the moment it drops below `point`, every earlier interval is
  guaranteed to also have too small a maximum end, so the scan
  can stop immediately rather than checking the rest.
- **The skip list itself only indexes interval starts**, exactly
  like an ordinary randomized skip list - it is used for
  `search_start`'s O(log n) expected lookup, while the actual
  interval data and the pruning array live in parallel sorted
  Python lists for simplicity.

## Usage

```python
from interval_skip_list import IntervalSkipList

calendar = IntervalSkipList()
for start, end in [(9, 10), (9, 11), (10, 12), (13, 14)]:
    calendar.insert(start, end)

calendar.stabbing_query(10)   # every booking overlapping time 10
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: a shared-calendar-
booking-overlap scenario, no-overlap and invalid-interval edge
cases, and 30 random interval sets (100 intervals each, 20 query
points per set) matched against a brute-force scan over every
inserted interval.

- `test_many_random_intervals_match_a_brute_force_stabbing_query`
  is the strongest available correctness check - confirming every
  stabbing query returns exactly the same set of intervals as
  checking every single interval directly, across many random
  interval sets and query points, which exercises the prefix-max
  pruning under real, varied data.

## Known limitations

- The prefix-max array is recomputed from the insertion point
  onward on every insert, which is O(n) in the worst case rather
  than the O(log n) expected updates a fully per-level-annotated
  interval skip list would achieve.
- `to_sorted_list` is ordered by start only; intervals sharing the
  same start are not additionally ordered by end.
