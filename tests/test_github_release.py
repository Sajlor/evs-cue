import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from github_release import RELEASES_API, RELEASE_DOWNLOAD, TOKEN_NAME, download_release


class GitHubReleaseTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name)
        self.blob = b'sample release asset'
        self.tag = 'v0.1-rc.9'
        self.metadata = {'tag_name': self.tag, 'draft': False, 'assets': [{
            'name': f'evs-cue-{self.tag}.zip', 'id': 123, 'size': len(self.blob),
            'digest': 'sha256:' + hashlib.sha256(self.blob).hexdigest(),
        }]}

    def write_token(self, mode):
        token = self.data / TOKEN_NAME
        token.touch(mode=0o600)
        token.write_text('github_pat_test_fixture')
        token.chmod(mode)

    def test_public_release_download_does_not_need_a_token(self):
        opener = Mock()
        opener.open.side_effect = [io.BytesIO(json.dumps(self.metadata).encode()), io.BytesIO(self.blob)]
        with patch('github_release.build_opener', return_value=opener):
            self.assertEqual(download_release(self.data), (self.tag, self.blob))
        meta, asset = [call.args[0] for call in opener.open.call_args_list]
        self.assertEqual(meta.full_url, f'{RELEASES_API}/latest')
        self.assertEqual(asset.full_url, f'{RELEASE_DOWNLOAD}/{self.tag}/evs-cue-{self.tag}.zip')
        self.assertIsNone(meta.get_header('Authorization'))
        self.assertIsNone(asset.get_header('Authorization'))

    def test_publicly_readable_token_is_rejected(self):
        self.write_token(0o644)
        with self.assertRaisesRegex(ValueError, 'chmod 600'):
            download_release(self.data)

    def test_download_verifies_bytes_and_drops_token_on_cdn_redirect(self):
        self.write_token(0o600)
        cdn = 'https://release-assets.githubusercontent.com/example'
        redirect = HTTPError(f'{RELEASES_API}/assets/123', 302, 'Found',
                             {'Location': cdn}, io.BytesIO())
        opener = Mock()
        opener.open.side_effect = [io.BytesIO(json.dumps(self.metadata).encode()),
                                   redirect, io.BytesIO(self.blob)]
        with patch('github_release.build_opener', return_value=opener):
            self.assertEqual(download_release(self.data, self.tag), (self.tag, self.blob))
        metadata_request, asset_request, cdn_request = [
            call.args[0] for call in opener.open.call_args_list
        ]
        self.assertEqual(metadata_request.full_url, f'{RELEASES_API}/tags/{self.tag}')
        self.assertEqual(asset_request.get_header('Accept'), 'application/octet-stream')
        self.assertTrue(asset_request.get_header('Authorization').startswith('Bearer '))
        self.assertEqual(cdn_request.full_url, cdn)
        self.assertIsNone(cdn_request.get_header('Authorization'))

    def test_wrong_digest_and_other_hosts_are_rejected(self):
        self.write_token(0o600)
        opener = Mock()
        metadata = json.dumps(self.metadata).encode()
        opener.open.side_effect = [io.BytesIO(metadata), io.BytesIO(b'x' * len(self.blob))]
        with patch('github_release.build_opener', return_value=opener):
            with self.assertRaisesRegex(ValueError, 'checksum'):
                download_release(self.data)
        self.assertEqual(opener.open.call_args_list[0].args[0].full_url, f'{RELEASES_API}/latest')
        redirect = HTTPError(f'{RELEASES_API}/assets/123', 302, 'Found',
                             {'Location': 'https://example.invalid/asset'}, io.BytesIO())
        opener.open.reset_mock()
        opener.open.side_effect = [io.BytesIO(metadata), redirect]
        with patch('github_release.build_opener', return_value=opener):
            with self.assertRaisesRegex(ValueError, 'unrecognized'):
                download_release(self.data)
        self.assertEqual(opener.open.call_count, 2)
