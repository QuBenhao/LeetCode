"""The 12 ICPC topic buckets scored by the readiness report."""

TOPICS = [
    ("io_implementation", "Fast I/O & implementation"),
    ("greedy_prefix", "Greedy & prefix sums"),
    ("binary_search", "Binary search"),
    ("sliding_window", "Sliding window / monotonic queue"),
    ("graphs_bfs_dfs", "Graphs: BFS / DFS"),
    ("dp", "Dynamic programming"),
    ("data_structures", "Data structures (DSU, heap, stack)"),
    ("number_theory", "Number theory"),
    ("combinatorics", "Combinatorics & counting"),
    ("strings", "Strings"),
    ("trees", "Trees"),
    ("constructive", "Constructive & ad-hoc"),
]
TOPIC_IDS = [tid for tid, _ in TOPICS]
TOPIC_TITLES = dict(TOPICS)


def is_topic(value: str) -> bool:
    return value in TOPIC_TITLES
