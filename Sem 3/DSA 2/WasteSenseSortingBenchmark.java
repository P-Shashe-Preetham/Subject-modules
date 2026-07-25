import java.util.*;

public class WasteSenseSortingBenchmark {

    // 1. Merge Sort
    public static void mergeSort(int[] arr, int l, int r) {
        if (l < r) {
            int m = l + (r - l) / 2;
            mergeSort(arr, l, m);
            mergeSort(arr, m + 1, r);
            merge(arr, l, m, r);
        }
    }

    private static void merge(int[] arr, int l, int m, int r) {
        int n1 = m - l + 1;
        int n2 = r - m;

        int[] L = new int[n1];
        int[] R = new int[n2];

        System.arraycopy(arr, l, L, 0, n1);
        System.arraycopy(arr, m + 1, R, 0, n2);

        int i = 0, j = 0, k = l;
        while (i < n1 && j < n2) {
            if (L[i] <= R[j]) {
                arr[k] = L[i++];
            } else {
                arr[k] = R[j++];
            }
            k++;
        }

        while (i < n1) {
            arr[k++] = L[i++];
        }
        while (j < n2) {
            arr[k++] = R[j++];
        }
    }

    // 2. Quick Sort
    public static void quickSort(int[] arr, int low, int high) {
        if (low < high) {
            int pi = partition(arr, low, high);
            quickSort(arr, low, pi - 1);
            quickSort(arr, pi + 1, high);
        }
    }

    private static int partition(int[] arr, int low, int high) {
        int pivot = arr[high];
        int i = (low - 1);
        for (int j = low; j < high; j++) {
            if (arr[j] < pivot) {
                i++;
                int temp = arr[i];
                arr[i] = arr[j];
                arr[j] = temp;
            }
        }
        int temp = arr[i + 1];
        arr[i + 1] = arr[high];
        arr[high] = temp;
        return i + 1;
    }

    // 3. Heap Sort
    public static void heapSort(int[] arr) {
        int n = arr.length;
        for (int i = n / 2 - 1; i >= 0; i--) {
            heapify(arr, n, i);
        }
        for (int i = n - 1; i > 0; i--) {
            int temp = arr[0];
            arr[0] = arr[i];
            arr[i] = temp;
            heapify(arr, i, 0);
        }
    }

    private static void heapify(int[] arr, int n, int i) {
        int largest = i;
        int l = 2 * i + 1;
        int r = 2 * i + 2;

        if (l < n && arr[l] > arr[largest]) {
            largest = l;
        }
        if (r < n && arr[r] > arr[largest]) {
            largest = r;
        }

        if (largest != i) {
            int swap = arr[i];
            arr[i] = arr[largest];
            arr[largest] = swap;
            heapify(arr, n, largest);
        }
    }

    // 4. Counting Sort
    public static void countingSort(int[] arr) {
        int n = arr.length;
        if (n == 0) return;

        int max = arr[0];
        int min = arr[0];
        for (int val : arr) {
            if (val > max) max = val;
            if (val < min) min = val;
        }

        int range = max - min + 1;
        int[] count = new int[range];
        int[] output = new int[n];

        for (int val : arr) {
            count[val - min]++;
        }

        for (int i = 1; i < count.length; i++) {
            count[i] += count[i - 1];
        }

        for (int i = n - 1; i >= 0; i--) {
            output[count[arr[i] - min] - 1] = arr[i];
            count[arr[i] - min]--;
        }

        System.arraycopy(output, 0, arr, 0, n);
    }

    // Benchmarking Helper
    private static long benchmark(String algo, int[] data) {
        int[] copy = data.clone();
        long startTime = System.nanoTime();
        switch (algo) {
            case "Merge":
                mergeSort(copy, 0, copy.length - 1);
                break;
            case "Quick":
                quickSort(copy, 0, copy.length - 1);
                break;
            case "Heap":
                heapSort(copy);
                break;
            case "Counting":
                countingSort(copy);
                break;
        }
        return System.nanoTime() - startTime;
    }

    public static void main(String[] args) {
        System.out.println("WASTESENSE ADVANCED SORTING BENCHMARKING");
        System.out.println("========================================\n");

        int size = 5000;
        int[] randomData = new int[size];
        Random rand = new Random(42);
        for (int i = 0; i < size; i++) {
            randomData[i] = rand.nextInt(101); // Waste levels from 0 to 100%
        }

        int[] sortedData = randomData.clone();
        Arrays.sort(sortedData);

        int[] reverseData = new int[size];
        for (int i = 0; i < size; i++) {
            reverseData[i] = sortedData[size - 1 - i];
        }

        String[] algos = {"Merge", "Quick", "Heap", "Counting"};

        System.out.println("Benchmarking on dataset of size " + size + " (fill level values 0-100):\n");

        // Random Dataset
        System.out.println("1. RANDOM DATASET:");
        for (String algo : algos) {
            long time = benchmark(algo, randomData);
            System.out.printf("%-15s : %,12d ns (%.3f ms)\n", algo + " Sort", time, time / 1e6);
        }
        System.out.println();

        // Sorted Dataset
        System.out.println("2. ALREADY SORTED DATASET:");
        for (String algo : algos) {
            long time = benchmark(algo, sortedData);
            System.out.printf("%-15s : %,12d ns (%.3f ms)\n", algo + " Sort", time, time / 1e6);
        }
        System.out.println();

        // Reverse Sorted Dataset
        System.out.println("3. REVERSE SORTED DATASET:");
        for (String algo : algos) {
            long time = benchmark(algo, reverseData);
            System.out.printf("%-15s : %,12d ns (%.3f ms)\n", algo + " Sort", time, time / 1e6);
        }
        System.out.println();

        System.out.println("TRADE-OFFS & ANALYSIS");
        System.out.println("---------------------");
        System.out.println("- Counting Sort runs in O(n + k) and is extremely fast for small range k (0-100).");
        System.out.println("- Merge Sort is stable and consistent at O(n log n) but uses O(n) extra space.");
        System.out.println("- Quick Sort is very fast in-place, but degrades to O(n^2) on sorted/reverse sorted data with simple pivot.");
        System.out.println("- Heap Sort is O(n log n) worst-case and in-place, but has poor cache locality compared to Quick/Merge.");
    }
}
