"""Keeps yt-dlp current without a new release of the app.

YouTube changes often and an old yt-dlp stops working. The app ships with one
copy, and newer ones are downloaded from PyPI into the user's data folder. A
new copy is only used after it loads in a separate process, so a bad update
leaves the working one in place.
"""
import hashlib
import importlib
import importlib.metadata
import io
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile

PYPI = 'https://pypi.org/pypi'
CHECK_EVERY = 12 * 3600
RETRY_EVERY = 10 * 60
MAX_WHEEL = 50 * 1024 * 1024
PACKAGES = ('yt_dlp', 'yt_dlp_ejs', 'yt_dlp_plugins')


def data_dir():
    if sys.platform == 'win32':
        base = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~')
    elif sys.platform == 'darwin':
        base = os.path.expanduser('~/Library/Application Support')
    else:
        base = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
    return os.path.join(base, 'ytd', 'engine')


def version_key(version):
    return tuple(int(n) for n in re.findall(r'\d+', version or ''))


def python_ok(requires):
    # Only the lower bound matters here, e.g. ">=3.11".
    found = re.search(r'>=\s*(\d+)\.(\d+)', requires or '')
    return not found or sys.version_info[:2] >= (int(found[1]), int(found[2]))


def _purge_modules():
    for name in list(sys.modules):
        if name.split('.')[0] in PACKAGES:
            del sys.modules[name]
    importlib.invalidate_caches()


def verify(folder):
    """Runs in a separate process: raises if the copy in folder is unusable."""
    sys.path.insert(0, folder)
    _purge_modules()
    import yt_dlp
    from yt_dlp.networking.impersonate import ImpersonateTarget
    if not os.path.realpath(yt_dlp.__file__).startswith(os.path.realpath(folder) + os.sep):
        raise RuntimeError(f'loaded {yt_dlp.__file__} instead of {folder}')
    with yt_dlp.YoutubeDL({'impersonate': ImpersonateTarget('chrome'), 'quiet': True}) as ydl:
        ydl.get_info_extractor('Youtube')
    importlib.import_module('yt_dlp.postprocessor.ffmpeg')
    importlib.import_module('yt_dlp.downloader.hls')


class Engine:
    def __init__(self, folder=None):
        self.folder = folder or data_dir()
        self.bundled = importlib.metadata.version('yt-dlp')
        self._load_lock = threading.Lock()
        self._update_lock = threading.Lock()
        self._path = None
        self._module = None
        self.loaded = None

    # State file: version in use, time of the last check, version that failed.

    def _state(self):
        try:
            with open(os.path.join(self.folder, 'state.json'), encoding='utf-8') as f:
                state = json.load(f)
            return state if isinstance(state, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save_state(self, **changes):
        state = {**self._state(), **changes}
        os.makedirs(self.folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.folder, suffix='.tmp')
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(state, f)
        os.replace(tmp, os.path.join(self.folder, 'state.json'))

    def _copy(self, version):
        return os.path.join(self.folder, version)

    @property
    def version(self):
        """The version the next download will use."""
        version = self._state().get('version')
        if (isinstance(version, str) and re.fullmatch(r'[\w.]+', version)
                and version_key(version) > version_key(self.bundled)
                and os.path.isfile(os.path.join(self._copy(version), 'yt_dlp', '__init__.py'))):
            return version
        return self.bundled

    def load(self):
        """Returns the yt_dlp module, switching to a newer copy if there is one."""
        with self._load_lock:
            version = self.version
            if self._module is None or version != self.loaded:
                try:
                    self._module = self._import(version)
                except Exception:
                    if version == self.bundled:
                        raise
                    self._save_state(version=None, rejected=version)
                    version = self.bundled
                    self._module = self._import(version)
                self.loaded = version
            return self._module

    def _import(self, version):
        if self._path in sys.path:
            sys.path.remove(self._path)
        self._path = None if version == self.bundled else self._copy(version)
        if self._path:
            sys.path.insert(0, self._path)
        _purge_modules()
        return importlib.import_module('yt_dlp')

    def update(self, force=False):
        """Installs a newer yt-dlp if PyPI has one. Returns True if it did."""
        with self._update_lock:
            state = self._state()
            checked = state.get('checked')
            age = time.time() - checked if isinstance(checked, (int, float)) else None
            if age is not None and 0 <= age < (RETRY_EVERY if force else CHECK_EVERY):
                return False
            release = self._fetch_json(f'{PYPI}/yt-dlp/json')
            latest = release['info']['version']
            if (version_key(latest) <= version_key(self.version) or latest == state.get('rejected')
                    or not python_ok(release['info'].get('requires_python'))):
                self._save_state(checked=time.time())
                return False
            self.install(release)
            self._save_state(checked=time.time())
            return True

    def install(self, release):
        version = release['info']['version']
        if not re.fullmatch(r'[\w.]+', version):
            raise ValueError(f'unexpected version {version!r}')
        os.makedirs(self.folder, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.new-', dir=self.folder, ignore_cleanup_errors=True) as tmp:
            new = os.path.join(tmp, 'copy')
            self._fetch_wheel(release, new)
            # yt-dlp only accepts the exact version of its companion package.
            for requirement in release['info'].get('requires_dist') or []:
                found = re.match(r'yt-dlp-ejs==([\w.]+)', requirement)
                if found:
                    self._fetch_wheel(self._fetch_json(f'{PYPI}/yt-dlp-ejs/{found[1]}/json'), new)
                    break
            try:
                self._verify_apart(new)
            except (subprocess.SubprocessError, OSError):
                self._save_state(checked=time.time(), rejected=version)
                raise
            shutil.rmtree(self._copy(version), ignore_errors=True)
            os.replace(new, self._copy(version))
        self._save_state(version=version, rejected=None)
        for name in os.listdir(self.folder):
            if name not in ('state.json', version, self.loaded) and os.path.isdir(self._copy(name)):
                shutil.rmtree(self._copy(name), ignore_errors=True)

    @staticmethod
    def _verify_apart(folder):
        command = [sys.executable]
        if not getattr(sys, 'frozen', False):
            command.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'main.py'))
        subprocess.run(
            [*command, '--verify-engine', folder], check=True, timeout=180, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )

    @staticmethod
    def _fetch(url):
        if not url.startswith('https://'):
            raise ValueError(f'refusing {url}')
        context = ssl.create_default_context()
        try:
            # The bundled OpenSSL does not find the system certificates everywhere.
            import certifi
            context.load_verify_locations(certifi.where())
        except (ImportError, OSError):
            pass
        request = urllib.request.Request(url, headers={'User-Agent': 'ytd'})
        with urllib.request.urlopen(request, timeout=15, context=context) as response:
            data = response.read(MAX_WHEEL + 1)
        if len(data) > MAX_WHEEL:
            raise ValueError(f'{url} is too large')
        return data

    def _fetch_json(self, url):
        return json.loads(self._fetch(url))

    def _fetch_wheel(self, release, folder):
        wheel = next(f for f in release['urls'] if f['filename'].endswith('-py3-none-any.whl'))
        data = self._fetch(wheel['url'])
        if hashlib.sha256(data).hexdigest() != wheel['digests']['sha256']:
            raise ValueError(f'{wheel["filename"]} does not match its SHA-256')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            archive.extractall(folder)


def update_test():
    """Used by the release build: a full update in the packaged app."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        engine = Engine(folder)
        before = engine.load()
        engine.bundled = '0'  # makes the published version count as newer
        engine.loaded = None  # and as different, even if it is the bundled one
        if not engine.update():
            raise RuntimeError('no update installed')
        after = engine.load()
        if after is before or not os.path.realpath(after.__file__).startswith(os.path.realpath(folder)):
            raise RuntimeError(f'still using {after.__file__}')
