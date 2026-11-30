import io
import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from update_package import REQUIRED, STAGED_NAME, apply_package, stage_package


class UpdatePackageTest(unittest.TestCase):
    def test_enforces_checksum_and_preserves_data_and_sources_on_failure(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, EVS_DATA=''):
            root = Path(directory)
            data = root / 'data'
            data.mkdir()
            os.environ['EVS_DATA'] = str(data)
            config = data / 'config.json'
            config.write_text('saved values')
            source = root / 'app.py'
            source.write_text('original')

            output = io.BytesIO()
            with zipfile.ZipFile(output, 'w') as archive:
                for name in REQUIRED:
                    content = '{"version":"v0.1-rc.99"}' if name == 'version.json' else 'new source'
                    archive.writestr('evs-cue/' + name, content)
            metadata = stage_package(output.getvalue(), data / STAGED_NAME)
            failure = subprocess.CalledProcessError(1, ['bash', 'install.sh'])
            with patch('update_package.os.geteuid', return_value=1000), patch(
                'update_package.subprocess.run', side_effect=failure
            ) as installer:
                with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
                    apply_package(root, '0' * 64)
                installer.assert_not_called()
                with self.assertRaises(subprocess.CalledProcessError):
                    apply_package(root, metadata['sha256'])
                self.assertEqual(source.read_text(), 'original')
                self.assertEqual(config.read_text(), 'saved values')
                installer.side_effect = None
                apply_package(root, metadata['sha256'])
                self.assertEqual(source.read_text(), 'new source')
                self.assertEqual(config.read_text(), 'saved values')
