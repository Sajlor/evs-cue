"""Private entry point for the packaged SwiftUI app."""
import ctypes.util
from pathlib import Path
import sys


def load_hid():
    from StreamDeck.Transport.LibUSBHIDAPI import LibUSBHIDAPI
    # Bypass the library's Homebrew and global library search on the target Mac.
    library = Path(sys._MEIPASS) / "libhidapi.dylib"
    # Let StreamDeck initialize all function signatures before it caches the handle.
    original = ctypes.util.find_library
    LibUSBHIDAPI.Library.HOMEBREW_PREFIX = sys._MEIPASS
    try:
        ctypes.util.find_library = lambda name: str(library) if name == "hidapi" else original(name)
        dll = LibUSBHIDAPI.Library().hidapi
    finally:
        ctypes.util.find_library = original
    if Path(dll._name).resolve() != library.resolve():
        raise RuntimeError("HIDAPI must come from this bundle")
    return dll


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "engine":
        from macos.native import main
        main()
    elif mode == "xl":
        load_hid()
        from macos.xl import main
        sys.exit(main())
    elif mode == "probe":
        from StreamDeck.DeviceManager import DeviceManager
        from macos.poc import render
        from StreamDeck.Devices.StreamDeckXL import StreamDeckXL
        from StreamDeck.Transport.Dummy import Dummy
        dll = load_hid()
        print("HIDAPI", dll._name)
        print("Key bytes", len(render(StreamDeckXL(Dummy.Device(0, 0)), (0, "REPLAY", "#1565c0"))))
        print("Devices", [d.deck_type() for d in DeviceManager().enumerate()])
    else:
        sys.exit("Unknown worker mode")
