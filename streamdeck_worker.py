import ipaddress
import math
import os
import socket
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

from deck_layout import cue_keys, setup_page
from kiosk_session import quit_kiosk

BASE = 'http://127.0.0.1:8080'
POWER_SECONDS = 3
POWER_ACTIONS = ('reboot', 'poweroff')
NAVY = '#151b3b'
LOGO = Path(__file__).with_name('static') / 'nep-logo-deck.png'


class DeckPage:
    def __init__(self):
        self.lock = threading.Lock()
        self.page = 'setup'
        self.keys = []
        self.hold = None
        self.started = 0.0
        self.sent = False
        self.error = None

    def key_change(self, key, pressed, now):
        if not pressed:
            if self.hold and self.hold[0] == key:
                self.hold = None
            return None
        if not 0 <= key < len(self.keys):
            return None
        binding = self.keys[key][0]
        if binding in ('setup', 'cue'):
            self.page = binding
            self.keys = []
            self.hold = None
            self.error = None
        elif binding in POWER_ACTIONS:
            if self.hold is None and not self.sent:
                self.hold = (key, binding)
                self.started = now
                self.error = None
        elif binding == 'quit' and self.hold is None:
            return binding
        elif binding in ('next', 'clear') or type(binding) is int:
            return binding
        return None

    def countdown(self, now):
        if self.hold is None:
            return None
        seconds = math.ceil(POWER_SECONDS - (now - self.started))
        return self.hold[1], min(POWER_SECONDS, max(0, seconds))

    def take_power_action(self, now):
        countdown = self.countdown(now)
        if countdown is None or countdown[1] or self.sent:
            return None
        self.sent = True
        return countdown[0]


def pi_address():
    try:
        # UDP connect selects the routed interface without sending a packet.
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
            route.connect(('192.0.2.1', 9))
            candidates = [route.getsockname()[0]]
    except OSError:
        try:
            candidates = subprocess.check_output(
                ['hostname', '-I'], text=True, timeout=1
            ).split()
        except (OSError, subprocess.SubprocessError):
            candidates = []
    for address in candidates:
        try:
            parsed = ipaddress.IPv4Address(address)
        except ValueError:
            continue
        if not parsed.is_loopback and not parsed.is_link_local and not parsed.is_unspecified:
            octets = address.split('.')
            return 'IP\n' + '.'.join(octets[:2]) + '.\n' + '.'.join(octets[2:])
    return 'IP\nOffline'


def request_power(action):
    if action not in POWER_ACTIONS or os.getenv('EVS_ENABLE_POWER') != '1':
        return False
    try:
        subprocess.run(
            ['/usr/bin/sudo', '-n', '/usr/bin/systemctl', action],
            check=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError) as error:
        print(f'Power command failed: {error}', flush=True)
        return False
    return True


def queue_command(binding):
    if type(binding) is int:
        return {'action': 'add', 'index': binding}
    return {'action': binding}


@lru_cache(maxsize=32)
def key_font(size):
    from PIL import ImageFont
    return ImageFont.truetype('DejaVuSans-Bold.ttf', size)


def draw_control_icon(draw, action, center_x, top, size, color):
    left = center_x - size / 2
    right = left + size
    bottom = top + size * .82
    stroke = max(1, round(size * .10))
    if action == 'next':
        draw.polygon([(left, top), (left + size * .72, (top + bottom) / 2),
                      (left, bottom)], fill=color)
        draw.line([(right - stroke / 2, top), (right - stroke / 2, bottom)],
                  fill=color, width=stroke)
    else:
        lid = top + size * .19
        body_left = left + size * .16
        body_right = right - size * .16
        draw.line([(left + size * .05, lid), (right - size * .05, lid)],
                  fill=color, width=stroke)
        draw.line([(center_x - size * .14, top), (center_x + size * .14, top)],
                  fill=color, width=stroke)
        draw.line([(body_left, top + size * .32), (body_left, bottom),
                   (body_right, bottom), (body_right, top + size * .32)],
                  fill=color, width=stroke, joint='curve')


def paint_key(deck, index, face, helpers, logo):
    from PIL import ImageDraw

    binding, label, color = face
    if binding == 'logo':
        image = helpers.create_scaled_image(deck, logo, margins=[4] * 4, background=NAVY)
    else:
        image = helpers.create_image(deck, background=color)
        if label:
            draw = ImageDraw.Draw(image)
            rgb = image.getpixel((0, 0))
            foreground = 'black' if sum(rgb[:3]) / 3 > 150 else 'white'
            if binding not in ('ip', 'timer'):
                label = label[:20]
            is_control = binding in ('next', 'clear')
            available_height = image.height - 6
            center_y = image.height / 2
            if is_control:
                icon_size = min(image.width, image.height) * .27
                draw_control_icon(draw, binding, image.width / 2, image.height * .10,
                                  icon_size, foreground)
                available_height = image.height * .52
                center_y = image.height * .66
            starting_size = image.width // (2 if binding == 'timer' else 5)
            for size in range(max(8, starting_size), 6, -1):
                font = key_font(size)
                left, top, right, bottom = draw.multiline_textbbox(
                    (0, 0), label, font=font, spacing=2, align='center'
                )
                if right - left <= image.width - 6 and bottom - top <= available_height:
                    break
            draw.multiline_text(
                (image.width / 2, center_y), label, font=font, fill=foreground,
                spacing=2, anchor='mm', align='center',
            )
    deck.set_key_image(index, helpers.to_native_format(deck, image))


def run():
    import requests
    from PIL import Image
    from StreamDeck.DeviceManager import DeviceManager
    from StreamDeck.ImageHelpers import PILHelper

    def send_command(binding):
        if binding == 'quit':
            if not quit_kiosk():
                print('No EVS Cue Chromium kiosk session to close.', flush=True)
            return
        try:
            response = requests.post(
                BASE + '/api/action', json=queue_command(binding),
                headers={'X-EVS-Local': 'streamdeck'}, timeout=2,
            )
            response.raise_for_status()
        except requests.RequestException as error:
            print(error, flush=True)

    def read_state():
        try:
            response = requests.get(BASE + '/api/state', timeout=2)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            print(error, flush=True)
            return None

    def close_deck(deck):
        try:
            deck.close()
        except Exception as error:
            print(error, flush=True)

    def attach(deck, send):
        controller = DeckPage()

        def callback(_deck, key, pressed):
            with controller.lock:
                binding = controller.key_change(key, pressed, time.monotonic())
            if binding is not None:
                send.submit(send_command, binding)

        deck.open()
        try:
            deck.reset()
            deck.set_brightness(70)
            deck.set_key_callback(callback)
        except Exception:
            close_deck(deck)
            raise
        return deck, controller, []

    with Image.open(LOGO) as source:
        # Composite transparency for key-image helper versions that use plain paste.
        logo = Image.new('RGBA', source.size, NAVY)
        logo.alpha_composite(source.convert('RGBA'))
        logo = logo.convert('RGB')

    manager = DeviceManager()
    decks = {}
    state = {'buttons': [], 'queue': [], 'setup_keys': {}}
    address = 'IP\nOffline'
    next_scan = next_poll = 0.0
    poll = None
    power_requested = False
    with ThreadPoolExecutor(max_workers=1) as reads, ThreadPoolExecutor(max_workers=1) as sends:
        try:
            while True:
                now = time.monotonic()
                if now >= next_scan:
                    next_scan = now + 2
                    address = pi_address()
                    try:
                        for deck in manager.enumerate():
                            if deck.is_visual() and deck.id() not in decks:
                                rows, columns = deck.key_layout()
                                if rows >= 2 and columns >= 3:
                                    decks[deck.id()] = attach(deck, sends)
                    except Exception as error:
                        print(error, flush=True)

                if poll is not None and poll.done():
                    state = poll.result() or state
                    poll = None
                if poll is None and now >= next_poll:
                    next_poll = now + .5
                    poll = reads.submit(read_state)

                for device_id, (deck, controller, previous) in list(decks.items()):
                    try:
                        if not deck.is_open():
                            raise OSError('Stream Deck disconnected')
                        with controller.lock, deck:
                            checked_at = time.monotonic()
                            if controller.page == 'setup':
                                keys = setup_page(
                                    deck.key_count(), deck.key_layout()[1], address,
                                    controller.countdown(checked_at), controller.error,
                                )
                            else:
                                keys = cue_keys(
                                    deck.key_count(), state.get('setup_keys', {}), state['buttons'],
                                    len(state['queue']), state.get('next_keys', {}), state.get('clear_keys'),
                                    state.get('colour_layouts'),
                                )
                            for index, face in enumerate(keys):
                                if index >= len(previous) or face != previous[index]:
                                    paint_key(deck, index, face, PILHelper, logo)
                            previous[:] = keys
                            controller.keys = keys
                            action = None
                            countdown = controller.countdown(checked_at)
                            if countdown and countdown[1] == 0 and not power_requested:
                                held_key = controller.hold[0]
                                if deck.connected() and deck.key_states()[held_key]:
                                    action = controller.take_power_action(checked_at)
                                else:
                                    controller.hold = None
                        if action:
                            power_requested = request_power(action)
                            if not power_requested:
                                with controller.lock:
                                    controller.error = action
                                    controller.hold = None
                                    controller.sent = False
                    except Exception as error:
                        print(error, flush=True)
                        close_deck(deck)
                        del decks[device_id]
                time.sleep(.05)
        finally:
            for deck, _, _ in decks.values():
                close_deck(deck)


if __name__ == '__main__':
    run()
