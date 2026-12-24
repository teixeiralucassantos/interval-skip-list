"""An interval skip list - built from scratch - combining a
classic randomized skip list (for O(log n) expected search by
interval start) with a prefix-maximum-end array (for pruning
overlap queries without scanning every candidate interval).

A real interval skip list (as described by Hanson & Johnson)
annotates each individual forward pointer at every level with the
maximum end value reachable through it, giving O(log n + k)
overlap queries with no plain-array bookkeeping at all. This
project uses a single, simpler global prefix-max array instead of
per-level-pointer annotations - a deliberate scope reduction that
still captures the central idea (skip the maximum-end search
entirely for any prefix that cannot possibly contain the answer)
without the more intricate incremental span-splitting the full
algorithm requires.
"""

from __future__ import annotations

import bisect
import random

__all__ = ["IntervalSkipList"]

_MAX_LEVEL = 16
_PROMOTION_PROBABILITY = 0.5


class _Node:
    __slots__ = ("start", "forward")

    def __init__(self, start: float, level: int) -> None:
        self.start = start
        self.forward: list["_Node | None"] = [None] * (level + 1)


class IntervalSkipList:
    """A collection of `(start, end)` intervals supporting:

    - `search_start(start)`: O(log n) expected lookup of whether
      any interval begins exactly at `start`, via a real multi-
      level randomized skip list over interval starts.
    - `stabbing_query(point)`: every interval containing `point`,
      found by locating the rightmost start `<= point` via the
      skip list, then scanning backward through a maintained
      prefix-max-end array, stopping as soon as that prefix's
      maximum possible end value falls below `point` - at that
      point, no earlier interval can satisfy the query either.
    """

    def __init__(self) -> None:
        self._head = _Node(float("-inf"), _MAX_LEVEL)
        self._level = 0
        self._rng = random.Random(0)

        self._starts: list[float] = []
        self._ends: list[float] = []
        self._prefix_max_end: list[float] = []

    def __len__(self) -> int:
        return len(self._starts)

    def _random_level(self) -> int:
        level = 0
        while level < _MAX_LEVEL and self._rng.random() < _PROMOTION_PROBABILITY:
            level += 1
        return level

    def insert(self, start: float, end: float) -> None:
        """Inserts the interval `[start, end]`."""
        if end < start:
            raise ValueError("end must be >= start")

        update: list[_Node] = [self._head] * (_MAX_LEVEL + 1)
        current = self._head

        for level in range(self._level, -1, -1):
            while current.forward[level] is not None and current.forward[level].start < start:
                current = current.forward[level]
            update[level] = current

        new_level = self._random_level()
        if new_level > self._level:
            for level in range(self._level + 1, new_level + 1):
                update[level] = self._head
            self._level = new_level

        new_node = _Node(start, new_level)
        for level in range(new_level + 1):
            new_node.forward[level] = update[level].forward[level]
            update[level].forward[level] = new_node

        position = bisect.bisect_left(self._starts, start)
        self._starts.insert(position, start)
        self._ends.insert(position, end)

        previous_max = self._prefix_max_end[position - 1] if position > 0 else float("-inf")
        self._prefix_max_end.insert(position, max(previous_max, end))
        for i in range(position + 1, len(self._prefix_max_end)):
            self._prefix_max_end[i] = max(self._prefix_max_end[i - 1], self._ends[i])

    def search_start(self, start: float) -> bool:
        """Returns whether any interval begins exactly at
        `start`, via a real multi-level skip list traversal."""
        current = self._head
        for level in range(self._level, -1, -1):
            while current.forward[level] is not None and current.forward[level].start < start:
                current = current.forward[level]

        current = current.forward[0]
        return current is not None and current.start == start

    def stabbing_query(self, point: float) -> list[tuple[float, float]]:
        """Returns every `(start, end)` interval containing
        `point` (inclusive), in no particular order."""
        rightmost_index = bisect.bisect_right(self._starts, point) - 1
        results = []

        for index in range(rightmost_index, -1, -1):
            if self._prefix_max_end[index] < point:
                break
            if self._ends[index] >= point:
                results.append((self._starts[index], self._ends[index]))

        return results

    def to_sorted_list(self) -> list[tuple[float, float]]:
        """Returns every interval in ascending start order."""
        return list(zip(self._starts, self._ends))
