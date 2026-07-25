import java.util.*;

public class WasteSenseKnapsackOptimization {

    static class Item {
        int id;
        int weight;
        int value;
        double ratio;

        Item(int id, int weight, int value) {
            this.id = id;
            this.weight = weight;
            this.value = value;
            this.ratio = (double) value / weight;
        }
    }

    // 1. Dynamic Programming 0/1 Knapsack (Tabulation)
    public static int solve01Knapsack(int W, int[] weights, int[] values, int n) {
        int[][] dp = new int[n + 1][W + 1];

        for (int i = 0; i <= n; i++) {
            for (int w = 0; w <= W; w++) {
                if (i == 0 || w == 0) {
                    dp[i][w] = 0;
                } else if (weights[i - 1] <= w) {
                    dp[i][w] = Math.max(
                            values[i - 1] + dp[i - 1][w - weights[i - 1]],
                            dp[i - 1][w]
                    );
                } else {
                    dp[i][w] = dp[i - 1][w];
                }
            }
        }
        return dp[n][W];
    }

    // 2. Greedy Fractional Knapsack
    public static double solveFractionalKnapsack(int W, List<Item> items) {
        // Sort items by value/weight ratio descending
        items.sort((a, b) -> Double.compare(b.ratio, a.ratio));

        double totalValue = 0.0;
        int currentWeight = 0;

        System.out.println("Greedy Selection Steps (sorted by value/weight ratio):");
        for (Item item : items) {
            if (currentWeight + item.weight <= W) {
                currentWeight += item.weight;
                totalValue += item.value;
                System.out.printf("- Took whole Item %d (Weight: %d kg, Val: %d, Ratio: %.2f). Current load: %d/%d kg\n",
                        item.id, item.weight, item.value, item.ratio, currentWeight, W);
            } else {
                int remaining = W - currentWeight;
                double fraction = (double) remaining / item.weight;
                totalValue += item.value * fraction;
                System.out.printf("- Took %.2f fraction of Item %d (Weight: %d kg, Val: %d, Ratio: %.2f). Current load: %d/%d kg\n",
                        fraction, item.id, item.weight, item.value, item.ratio, W, W);
                break;
            }
        }
        return totalValue;
    }

    public static void main(String[] args) {
        System.out.println("WASTESENSE TRUCK LOAD OPTIMIZATION");
        System.out.println("==================================");

        int[] weights = {10, 20, 30};
        int[] values = {60, 100, 120};
        int W = 50; // Truck capacity in kg
        int n = weights.length;

        System.out.println("Available Waste Batches:");
        System.out.println("Batch 0 (Copper Scrap)  : Weight = 10 kg, Value = ₹60");
        System.out.println("Batch 1 (Aluminum Cans) : Weight = 20 kg, Value = ₹100");
        System.out.println("Batch 2 (E-Waste)       : Weight = 30 kg, Value = ₹120");
        System.out.println("Truck Capacity Limit    : " + W + " kg\n");

        // Test 1: 0/1 Knapsack (DP)
        System.out.println("1. Dynamic Programming 0/1 Knapsack Solution:");
        System.out.println("   (Batches must be collected as a whole - no splitting)");
        int maxVal01 = solve01Knapsack(W, weights, values, n);
        System.out.println("   Max value collected: ₹" + maxVal01);
        System.out.println();

        // Test 2: Fractional Knapsack (Greedy)
        System.out.println("2. Greedy Fractional Knapsack Solution:");
        System.out.println("   (Shredded recyclables - splitting is permitted)");
        List<Item> items = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            items.add(new Item(i, weights[i], values[i]));
        }
        double maxValFrac = solveFractionalKnapsack(W, items);
        System.out.println("   Max value collected: ₹" + maxValFrac);
        System.out.println();

        System.out.println("OBSERVATIONS");
        System.out.println("- Dynamic Programming guarantees the absolute optimal integer solution for 0/1 Knapsack (O(n * W) complexity).");
        System.out.println("- Greedy strategy yields the optimal solution for Fractional Knapsack in O(n log n) time due to sorting.");
        System.out.println("- For 0/1 Knapsack, the greedy ratio-based approach can fail to find the optimal solution.");
    }
}
