# Algorithm Complexity Analysis

| Function | Time Big-O | Space Big-O | Reason |
| :--- | :--- | :--- | :--- |
| `binary_search` | `O(log n)` | `O(1)` | Halves the search interval each iteration using only a few index variables. |
| `merge_sort` | `O(n log n)` | `O(n)` | Splits the list into halves across `log n` levels and merges `n` elements per level into new lists. |
| `find_duplicates` | `O(n + d log d)` (`O(n log n)` worst-case) | `O(n)` | Scans `n` IDs once with `O(1)` set lookups, then sorts the `d` unique duplicates. |
| `top_k_heaviest` | `O(n log n)` | `O(n)` | Sorts all `n` `(parcel_id, weight_kg)` pairs once before slicing the first `k` IDs. |
| `shortest_route` | `O((V + E) log V)` | `O(V + E)` | Uses a `heapq` binary heap over `V` towns and `E` roads while storing distances and predecessors. |
