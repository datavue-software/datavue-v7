import threading
import time
import msvcrt  # Only works on Windows
import sys

timeout = 10
last_keypress_time = time.time()

def timeout_checker():
    while True:
        if time.time() - last_keypress_time > timeout:
            print("\nNo input received for 10 seconds. Exiting.")
            sys.exit()
        time.sleep(1)

def main():
    global last_keypress_time
    print("Type something. The app will exit if you stop typing for 10 seconds.\n")

    threading.Thread(target=timeout_checker, daemon=True).start()

    buffer = ''
    while True:
        if msvcrt.kbhit():
            char = msvcrt.getwch()
            last_keypress_time = time.time()

            if char in ['\r', '\n']:
                print(f"You typed: {buffer}")
                buffer = ''
            elif char == '\b':
                buffer = buffer[:-1]
                print('\b \b', end='', flush=True)
            else:
                buffer += char
                print(char, end='', flush=True)

if __name__ == "__main__":
    main()