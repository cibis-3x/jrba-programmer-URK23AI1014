import heapq


# AI-assisted (Gemini), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in sorted_items, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# AI-assisted (Gemini), checked by me
def _merge(left, right, key_fn):
    """Merge two sorted lists stably using key_fn."""
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key_fn(left[i]) <= key_fn(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# AI-assisted (Gemini), checked by me
def merge_sort(items, key=None):
    """Return a new list with items sorted stably in ascending order."""
    if len(items) <= 1:
        return list(items)
    key_fn = (lambda x: x) if key is None else key
    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)
    return _merge(left, right, key_fn)


# AI-assisted (Gemini), checked by me
def find_duplicates(ids):
    """Return a sorted list of IDs that appear more than once."""
    seen = set()
    duplicates = set()
    for item_id in ids:
        if item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)
    return sorted(duplicates)


# AI-assisted (Gemini), checked by me
def top_k_heaviest(parcels, k):
    """Return up to k parcel IDs ordered heaviest first, ties by smaller ID."""
    if k <= 0:
        return []
    ordered = sorted(parcels, key=lambda p: (-p[1], p[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


# AI-assisted (Gemini), checked by me
def build_graph(rows):
    """Build an undirected adjacency dict from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


# AI-assisted (Gemini), checked by me
def shortest_route(graph, start, end):
    """Find shortest route using Dijkstra's algorithm with a binary heap."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    distances = {start: 0}
    previous = {}
    heap = [(0, start)]

    while heap:
        curr_dist, town = heapq.heappop(heap)
        if curr_dist > distances.get(town, float("inf")):
            continue
        if town == end:
            path = []
            node = end
            while node in previous:
                path.append(node)
                node = previous[node]
            path.append(start)
            path.reverse()
            return (curr_dist, path)

        for neighbour, weight in graph[town].items():
            new_dist = curr_dist + weight
            if new_dist < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_dist
                previous[neighbour] = town
                heapq.heappush(heap, (new_dist, neighbour))

    return (None, [])
