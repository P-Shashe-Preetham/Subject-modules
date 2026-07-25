import java.util.Stack;

public class WasteSenseRouteConnectivity {

    static class DSU {
        int[] parent;
        int[] rank;
        Stack<int[]> history;

        DSU(int n) {
            parent = new int[n];
            rank = new int[n];
            history = new Stack<>();

            for (int i = 0; i < n; i++) {
                parent[i] = i;
                rank[i] = 0;
            }
        }

        int find(int x) {
            while (parent[x] != x) {
                x = parent[x];
            }
            return x;
        }

        boolean union(int a, int b) {
            int rootA = find(a);
            int rootB = find(b);

            if (rootA == rootB) {
                history.push(new int[]{-1, -1, -1});
                return false;
            }

            if (rank[rootA] < rank[rootB]) {
                int temp = rootA;
                rootA = rootB;
                rootB = temp;
            }

            history.push(new int[]{
                    rootB,
                    rootA,
                    rank[rootA]
            });

            parent[rootB] = rootA;

            if (rank[rootA] == rank[rootB]) {
                rank[rootA]++;
            }

            return true;
        }

        void rollback() {
            if (history.isEmpty())
                return;

            int[] state = history.pop();

            if (state[0] == -1)
                return;

            parent[state[0]] = state[0];
            rank[state[1]] = state[2];
        }
    }

    public static void main(String[] args) {
        System.out.println("WASTESENSE ROUTE CONNECTIVITY & SIMULATION");
        System.out.println("===========================================");

        // 8 Waste Collection Sectors (0 to 7)
        DSU dsu = new DSU(8);

        System.out.println("Establishing Waste Collection Routes...");
        System.out.println("- Connecting Sector 0 to Sector 1");
        dsu.union(0, 1);
        System.out.println("- Connecting Sector 1 to Sector 2");
        dsu.union(1, 2);
        System.out.println("- Connecting Sector 2 to Sector 3 (Main Collection Trunkline)");
        dsu.union(2, 3);
        System.out.println();

        System.out.println("Connectivity Check:");
        boolean connected = dsu.find(0) == dsu.find(3);
        System.out.println("Are Sector 0 and Sector 3 connected? " + connected);
        System.out.println();

        System.out.println("Simulating Road Closure / Route Blockage...");
        System.out.println("Rolling back the last connection (Sector 2 <-> Sector 3)...");
        dsu.rollback();
        System.out.println();

        System.out.println("Connectivity Check After Rollback:");
        connected = dsu.find(0) == dsu.find(3);
        System.out.println("Are Sector 0 and Sector 3 connected? " + connected);
        System.out.println();

        System.out.println("TIME COMPLEXITY");
        System.out.println("Find Operation   : O(log n)");
        System.out.println("Union Operation  : O(log n)");
        System.out.println("Rollback         : O(1)");
        System.out.println("Space Complexity : O(n + e) where e is history size");
    }
}
