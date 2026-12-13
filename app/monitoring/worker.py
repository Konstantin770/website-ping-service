import os
import time


def main():
    interval = int(os.environ["CHECK_INTERVAL"])

    print("Monitoring worker started", flush=True)

    while True:
        print("Monitoring cycle", flush=True)
        time.sleep(interval)


if __name__ == "__main__":
    main()
