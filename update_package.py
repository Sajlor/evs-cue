"""Validate EVS Cue ZIPs and apply a reviewed package from the Pi terminal."""

import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

STAGED_NAME = 'evs-cue-update.zip'
VERSION_PATTERN = r'v\d+\.\d+(?:\.\d+)?(?:-rc\.\d+)?'
MAX_ARCHIVE = 4 * 1024 * 1024
MAX_UNPACKED = 16 * 1024 * 1024
REQUIRED = {'app.py', 'install.sh', 'requirements.txt', 'streamdeck_worker.py',
            'templates/index.html', 'version.json'}
SOURCE_DIRS = {'docs', 'static', 'templates', 'tests'}


def inspect_package(blob):
    if not blob or len(blob) > MAX_ARCHIVE:
        raise ValueError('Expected an EVS Cue ZIP smaller than 4 MB.')
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        members = archive.infolist()
        if len(members) > 150 or sum(item.file_size for item in members) > MAX_UNPACKED:
            raise ValueError('EVS Cue ZIP contains too many files or exceeds the unpacked size limit.')
        files = {}
        for member in members:
            parts = member.filename.rstrip('/').split('/')
            mode = stat.S_IFMT(member.external_attr >> 16)
            if (parts[0] != 'evs-cue' or any(
                    not re.fullmatch(r'[A-Za-z0-9_.-]+', part) or part in ('.', '..')
                    for part in parts
            ) or mode not in (0, stat.S_IFREG, stat.S_IFDIR) or member.flag_bits & 1):
                raise ValueError('EVS Cue ZIP contains an unsafe entry.')
            if member.is_dir():
                continue
            path = PurePosixPath(*parts[1:])
            if (not path.parts or path in files or
                    (len(path.parts) > 1 and path.parts[0] not in SOURCE_DIRS) or
                    (len(path.parts) == 1 and path.suffix not in {'.py', '.sh', '.json', '.md', '.txt'}
                     and path.name != '.gitignore')):
                raise ValueError('EVS Cue ZIP contains an unexpected file.')
            files[path] = member
        if not REQUIRED.issubset(str(path) for path in files):
            raise ValueError('The ZIP does not contain the complete EVS Cue package.')
        if archive.testzip() is not None:
            raise ValueError('The ZIP failed its integrity check.')
        metadata = json.loads(archive.read(files[PurePosixPath('version.json')]))
        version = metadata.get('version') if isinstance(metadata, dict) else None
        if not isinstance(version, str) or not re.fullmatch(VERSION_PATTERN, version):
            raise ValueError('The ZIP has invalid version metadata.')
        return {'version': version, 'sha256': hashlib.sha256(blob).hexdigest()}, files


def stage_package(blob, path, expected_version=None):
    metadata, _ = inspect_package(blob)
    if expected_version is not None and metadata['version'] != expected_version:
        raise ValueError('The ZIP version does not match its GitHub release tag.')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as target:
        pending = Path(target.name)
        try:
            target.write(blob)
            target.close()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)
    return metadata


def apply_package(root, expected_sha):
    if not re.fullmatch(r'[a-fA-F0-9]{64}', expected_sha):
        raise ValueError('Provide the trusted SHA-256 checksum for the release ZIP.')
    if os.geteuid() == 0:
        raise ValueError('Run this as the normal desktop user.')
    data = Path(os.getenv('EVS_DATA') or root / 'data')
    with (data / '.apply-update.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('Another update is already running.') from error
        install_staged(root, data / STAGED_NAME, expected_sha)


def install_staged(root, staged_path, expected_sha):
    with staged_path.open('rb') as staged:
        blob = staged.read(MAX_ARCHIVE + 1)
    metadata, files = inspect_package(blob)
    if metadata['sha256'] != expected_sha.lower():
        raise ValueError('Checksum mismatch. The staged update was left in place.')

    # Prepare the entire change and back up replaced files before changing the live tree.
    with tempfile.TemporaryDirectory(dir=root) as scratch, zipfile.ZipFile(io.BytesIO(blob)) as archive:
        scratch = Path(scratch)
        prepared = scratch / 'new'
        backups = scratch / 'previous'
        changed = []
        for relative, member in files.items():
            target = root / relative
            if any(root.joinpath(*relative.parts[:length]).is_symlink()
                   for length in range(1, len(relative.parts) + 1)):
                raise ValueError(f'Unexpected symlink in installation path: {relative}')
            new = prepared / relative
            new.parent.mkdir(parents=True, exist_ok=True)
            new.write_bytes(archive.read(member))
            new.chmod(0o755 if relative.suffix == '.sh' else 0o644)
            if target.exists():
                backup = backups / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
        try:
            for relative in files:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                (prepared / relative).replace(target)
                changed.append(relative)
            subprocess.run(['bash', 'install.sh', '--upgrade'], cwd=root, check=True)
        except (OSError, subprocess.CalledProcessError) as error:
            for relative in reversed(changed):
                backup = backups / relative
                target = root / relative
                if backup.exists():
                    backup.replace(target)
                else:
                    target.unlink(missing_ok=True)
            if isinstance(error, subprocess.CalledProcessError):
                try:
                    subprocess.run(['sudo', 'systemctl', 'restart', 'evs-cue', 'evs-streamdeck'],
                                   check=True)
                except (OSError, subprocess.CalledProcessError):
                    print('Previous source files restored. Check both EVS Cue services.', file=sys.stderr)
            raise
    print(f"Installed {metadata['version']}.")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 update_package.py TRUSTED_SHA256')
    try:
        apply_package(Path(__file__).resolve().parent, sys.argv[1])
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        sys.exit(f'Update failed: {error}')
