import base64
import io
import os
import tempfile
import unittest
import zipfile
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from PIL import Image


class CueWorkflowTest(unittest.TestCase):
    def setUp(self):
        fixtures = ExitStack()
        self.addCleanup(fixtures.close)
        data = Path(fixtures.enter_context(tempfile.TemporaryDirectory()))
        fixtures.enter_context(patch.dict(os.environ, EVS_DATA=str(data)))
        import app as server

        fixtures.enter_context(patch.multiple(
            server, data=data, logo_path=data / 'logo.png',
            config=server.defaults, setup_keys={}, next_keys={}, clear_keys={}, colour_layouts={}, monitor_title=server.DEFAULT_MONITOR_TITLE, queue=[], PASSWORD='test-password',
        ))
        self.server = server
        self.data = data
        self.client = server.app.test_client()
        token = base64.b64encode(b'admin:test-password').decode()
        self.admin = {'Authorization': f'Basic {token}'}
        self.deck = {'X-EVS-Local': 'streamdeck'}

    def state(self):
        return self.client.get('/api/state').get_json()

    def act(self, action, index=None):
        response = self.client.post(
            '/api/action', json={'action': action, 'index': index}, headers=self.deck
        )
        self.assertEqual(response.status_code, 200)

    def test_web_config_and_stream_deck_fifo(self):
        self.assertEqual(self.client.get('/config').status_code, 401)
        self.assertEqual(self.client.get('/config', headers=self.admin).status_code, 200)
        self.assertEqual(self.client.get('/monitor').status_code, 200)

        buttons = [{'name': 'RED', 'color': '#ff0000'}, {'name': 'BLUE', 'color': '#0000ff'}]
        saved = self.client.post('/api/config', json=buttons, headers=self.admin)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(self.state()['buttons'], buttons)
        for index in [0, 1] * 4:
            self.act('add', index)
        self.assertEqual(self.state()['queue'], buttons * 4)
        self.act('next')
        self.assertEqual(self.state()['queue'], (buttons * 4)[1:])
        self.act('clear')
        self.assertEqual(self.state()['queue'], [])

    def test_installer_password_and_release_metadata(self):
        self.assertEqual(self.client.get('/config', headers=self.admin).status_code, 200)
        with patch.object(self.server, 'PASSWORD', ''):
            self.assertEqual(self.client.get('/config').status_code, 503)
            self.assertEqual(self.client.get('/monitor').status_code, 200)
        password_file = self.data / 'webconfig-password'
        password_file.write_text('choice with spaces\n')
        with patch.dict(os.environ, EVS_CONFIG_PASSWORD=''):
            self.assertEqual(self.server.load_password(self.data), 'choice with spaces')
        with patch.dict(os.environ, EVS_CONFIG_PASSWORD='systemd-override'):
            self.assertEqual(self.server.load_password(self.data), 'systemd-override')
        page = self.client.get('/config', headers=self.admin).get_data(as_text=True)
        self.assertIn(self.server.release['version'], page)
        self.assertIn(self.server.release['display_date'], page)

    def test_setup_key_positions_and_legacy_saves(self):
        buttons = [{'name': 'RED', 'color': '#ff0000'}]
        path = self.data / 'config.json'
        path.write_text('[{"name":"RED","color":"#ff0000"}]')
        self.assertEqual(self.server.load_config(path), (buttons, {}, {}, {}, 'EVS Cue', {}))
        setup_keys = {'6': 1, '15': 5, '32': 20}
        saved = self.client.post(
            '/api/config', json={'buttons': buttons, 'setup_keys': setup_keys},
            headers=self.admin,
        )
        self.assertEqual(saved.status_code, 200)
        for invalid in ({'15': 13}, {'6': -1}, {'32': True}, {'8': 2}):
            response = self.client.post(
                '/api/config', json={'buttons': buttons, 'setup_keys': invalid}, headers=self.admin
            )
            self.assertEqual(response.status_code, 400)
        legacy = self.client.post('/api/config', json=buttons, headers=self.admin)
        self.assertEqual(legacy.status_code, 200)
        self.assertEqual(self.state()['setup_keys'], setup_keys)
        self.assertEqual(self.server.load_config(path), (buttons, setup_keys, {}, {}, 'EVS Cue', {}))

    def test_next_and_clear_are_independent_and_legacy_pairs_keep_their_positions(self):
        buttons = [{'name': 'RED', 'color': '#ff0000'}]
        path = self.data / 'config.json'
        legacy = {'buttons': buttons, 'setup_keys': {'15': 13}, 'next_keys': {'15': 0}}
        saved = self.client.post('/api/config', json=legacy, headers=self.admin)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(self.state()['clear_keys'], {'15': 1})
        valid = {**legacy, 'next_keys': {'15': 4}, 'clear_keys': {'15': 11}}
        response = self.client.post('/api/config', json=valid, headers=self.admin)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.state()['next_keys'], {'15': 4})
        self.assertEqual(self.state()['clear_keys'], {'15': 11})
        for invalid in (4, 13, 15, -1, True):
            response = self.client.post(
                '/api/config', json={**valid, 'clear_keys': {'15': invalid}}, headers=self.admin
            )
            self.assertEqual(response.status_code, 400)
        legacy_save = self.client.post('/api/config', json=buttons, headers=self.admin)
        self.assertEqual(legacy_save.status_code, 200)
        self.assertEqual(self.server.load_config(path),
                         (buttons, {'15': 13}, {'15': 4}, {'15': 11}, 'EVS Cue', {}))

    def test_update_upload_is_authenticated_and_rejects_unsafe_paths(self):
        from update_package import REQUIRED

        path = '/api/update'
        self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.client.post(path).status_code, 401)
        self.assertIsNone(self.client.get(path, headers=self.admin).get_json()['update'])

        def archive(extra=None):
            data = io.BytesIO()
            with zipfile.ZipFile(data, 'w') as package:
                for name in REQUIRED:
                    content = '{"version":"v0.1-rc.99"}' if name == 'version.json' else ''
                    package.writestr('evs-cue/' + name, content)
                if extra:
                    package.writestr(extra, 'unsafe')
            data.seek(0)
            return data

        staged = self.client.post(path, data={'package': (archive(), 'update.zip')},
                                  headers=self.admin)
        self.assertEqual(staged.status_code, 200)
        status = staged.get_json()['update']
        self.assertEqual(status['version'], 'v0.1-rc.99')
        self.assertEqual(len(status['sha256']), 64)
        invalid = self.client.post(
            path, data={'package': (archive('evs-cue/../outside'), 'update.zip')},
            headers=self.admin,
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(self.client.get(path, headers=self.admin).get_json()['update'], status)

    def test_sparse_colour_layouts_persist_and_reject_invalid_positions(self):
        buttons = [{'name': 'BLUE', 'color': '#1565c0'}, {'name': 'GOLD', 'color': '#ffd700'}]
        slots = [None] * 15
        slots[10], slots[3] = 0, 1
        target = {'buttons': buttons, 'setup_keys': {}, 'next_keys': {}, 'clear_keys': {},
                  'colour_layouts': {'15': slots}}
        saved = self.client.post('/api/config', json=target, headers=self.admin)
        self.assertEqual(saved.status_code, 200)
        for key, index in ((12, 0), (2, 1), (5, 9), (5, True)):
            invalid = slots.copy()
            invalid[key] = index
            response = self.client.post('/api/config', json={**target, 'colour_layouts': {'15': invalid}},
                                        headers=self.admin)
            self.assertEqual(response.status_code, 400)
        self.assertEqual(self.state()['colour_layouts'], {'15': slots})
        self.assertEqual(self.server.load_config(self.data / 'config.json')[-1], {'15': slots})
        self.assertEqual(self.client.post('/api/config', json=buttons[:1],
                                          headers=self.admin).status_code, 200)
        self.assertIsNone(self.state()['colour_layouts']['15'][3])
        self.assertEqual(self.state()['colour_layouts']['15'][10], 0)

    def test_monitor_title_requires_admin_and_persists_with_key_configuration(self):
        endpoint = '/api/monitor-title'
        title = {'title': '  STUDIO 2  '}
        self.assertEqual(self.state()['monitor_title'], 'EVS Cue')
        self.assertEqual(self.client.post(endpoint, json=title).status_code, 401)
        changed = self.client.post(endpoint, json=title, headers=self.admin)
        self.assertEqual(changed.get_json()['monitor_title'], 'STUDIO 2')
        self.assertEqual(self.client.post(endpoint, json={'title': 'X' * 51},
                                          headers=self.admin).status_code, 400)
        buttons = [{'name': 'RED', 'color': '#ff0000'}]
        self.assertEqual(self.client.post('/api/config', json=buttons,
                                          headers=self.admin).status_code, 200)
        self.assertEqual(self.server.load_config(self.data / 'config.json'),
                         (buttons, {}, {}, {}, 'STUDIO 2', {}))
        for path in ('/', '/monitor'):
            self.assertIn('STUDIO 2', self.client.get(path).get_data(as_text=True))
        reset = self.client.post(endpoint, json={'title': ''}, headers=self.admin)
        self.assertEqual(reset.get_json()['monitor_title'], 'EVS Cue')

    def upload(self, color):
        image = io.BytesIO()
        Image.new('RGBA', (2, 2), color).save(image, 'PNG')
        image.seek(0)
        response = self.client.post('/api/logo', data={'logo': (image, 'logo.png')}, headers=self.admin)
        self.assertEqual(response.status_code, 200)
        state = self.state()
        self.assertTrue(state['logo'])
        self.assertIsNotNone(state['logo_version'])
        with self.client.get(f"/logo.png?v={state['logo_version']}") as response:
            self.assertEqual(response.status_code, 200)
            with Image.open(io.BytesIO(response.data)) as uploaded:
                self.assertEqual(uploaded.getpixel((0, 0)), color)
        return state['logo_version']

    def test_jpg_upload_is_rotated_and_served_as_png(self):
        image = io.BytesIO()
        orientation = Image.Exif()
        orientation[274] = 6
        Image.new('RGB', (3, 2), '#ff0000').save(image, 'JPEG', exif=orientation)
        image.seek(0)
        response = self.client.post('/api/logo', data={'logo': (image, 'logo.jpg')},
                                    headers=self.admin)
        self.assertEqual(response.status_code, 200)
        version = self.state()['logo_version']
        with self.client.get('/logo.png') as response:
            self.assertEqual(response.mimetype, 'image/png')
            with Image.open(io.BytesIO(response.data)) as stored:
                self.assertEqual(stored.size, (2, 3))
                self.assertEqual(stored.format, 'PNG')

        bmp = io.BytesIO()
        Image.new('RGB', (2, 2)).save(bmp, 'BMP')
        bmp.seek(0)
        rejected = self.client.post('/api/logo', data={'logo': (bmp, 'fake.jpg')},
                                    headers=self.admin)
        self.assertEqual(rejected.status_code, 400)
        self.assertEqual(self.state()['logo_version'], version)

    def test_logo_replacement_and_removal(self):
        self.assertIsNone(self.state()['logo_version'])
        self.assertEqual(self.client.get('/logo.png').status_code, 404)
        first = self.upload((255, 0, 0, 255))
        self.assertEqual(self.state()['logo_version'], first)
        second = self.upload((0, 0, 255, 255))
        self.assertNotEqual(second, first)
        invalid = self.client.post(
            '/api/logo', data={'logo': (io.BytesIO(b'invalid'), 'logo.png')}, headers=self.admin
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(self.state()['logo_version'], second)
        self.assertEqual(self.client.delete('/api/logo', headers=self.admin).status_code, 200)
        self.assertFalse(self.state()['logo'])
        self.assertIsNone(self.state()['logo_version'])
        self.assertEqual(self.client.get('/logo.png').status_code, 404)
