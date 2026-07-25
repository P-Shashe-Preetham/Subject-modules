import java.util.Scanner;

public class QuickSortFirstPivot {

    static int partition(int[] arr, int low, int high) {

        int pivot = arr[low];   // first element as pivot
        int i = low;
        int j = high;

        while (i < j) {

            // Move i right (skip pivot itself using i < high)
            while (i < high && arr[i] <= pivot) {
                i++;
            }

            // Move j left
            while (arr[j] > pivot) {
                j--;
            }

            // Swap when both conditions fail
            if (i < j) {
                int temp = arr[i];
                arr[i] = arr[j];
                arr[j] = temp;
            }
        }

        // Final swap: pivot with j
        int temp = arr[low];
        arr[low] = arr[j];
        arr[j] = temp;

        return j;
    }

    static void quickSort(int[] arr, int low, int high) {
        if (low < high) {
            int p = partition(arr, low, high);
            quickSort(arr, low, p - 1);
            quickSort(arr, p + 1, high);
        }
    }

    public static void main(String[] args) {

        Scanner sc = new Scanner(System.in);

        System.out.print("Enter number of elements: ");
        int n = sc.nextInt();

        int[] arr = new int[n];
        System.out.println("Enter elements:");
        for (int k = 0; k < n; k++) {
            arr[k] = sc.nextInt();
        }

        quickSort(arr, 0, n - 1);

        System.out.println("Sorted array:");
        for (int x : arr) {
            System.out.print(x + " ");
        }
    }
}
