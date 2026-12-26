"""Run in a separate interpreter to isolate app.py import-time state."""
import os
import tempfile
import threading
import unittest
from unittest.mock import patch

import requests
from waitress import create_server
from macos import poc


class Trial(unittest.TestCase):
    def test_loopback(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, EVS_DATA=folder):
            server = create_server(poc.engine(), host='127.0.0.1', port=0)
            stop = threading.Event()

            def serve():
                while not stop.is_set():
                    server.asyncore.loop(timeout=.05, map=server._map, count=1)

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            try:
                with patch.object(poc, 'BASE', f'http://127.0.0.1:{server.effective_port}'), requests.Session() as client:
                    client.trust_env = False
                    self.exercise(client)
            finally:
                stop.set()
                thread.join(2)
                self.assertFalse(thread.is_alive())
                server.task_dispatcher.shutdown()
                server.close()
                server.asyncore.close_all(map=server._map)

    def exercise(self, client):
        def state():
            return client.get(poc.BASE + '/api/state', timeout=2).json()

        self.assertEqual(client.get(poc.BASE + '/monitor', timeout=2).status_code, 200)
        for path in ('/config', '/api/update', '/api/reboot', '/api/shutdown'):
            self.assertEqual(client.post(poc.BASE + path, timeout=2).status_code, 404)
        for action in ('reboot', 'poweroff', 'shutdown'):
            response = client.post(poc.BASE + '/api/action', json={'action': action},
                                   headers={'X-EVS-Local': 'streamdeck'}, timeout=2)
            self.assertEqual(response.status_code, 400)
        for size in (6, 15, 32):
            initial = state()
            self.assertEqual({f[0] for f in poc.faces(size, initial, True)}, {'cue', 'empty'})
            keys = [f[0] for f in poc.faces(size, initial, False)]
            self.assertTrue(set(keys) <= set(range(7)) | {'empty', 'setup', 'next', 'clear'})
            for key in (0, 1):
                poc.dispatch(client, keys[key])
            self.assertEqual(state()['queue'], initial['buttons'][:2])
            poc.dispatch(client, keys[-2])
            self.assertEqual(state()['queue'], initial['buttons'][1:2])
            poc.dispatch(client, keys[-1])
            self.assertEqual(state()['queue'], [])

        from unittest.mock import Mock
        from StreamDeck.Devices.StreamDeckMini import StreamDeckMini
        from StreamDeck.Devices.StreamDeckOriginal import StreamDeckOriginal
        from StreamDeck.Devices.StreamDeckXL import StreamDeckXL

        for model in (StreamDeckMini, StreamDeckOriginal, StreamDeckXL):
            device = model(Mock())
            deck = Mock()
            deck.key_image_format = device.key_image_format
            deck.key_count = device.key_count
            deck.is_open.side_effect = [True, True, False]

            def tap(_delay):
                callback = deck.set_key_callback.call_args.args[0]
                callback(deck, 0, True)
                callback(deck, 0, False)

            with patch.object(poc.time, 'sleep', tap):
                poc.operate(deck)
            deck.close.assert_called_once()
            self.assertTrue(all(call.args[1] for call in deck.set_key_image.call_args_list))
            self.assertEqual(state()['queue'], initial['buttons'][:1])
            poc.dispatch(client, 'clear')
