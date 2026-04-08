import threading
import time
import random
import tkinter as tk

BUFFER_SIZE = 5
buffer = []

empty = threading.Semaphore(BUFFER_SIZE)
full = threading.Semaphore(0)
mutex = threading.Lock()

running = False
produced_count = 0
consumed_count = 0

producer_thread = None
consumer_thread = None

# GUI
root = tk.Tk()
root.title("Producer-Consumer GUI")
root.geometry("500x450")

buffer_label = tk.Label(root, text="Buffer: []", font=("Arial", 12))
buffer_label.pack(pady=10)

status_label = tk.Label(root, text="Status: Waiting...", font=("Arial", 12))
status_label.pack(pady=10)

count_label = tk.Label(root, text="Produced: 0 | Consumed: 0", font=("Arial", 12))
count_label.pack(pady=10)

indicator = tk.Label(root, text="Buffer Status", font=("Arial", 12), bg="lightgray", width=20)
indicator.pack(pady=10)

# Update GUI safely
def update_gui():
    root.after(0, lambda: buffer_label.config(text=f"Buffer: {buffer}"))
    root.after(0, lambda: count_label.config(
        text=f"Produced: {produced_count} | Consumed: {consumed_count}"
    ))

    if len(buffer) == 0:
        root.after(0, lambda: indicator.config(text="Empty", bg="red"))
    elif len(buffer) == BUFFER_SIZE:
        root.after(0, lambda: indicator.config(text="Full", bg="green"))
    else:
        root.after(0, lambda: indicator.config(text="Normal", bg="yellow"))

# Producer
def producer():
    global produced_count, running
    while running:
        item = random.randint(1, 100)

        if not empty.acquire(timeout=1):
            continue

        with mutex:
            buffer.append(item)
            produced_count += 1

        root.after(0, lambda: status_label.config(text=f"Produced: {item}"))
        update_gui()

        full.release()
        time.sleep(1)

# Consumer
def consumer():
    global consumed_count, running
    while running:

        if not full.acquire(timeout=1):
            continue

        with mutex:
            if buffer:
                item = buffer.pop(0)
                consumed_count += 1
            else:
                continue

        root.after(0, lambda: status_label.config(text=f"Consumed: {item}"))
        update_gui()

        empty.release()
        time.sleep(1)

# Start
def start():
    global running, producer_thread, consumer_thread

    if running:   # prevent multiple starts
        return

    running = True

    producer_thread = threading.Thread(target=producer)
    consumer_thread = threading.Thread(target=consumer)

    producer_thread.start()
    consumer_thread.start()

# Stop
def stop():
    global running
    running = False
    status_label.config(text="Stopped")

# Clear Buffer
def clear_buffer():
    global buffer
    with mutex:
        buffer.clear()
    update_gui()
    status_label.config(text="Buffer Cleared")

# Buttons
tk.Button(root, text="Start", command=start, width=10).pack(pady=5)
tk.Button(root, text="Stop", command=stop, width=10).pack(pady=5)
tk.Button(root, text="Clear Buffer", command=clear_buffer, width=15).pack(pady=5)

root.mainloop()