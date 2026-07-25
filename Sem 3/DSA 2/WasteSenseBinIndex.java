public class WasteSenseBinIndex {

    static class AVLNode {
        int key, height;
        AVLNode left, right;

        AVLNode(int key) {
            this.key = key;
            height = 1;
        }
    }

    static class AVLTree {

        int height(AVLNode n) {
            return (n == null) ? 0 : n.height;
        }

        int getBalance(AVLNode n) {
            return (n == null) ? 0 :
                    height(n.left) - height(n.right);
        }

        AVLNode rotateRight(AVLNode y) {
            AVLNode x = y.left;
            AVLNode t2 = x.right;

            x.right = y;
            y.left = t2;

            y.height = Math.max(height(y.left),
                    height(y.right)) + 1;

            x.height = Math.max(height(x.left),
                    height(x.right)) + 1;

            return x;
        }

        AVLNode rotateLeft(AVLNode x) {
            AVLNode y = x.right;
            AVLNode t2 = y.left;

            y.left = x;
            x.right = t2;

            x.height = Math.max(height(x.left),
                    height(x.right)) + 1;

            y.height = Math.max(height(y.left),
                    height(y.right)) + 1;

            return y;
        }

        AVLNode insert(AVLNode node, int key) {
            if (node == null)
                return new AVLNode(key);

            if (key < node.key)
                node.left = insert(node.left, key);
            else if (key > node.key)
                node.right = insert(node.right, key);
            else
                return node;

            node.height = 1 + Math.max(
                    height(node.left),
                    height(node.right));

            int balance = getBalance(node);

            // LL Case
            if (balance > 1 && key < node.left.key)
                return rotateRight(node);

            // RR Case
            if (balance < -1 && key > node.right.key)
                return rotateLeft(node);

            // LR Case
            if (balance > 1 && key > node.left.key) {
                node.left = rotateLeft(node.left);
                return rotateRight(node);
            }

            // RL Case
            if (balance < -1 && key < node.right.key) {
                node.right = rotateRight(node.right);
                return rotateLeft(node);
            }

            return node;
        }

        AVLNode minValueNode(AVLNode node) {
            AVLNode current = node;
            while (current.left != null)
                current = current.left;
            return current;
        }

        AVLNode delete(AVLNode root, int key) {
            if (root == null)
                return root;

            if (key < root.key)
                root.left = delete(root.left, key);
            else if (key > root.key)
                root.right = delete(root.right, key);
            else {
                if ((root.left == null) || (root.right == null)) {
                    AVLNode temp = (root.left != null) ? root.left : root.right;

                    if (temp == null) {
                        root = null;
                    } else {
                        root = temp;
                    }
                } else {
                    AVLNode temp = minValueNode(root.right);
                    root.key = temp.key;
                    root.right = delete(root.right, temp.key);
                }
            }

            if (root == null)
                return root;

            root.height = 1 + Math.max(
                    height(root.left),
                    height(root.right));

            int balance = getBalance(root);

            // LL Case
            if (balance > 1 && getBalance(root.left) >= 0)
                return rotateRight(root);

            // LR Case
            if (balance > 1 && getBalance(root.left) < 0) {
                root.left = rotateLeft(root.left);
                return rotateRight(root);
            }

            // RR Case
            if (balance < -1 && getBalance(root.right) <= 0)
                return rotateLeft(root);

            // RL Case
            if (balance < -1 && getBalance(root.right) > 0) {
                root.right = rotateRight(root.right);
                return rotateLeft(root);
            }

            return root;
        }

        void inorder(AVLNode root) {
            if (root != null) {
                inorder(root.left);
                System.out.print(root.key + " ");
                inorder(root.right);
            }
        }
    }

    public static void main(String[] args) {
        AVLTree tree = new AVLTree();
        AVLNode root = null;

        int[] ids = {
                100, 110, 115, 120, 125, 130,
                140, 145, 150, 155, 160, 165, 170
        };

        System.out.println("WASTESENSE SMART BIN LEVEL INDEX SYSTEM");
        System.out.println("=========================================");
        System.out.println("Registering Smart Bins (Sorted insertion by ID):");

        for (int id : ids) {
            root = tree.insert(root, id);
            System.out.print(id + " ");
        }

        System.out.println("\n");
        System.out.println("AVL Tree Inorder Traversal (Index representation):");
        tree.inorder(root);

        System.out.println("\n\nInitial AVL Tree Height = " + root.height);
        System.out.println("Note: A traditional BST with this sorted input would have a skewed height of " + ids.length + ".");

        System.out.println("\nDeactivating and Deleting Bin 110 (Routine Maintenance)...");
        root = tree.delete(root, 110);

        System.out.println("Deactivating and Deleting Bin 150 (Replacement)...");
        root = tree.delete(root, 150);

        System.out.println("Deactivating and Deleting Bin 130 (Relocation)...");
        root = tree.delete(root, 130);

        System.out.println("\nFinal Active Bins Index (Inorder):");
        tree.inorder(root);

        System.out.println("\n\nFinal AVL Tree Height = " + root.height);
    }
}
