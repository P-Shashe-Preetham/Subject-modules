#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdlib.h>

int main(int argc, char *argv[])
{
    int src, dest;
    char buffer[1024];
    ssize_t bytes;
    const char *src_file = "input.txt";
    const char *dest_file = "output.txt";

    printf("===================================================\n");
    printf(" Practical 2: Low-Level File Copy using System Calls\n");
    printf(" (open, read, write, close)\n");
    printf("===================================================\n");

    if (argc >= 3) {
        src_file = argv[1];
        dest_file = argv[2];
    }

    printf("Source File      : %s\n", src_file);
    printf("Destination File : %s\n", dest_file);

    src = open(src_file, O_RDONLY);
    if (src < 0)
    {
        perror("Error: Cannot open source file");
        return 1;
    }

    dest = open(dest_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (dest < 0)
    {
        perror("Error: Cannot create destination file");
        close(src);
        return 1;
    }

    size_t total_bytes = 0;

    while ((bytes = read(src, buffer, sizeof(buffer))) > 0)
    {
        if (write(dest, buffer, bytes) != bytes) {
            perror("Error: Failed to write all bytes");
            close(src);
            close(dest);
            return 1;
        }
        total_bytes += bytes;
    }

    if (bytes < 0) {
        perror("Error during file read");
    }

    close(src);
    close(dest);

    printf("File copied successfully! Total bytes copied: %zu\n", total_bytes);
    return 0;
}
