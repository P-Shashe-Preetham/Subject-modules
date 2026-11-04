#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/mman.h>

void print_inode_info(const char *label, const char *path) {
    struct stat st;
    if (lstat(path, &st) < 0) {
        printf("  [%s] '%s' -> Does not exist (or broken symlink)\n", label, path);
        return;
    }

    printf("  %-16s: File: %-18s | Inode: %-10lu | Links: %-2lu | Size: %-5ld bytes | Type: %s\n",
           label, path, (unsigned long)st.st_ino, (unsigned long)st.st_nlink,
           (long)st.st_size,
           S_ISLNK(st.st_mode) ? "Symbolic Link" :
           S_ISREG(st.st_mode) ? "Regular File"  : "Other");
}

void demo_inodes_and_links(void) {
    const char *orig_file = "test_target.txt";
    const char *hard_link = "test_hardlink.txt";
    const char *soft_link = "test_softlink.txt";

    printf("\n============================================================\n");
    printf(" [PART 1] Inodes, Hard Links, and Symbolic Links\n");
    printf("============================================================\n");

    unlink(orig_file);
    unlink(hard_link);
    unlink(soft_link);

    int fd = open(orig_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open target file"); return; }
    const char *content = "Original File Data Content for Inode Testing.\n";
    if (write(fd, content, strlen(content)) < 0) {}
    close(fd);

    printf("Step 1: Created original file '%s'\n", orig_file);
    print_inode_info("Original File", orig_file);

    printf("\nStep 2: Creating Hard Link: link(\"%s\", \"%s\")...\n", orig_file, hard_link);
    if (link(orig_file, hard_link) < 0) {
        perror("link() failed");
    } else {
        print_inode_info("Original File", orig_file);
        print_inode_info("Hard Link", hard_link);
        printf("  -> Key Concept: Hard link shares the EXACT SAME Inode number!\n");
        printf("     The link count (st_nlink) increments from 1 to 2.\n");
    }

    printf("\nStep 3: Creating Symbolic Link: symlink(\"%s\", \"%s\")...\n", orig_file, soft_link);
    if (symlink(orig_file, soft_link) < 0) {
        perror("symlink() failed");
    } else {
        print_inode_info("Original File", orig_file);
        print_inode_info("Symbolic Link", soft_link);
        printf("  -> Key Concept: Symbolic link receives a NEW, DISTINCT Inode number!\n");
        printf("     It stores the path string of the target file inside its data block.\n");
    }

    printf("\nStep 4: Deleting original file: unlink(\"%s\")...\n", orig_file);
    unlink(orig_file);
    print_inode_info("Original File", orig_file);
    print_inode_info("Hard Link", hard_link);
    print_inode_info("Symbolic Link", soft_link);
    printf("  -> Key Concept: Hard link remains valid and data is preserved!\n");
    printf("     Symbolic link now becomes a DANGLING / BROKEN link.\n");

    unlink(hard_link);
    unlink(soft_link);
}

void demo_mmap_io(void) {
    const char *mmap_filename = "mmap_demo.txt";
    size_t file_size = 256;

    printf("\n============================================================\n");
    printf(" [PART 2] Memory-Mapped File I/O via mmap()\n");
    printf("============================================================\n");

    int fd = open(mmap_filename, O_RDWR | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open mmap file"); return; }
    if (ftruncate(fd, file_size) < 0) { perror("ftruncate"); close(fd); return; }

    printf("Step 1: Mapping file '%s' into virtual memory address space...\n", mmap_filename);

    char *map_ptr = (char *)mmap(NULL, file_size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (map_ptr == MAP_FAILED) {
        perror("mmap failed");
        close(fd);
        return;
    }
    close(fd);

    printf("  File mapped successfully at Virtual Address: %p\n", (void *)map_ptr);

    printf("\nStep 2: Writing data directly to pointer memory (Zero-Copy)...\n");
    snprintf(map_ptr, file_size,
             "Hello from Memory-Mapped I/O! Modified directly in RAM via mmap() pointer.\n"
             "Operating Systems - Practical 10.\n");

    printf("  Memory pointer content: \n  \"%s\"\n", map_ptr);

    printf("Step 3: Flushing pages to disk using msync(MS_SYNC)...\n");
    if (msync(map_ptr, file_size, MS_SYNC) < 0) {
        perror("msync failed");
    }

    printf("Step 4: Releasing mapping using munmap()...\n");
    munmap(map_ptr, file_size);

    printf("\nStep 5: Verifying file content persisted on disk:\n");
    int read_fd = open(mmap_filename, O_RDONLY);
    if (read_fd >= 0) {
        char verify_buf[256];
        ssize_t n = read(read_fd, verify_buf, sizeof(verify_buf) - 1);
        if (n > 0) {
            verify_buf[n] = '\0';
            printf("  Disk Content Read Back: \n  %s", verify_buf);
        }
        close(read_fd);
    }
    unlink(mmap_filename);

    printf("============================================================\n");
    printf(" mmap() Summary: Replaces read()/write() syscall overhead\n");
    printf(" with direct page-table memory accesses (Zero-Copy I/O).\n");
    printf("============================================================\n");
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 10: Inode Structures, Links & Memory-Mapped I/O\n");
    printf("============================================================\n");

    demo_inodes_and_links();
    demo_mmap_io();

    return EXIT_SUCCESS;
}
