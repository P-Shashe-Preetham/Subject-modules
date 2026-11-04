# Pipes and Named Pipes (FIFOs)

This folder contains programs from `pipes.docx`.

## Programs

1. **`fifo_create.c`**: Creates a Named Pipe (FIFO) using `mkfifo()`.
2. **`fifo_write.c`**: Opens `myfifo` in write-only mode (`O_WRONLY`) and sends a message.
3. **`fifo_read.c`**: Opens `myfifo` in read-only mode (`O_RDONLY`) and receives the message.
4. **`pipe_demo.c`**: Anonymous pipe IPC between parent and child processes.

## How to Run

### Testing Named Pipe (FIFO):
First compile:
```bash
gcc fifo_create.c -o fifo_create
gcc fifo_write.c -o fifo_write
gcc fifo_read.c -o fifo_read
```

Step 1: Create the FIFO:
```bash
./fifo_create
```

Step 2: Open two terminals (or run in background):
- In Terminal 1 (Reader):
  ```bash
  ./fifo_read
  ```
- In Terminal 2 (Writer):
  ```bash
  ./fifo_write
  ```

### Testing Anonymous Pipe:
```bash
gcc pipe_demo.c -o pipe_demo
./pipe_demo
```
