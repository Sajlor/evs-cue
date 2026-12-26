"""One XL connection owned by the native console. No USB polling on exit."""
import os
import sys
import threading

from macos.poc import operate


def connect(port, token, stop, ready):
    from StreamDeck.DeviceManager import DeviceManager
    devices = [d for d in DeviceManager().enumerate()
               if d.key_count() == 32 and "XL" in d.deck_type()]
    if len(devices) != 1:
        raise RuntimeError("Connect exactly one Stream Deck XL")
    operate(devices[0], endpoint=f"http://127.0.0.1:{int(port)}", token=token,
            stop=stop, ready=ready)


def main():
    port, token = sys.stdin.buffer.readline().decode().split()
    stop = threading.Event()

    def watch_parent():
        os.read(0, 1)
        stop.set()

    threading.Thread(target=watch_parent, daemon=True).start()
    try:
        connect(port, token, stop, lambda: print("READY", flush=True))
    except Exception as error:
        # Never include session details in the diagnostic channel.
        print(type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
