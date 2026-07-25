import java.util.*;

public class WasteSenseShortestPath {

    static final int INF = 99999;

    static class Edge {
        int src, dest, weight;
        Edge(int src, int dest, int weight) {
            this.src = src;
            this.dest = dest;
            this.weight = weight;
        }
    }

    // Node for Dijkstra's Priority Queue
    static class Node implements Comparable<Node> {
        int vertex, dist;
        Node(int vertex, int dist) {
            this.vertex = vertex;
            this.dist = dist;
        }
        public int compareTo(Node other) {
            return Integer.compare(this.dist, other.dist);
        }
    }

    // 1. Dijkstra's Algorithm
    public static void dijkstra(int V, List<List<Edge>> adj, int src) {
        int[] dist = new int[V];
        Arrays.fill(dist, INF);
        dist[src] = 0;

        PriorityQueue<Node> pq = new PriorityQueue<>();
        pq.add(new Node(src, 0));

        while (!pq.isEmpty()) {
            Node curr = pq.poll();
            int u = curr.vertex;

            if (curr.dist > dist[u]) continue;

            for (Edge edge : adj.get(u)) {
                int v = edge.dest;
                int w = edge.weight;
                if (dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                    pq.add(new Node(v, dist[v]));
                }
            }
        }

        System.out.println("Dijkstra Shortest Distances from Source " + src + ":");
        for (int i = 0; i < V; i++) {
            System.out.println("To Sector " + i + " : " + (dist[i] == INF ? "INF" : dist[i] + " min"));
        }
    }

    // 2. Bellman-Ford Algorithm
    public static boolean bellmanFord(int V, List<Edge> edges, int src) {
        int[] dist = new int[V];
        Arrays.fill(dist, INF);
        dist[src] = 0;

        for (int i = 1; i < V; i++) {
            for (Edge edge : edges) {
                int u = edge.src;
                int v = edge.dest;
                int w = edge.weight;
                if (dist[u] != INF && dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                }
            }
        }

        // Check for negative-weight cycles
        for (Edge edge : edges) {
            int u = edge.src;
            int v = edge.dest;
            int w = edge.weight;
            if (dist[u] != INF && dist[u] + w < dist[v]) {
                return false; // Negative-weight cycle detected
            }
        }

        System.out.println("Bellman-Ford Shortest Distances (Negative edge support) from Source " + src + ":");
        for (int i = 0; i < V; i++) {
            System.out.println("To Sector " + i + " : " + (dist[i] == INF ? "INF" : dist[i] + " min"));
        }
        return true;
    }

    // 3. Floyd-Warshall Algorithm
    public static void floydWarshall(int V, int[][] graph) {
        int[][] dist = new int[V][V];

        for (int i = 0; i < V; i++) {
            for (int j = 0; j < V; j++) {
                dist[i][j] = graph[i][j];
            }
        }

        for (int k = 0; k < V; k++) {
            for (int i = 0; i < V; i++) {
                for (int j = 0; j < V; j++) {
                    if (dist[i][k] != INF && dist[k][j] != INF && dist[i][k] + dist[k][j] < dist[i][j]) {
                        dist[i][j] = dist[i][k] + dist[k][j];
                    }
                }
            }
        }

        System.out.println("Floyd-Warshall All-Pairs Routing Cost Matrix:");
        for (int i = 0; i < V; i++) {
            for (int j = 0; j < V; j++) {
                if (dist[i][j] == INF) {
                    System.out.print("INF\t");
                } else {
                    System.out.print(dist[i][j] + "\t");
                }
            }
            System.out.println();
        }
    }

    public static void main(String[] args) {
        System.out.println("WASTESENSE ROUTE PLANNING & PATH OPTIMIZATION");
        System.out.println("=============================================\n");

        int V = 5; // 5 Sectors (0: Dispatch Center, 1: Hub A, 2: Hub B, 3: Sorting Depot, 4: Landfill)
        List<List<Edge>> adj = new ArrayList<>();
        for (int i = 0; i < V; i++) {
            adj.add(new ArrayList<>());
        }

        List<Edge> edges = new ArrayList<>();

        // Define edges (src, dest, weight)
        int[][] edgeData = {
                {0, 1, 4},
                {0, 2, 2},
                {1, 3, 5},
                {2, 1, 1},
                {2, 3, 8},
                {2, 4, 10},
                {3, 4, 2}
        };

        for (int[] data : edgeData) {
            Edge edge = new Edge(data[0], data[1], data[2]);
            adj.get(data[0]).add(edge);
            edges.add(edge);
        }

        // Test 1: Dijkstra's Algorithm
        dijkstra(V, adj, 0);
        System.out.println();

        // Test 2: Bellman-Ford with Negative Weight Support (e.g. green corridor priority credit)
        // Let's modify one weight to be negative, say route 2 -> 1 has travel credit -2
        List<Edge> bfEdges = new ArrayList<>();
        for (Edge e : edges) {
            if (e.src == 2 && e.dest == 1) {
                bfEdges.add(new Edge(2, 1, -2)); // credit weight
            } else {
                bfEdges.add(e);
            }
        }
        boolean bfSuccess = bellmanFord(V, bfEdges, 0);
        if (!bfSuccess) {
            System.out.println("Bellman-Ford: Negative-weight cycle detected in routing!");
        }
        System.out.println();

        // Test 3: Floyd-Warshall All-Pairs matrix representation
        int[][] graph = new int[V][V];
        for (int i = 0; i < V; i++) {
            Arrays.fill(graph[i], INF);
            graph[i][i] = 0;
        }

        for (int[] data : edgeData) {
            graph[data[0]][data[1]] = data[2];
        }

        floydWarshall(V, graph);
        System.out.println();
    }
}
