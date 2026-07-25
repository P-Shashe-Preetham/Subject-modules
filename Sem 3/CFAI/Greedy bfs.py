import heapq

graph = {
    'A': [('B', 1), ('C', 4)],
    'B': [('D', 2), ('E', 5)],
    'C': [('F', 1)],
    'D': [],
    'E': [('F', 1)],
    'F': []
}

heuristic = {
    'A': 5,
    'B': 3,
    'C': 2,
    'D': 6,
    'E': 1,
    'F': 0
}
def greedy_bfs(start, goal):
    pq = [(heuristic[start], start, [start])]
    visited = set()

    while pq:
        h, node, path = heapq.heappop(pq)

        if node == goal:
            return path
        if node not in visited:
            visited.add(node)
            for neighbor, cost in graph[node]:
                    heapq.heappush(pq, (heuristic[neighbor], neighbor, path + [neighbor]))
    return None

print("Greedy BFS path:",greedy_bfs('A', 'F'))