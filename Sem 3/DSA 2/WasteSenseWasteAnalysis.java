public class WasteSenseWasteAnalysis {

    static class FenwickTree {
        int[] bit;
        int n;

        FenwickTree(int n) {
            this.n = n;
            bit = new int[n + 1];
        }

        void update(int index, int value) {
            while (index <= n) {
                bit[index] += value;
                index += index & (-index);
            }
        }

        int prefixSum(int index) {
            int sum = 0;
            while (index > 0) {
                sum += bit[index];
                index -= index & (-index);
            }
            return sum;
        }

        int rangeSum(int left, int right) {
            return prefixSum(right) - prefixSum(left - 1);
        }
    }

    public static void main(String[] args) {
        System.out.println("WASTESENSE DAILY WASTE COLLECTION & ANALYTICS");
        System.out.println("===============================================");

        // Daily waste collected (in kg) for 14 days
        int[] dailyWaste = {
                1200, 800, 0, 2400,
                1500, 600, 0, 0,
                3500, 0, 1100,
                950, 700, 0
        };

        FenwickTree ft = new FenwickTree(dailyWaste.length);

        for (int i = 0; i < dailyWaste.length; i++) {
            ft.update(i + 1, dailyWaste[i]);
        }

        System.out.println("Daily Waste Collection Records (kg):");
        for (int i = 0; i < dailyWaste.length; i++) {
            System.out.println("Day " + (i + 1) + ": " + dailyWaste[i] + " kg");
        }
        System.out.println();

        int prefix12 = ft.prefixSum(12);
        int prefix4 = ft.prefixSum(4);
        int range = ft.rangeSum(5, 12);

        System.out.println("Prefix Sum Queries:");
        System.out.println("- Total Waste Collected up to Day 12: " + prefix12 + " kg");
        System.out.println("- Total Waste Collected up to Day 4:  " + prefix4 + " kg");
        System.out.println();

        System.out.println("Range Sum Query:");
        System.out.println("- Total Waste Collected from Day 5 to Day 12: " + range + " kg");
        System.out.println();

        System.out.println("Updating Collection Record...");
        System.out.println("Adding 500 kg to Day 7 due to delayed report...");
        ft.update(7, 500);
        dailyWaste[6] += 500;

        System.out.println("New Total Waste Collected from Day 5 to Day 12: " + ft.rangeSum(5, 12) + " kg");
        System.out.println();

        System.out.println("OBSERVATIONS");
        System.out.println("- Fenwick Tree (Binary Indexed Tree) stores prefix sums efficiently.");
        System.out.println("- Point updates and Range sum queries are both executed in O(log n) time.");
        System.out.println("- Highly suitable for smart city data dashboards showing real-time cumulative recycling weights.");
        System.out.println();

        System.out.println("TIME COMPLEXITY");
        System.out.println("Update Operation      : O(log n)");
        System.out.println("Prefix Sum Query      : O(log n)");
        System.out.println("Range Sum Query       : O(log n)");
        System.out.println("Space Complexity      : O(n)");
    }
}
