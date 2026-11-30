"""Download published EVS Cue release assets from the project’s fixed GitHub repo."""

import hashlib
import hmac
import json
import os
import re
import stat
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from update_package import MAX_ARCHIVE, VERSION_PATTERN

RELEASES_API = 'https://api.github.com/repos/Sajlor/evs-cue/releases'
RELEASE_DOWNLOAD = 'https://github.com/Sajlor/evs-cue/releases/download'
TOKEN_NAME = 'github-release-token'
ASSET_HOSTS = {'release-assets.githubusercontent.com', 'objects.githubusercontent.com',
               'github-releases.githubusercontent.com'}


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_token(data):
    try:
        with (data / TOKEN_NAME).open('r') as secret:
            info = os.fstat(secret.fileno())
            if info.st_uid != os.geteuid() or info.st_mode & 0o077 or not stat.S_ISREG(info.st_mode):
                raise ValueError('The GitHub token file must belong to the EVS Cue user and be private (chmod 600).')
            token = secret.read(1024).strip()
    except FileNotFoundError:
        return None
    if not re.fullmatch(r'github_pat_[A-Za-z0-9_]+', token):
        raise ValueError('Use a fine-grained GitHub token with Contents: Read-only.')
    return token


def download_response(opener, url, headers, limit, follow_asset_redirect=False):
    try:
        response = opener.open(Request(url, headers=headers), timeout=10)
    except HTTPError as error:
        with error:
            if error.code in (301, 302, 303, 307, 308) and follow_asset_redirect:
                destination = error.headers.get('Location', '')
                parsed = urlsplit(destination)
                if parsed.scheme != 'https' or parsed.netloc not in ASSET_HOSTS:
                    raise ValueError('GitHub returned an unrecognized asset download host.') from None
                # Signed downloads do not need the GitHub token.
                return download_response(opener, destination, {'User-Agent': 'EVS-Cue'}, limit)
            if error.code in (401, 403):
                raise ValueError('GitHub denied access. Check the read-only token and its repository access.') from None
            if error.code == 404:
                raise ValueError('The release or ZIP was not found. Check the published tag and configure a token if the repository is private.') from None
            raise ValueError('GitHub could not serve the release.') from None
    except (OSError, URLError):
        raise ValueError('Could not connect to GitHub from the Raspberry Pi.') from None
    with response:
        try:
            content = response.read(limit + 1)
        except OSError:
            raise ValueError('The GitHub download was interrupted.') from None
    if len(content) > limit:
        raise ValueError('GitHub returned more data than expected.')
    return content


def download_release(data, tag=''):
    if not isinstance(tag, str) or (tag and not re.fullmatch(VERSION_PATTERN, tag)):
        raise ValueError('Enter a version tag such as v0.9 or v0.9-rc.5.')
    token = read_token(data)
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'EVS-Cue',
               'X-GitHub-Api-Version': '2026-03-10'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    opener = build_opener(NoRedirects())
    endpoint = 'tags/' + tag if tag else 'latest'
    try:
        release = json.loads(download_response(opener, f'{RELEASES_API}/{endpoint}', headers, 512 * 1024))
        version, assets = release['tag_name'], release['assets']
    except (KeyError, TypeError, json.JSONDecodeError):
        raise ValueError('GitHub returned invalid release metadata.') from None
    if (not isinstance(version, str) or not re.fullmatch(VERSION_PATTERN, version)
            or not isinstance(assets, list) or release.get('draft') or (tag and tag != version)):
        raise ValueError('GitHub did not return the requested published EVS Cue release.')
    asset = next((item for item in assets if isinstance(item, dict)
                  and item.get('name') == f'evs-cue-{version}.zip'), {})
    asset_id, digest = asset.get('id'), asset.get('digest')
    if type(asset_id) is not int or asset_id <= 0:
        raise ValueError(f'The GitHub release has no evs-cue-{version}.zip asset.')
    if not isinstance(digest, str) or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        raise ValueError('GitHub did not provide a SHA-256 digest for this asset.')
    size = asset.get('size')
    if type(size) is not int or not 0 < size <= MAX_ARCHIVE:
        raise ValueError('The GitHub ZIP exceeds the update size limit.')
    if token:
        headers['Accept'] = 'application/octet-stream'
        url = f'{RELEASES_API}/assets/{asset_id}'
    else:
        headers = {'User-Agent': 'EVS-Cue'}
        url = f'{RELEASE_DOWNLOAD}/{version}/evs-cue-{version}.zip'
    blob = download_response(opener, url, headers, MAX_ARCHIVE, follow_asset_redirect=True)
    if len(blob) != size or not hmac.compare_digest(hashlib.sha256(blob).hexdigest(), digest[7:]):
        raise ValueError('The GitHub ZIP failed its size or checksum check.')
    return version, blob
