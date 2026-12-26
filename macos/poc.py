"""M1 developer probe. Run from repository root with python -m macos.poc."""
import argparse
import os
import time
from pathlib import Path
from queue import SimpleQueue

import requests
from deck_layout import cue_keys

BASE = 'http://127.0.0.1:8080'


def engine():
    os.environ.setdefault('EVS_DATA', str(Path.home() / 'Library/Application Support/EVS Cue M1'))
    from app import app
    from werkzeug.exceptions import NotFound

    # Limit the prototype to the monitor and queue. No Pi admin or update UI.
    def local(environ, start_response):
        if environ['PATH_INFO'] not in {'/', '/monitor', '/logo.png', '/api/state', '/api/action'} \
                and not environ['PATH_INFO'].startswith('/static/'):
            return NotFound()(environ, start_response)
        return app(environ, start_response)
    return local


def faces(size, state, setup):
    if setup:
        return [('cue', 'Cue', '#15539e')] + [('empty', '', '#10162c')] * (size - 1)
    return cue_keys(size, state['setup_keys'], state['buttons'], len(state['queue']),
                    state['next_keys'], state['clear_keys'], state['colour_layouts'])


def dispatch(session, binding, endpoint=None):
    if type(binding) is int:
        body = {'action': 'add', 'index': binding}
    elif binding in ('next', 'clear'):
        body = {'action': binding}
    else:
        return
    session.post((endpoint or BASE) + '/api/action', json=body, timeout=1, allow_redirects=False,
                 headers={} if endpoint else {'X-EVS-Local': 'streamdeck'}).raise_for_status()


def render(deck, face):
    from PIL import ImageDraw, ImageFont
    from StreamDeck.ImageHelpers import PILHelper
    _, label, colour = face
    image = PILHelper.create_key_image(deck, background=colour)
    draw = ImageDraw.Draw(image)
    w, h = image.size
    font = ImageFont.load_default(size=max(9, w // 6))
    draw.multiline_text((w / 2, h / 2), label[:12], fill='white', font=font,
                        anchor='mm', align='center', stroke_width=1, stroke_fill='black')
    return PILHelper.to_native_key_format(deck, image)


def operate(deck, *, endpoint=None, token=None, stop=None, ready=None):
    presses = SimpleQueue()
    displayed = []
    setup = endpoint is None

    def pressed(_, key, down):
        current = displayed
        if down and 0 <= key < len(current):
            presses.put(current[key][0])

    with requests.Session() as session:
        session.trust_env = False
        if endpoint:
            if not token:
                raise ValueError("Missing native session")
            session.auth = ("admin", token)
            session.headers["X-EVS-Session"] = token
        deck.open()
        try:
            deck.reset()
            deck.set_key_callback(pressed)
            while (stop is None or not stop.is_set()) and deck.is_open() and deck.connected():
                response = session.get((endpoint or BASE) + '/api/state', timeout=1, allow_redirects=False)
                response.raise_for_status()
                page = faces(deck.key_count(), response.json(), setup)
                for key, face in enumerate(page):
                    if not displayed or displayed[key] != face:
                        deck.set_key_image(key, render(deck, face))
                first = not displayed
                displayed = page
                if first and ready:
                    ready()
                time.sleep(.1)
                while not presses.empty() and (stop is None or not stop.is_set()):
                    binding = presses.get()
                    if binding in ('setup', 'cue'):
                        setup = binding == 'setup'
                    else:
                        dispatch(session, binding, endpoint)
        finally:
            try:
                if stop is not None and deck.is_open():
                    deck.reset()
            finally:
                deck.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['server', 'probe', 'deck'])
    mode = parser.parse_args().mode
    if mode == 'server':
        from waitress import serve
        serve(engine(), host='127.0.0.1', port=8080)
        return
    from StreamDeck.DeviceManager import DeviceManager
    devices = DeviceManager().enumerate()
    print(f'Devices found: {len(devices)}')
    if mode == 'deck':
        if len(devices) != 1 or devices[0].key_count() not in (6, 15, 32):
            parser.error('Connect one Mini, Standard or XL and close Elgato software.')
        operate(devices[0])


if __name__ == '__main__':
    main()
