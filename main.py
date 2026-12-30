import json
import locale
import os
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

import engine

try:
    import imageio_ffmpeg
    FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_PATH = None


__version__ = '2.1.0'

ENGINE = engine.Engine()


def resource_path(name):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, 'packaging', name)


def config_dir():
    if sys.platform == 'win32':
        base = os.environ.get('APPDATA') or os.path.expanduser('~')
    elif sys.platform == 'darwin':
        base = os.path.expanduser('~/Library/Application Support')
    else:
        base = os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config')
    return os.path.join(base, 'ytd')


CONFIG_FILE = os.path.join(config_dir(), 'config.json')


def load_config():
    try:
        with open(CONFIG_FILE, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(data):
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


TRANSLATIONS = {
    'en': {
        'app_title': 'YouTube Downloader',
        'subtitle': 'Paste a link and save it as video or audio.',
        'tab_single': 'Single',
        'tab_batch': 'Batch',
        'btn_download': 'Download',
        'btn_download_all': 'Download all',
        'init_title': 'First-time setup',
        'init_body': 'Before downloading the first video, choose the folder where files will be saved.\n\nYou can change this later with the "Change..." button.',
        'dialog_folder': 'Choose download folder',
        'err_create_folder': 'Could not create folder:\n{e}',
        'err_dialog_title': 'Error',
        'err_no_url': 'Enter a URL.',
        'err_no_urls_batch': 'Paste at least one URL.',
        'err_no_folder': 'Configure the download folder first.',
        'folder_saving_to': 'Saving to: {path}',
        'folder_unconfigured': 'Download folder not configured.',
        'status_starting': 'Starting...',
        'status_fetching': 'Fetching video...',
        'status_downloading_n': 'Downloading {i}/{total}: {url}',
        'status_downloading_pct': 'Downloading... {pct}%  {speed}',
        'status_processing': 'Processing...',
        'status_updating': 'Updating the downloader...',
        'status_saved': 'Saved: {name}',
        'status_failed': 'Failed: {err}',
        'status_no_file': 'Download finished but the file was not found.',
        'status_batch_done': '{ok} of {total} videos downloaded.',
        'failed_header': 'Failed:',
        'reason_no_file': 'file not found after download',
        'format_mp4': 'MP4 · Video',
        'format_mp3': 'MP3 · Audio',
        'url_hint': 'Paste a YouTube link',
        'btn_open': 'Open',
        'btn_change': 'Change...',
        'theme_system': 'System theme',
        'theme_light': 'Light',
        'theme_dark': 'Dark',
    },
    'pt-BR': {
        'app_title': 'YouTube Downloader',
        'subtitle': 'Cole um link e salve como vídeo ou áudio.',
        'tab_single': 'Único',
        'tab_batch': 'Lote',
        'btn_download': 'Baixar',
        'btn_download_all': 'Baixar todos',
        'init_title': 'Configuração inicial',
        'init_body': 'Antes de baixar o primeiro vídeo, escolha a pasta onde os arquivos serão salvos.\n\nVocê pode mudar isso depois no botão "Alterar...".',
        'dialog_folder': 'Escolha a pasta de download',
        'err_create_folder': 'Não foi possível criar a pasta:\n{e}',
        'err_dialog_title': 'Erro',
        'err_no_url': 'Informe uma URL.',
        'err_no_urls_batch': 'Cole pelo menos uma URL.',
        'err_no_folder': 'Configure a pasta de download primeiro.',
        'folder_saving_to': 'Salvando em: {path}',
        'folder_unconfigured': 'Pasta de download não configurada.',
        'status_starting': 'Iniciando...',
        'status_fetching': 'Buscando vídeo...',
        'status_downloading_n': 'Baixando {i}/{total}: {url}',
        'status_downloading_pct': 'Baixando... {pct}%  {speed}',
        'status_processing': 'Processando...',
        'status_updating': 'Atualizando o baixador...',
        'status_saved': 'Salvo: {name}',
        'status_failed': 'Falha: {err}',
        'status_no_file': 'O download terminou mas o arquivo não foi encontrado.',
        'status_batch_done': '{ok} de {total} vídeos baixados.',
        'failed_header': 'Falharam:',
        'reason_no_file': 'arquivo não encontrado após download',
        'format_mp4': 'MP4 · Vídeo',
        'format_mp3': 'MP3 · Áudio',
        'url_hint': 'Cole um link do YouTube',
        'btn_open': 'Abrir',
        'btn_change': 'Alterar...',
        'theme_system': 'Tema do sistema',
        'theme_light': 'Claro',
        'theme_dark': 'Escuro',
    },
    'pt-PT': {
        'app_title': 'YouTube Downloader',
        'subtitle': 'Cole um link e guarde como vídeo ou áudio.',
        'tab_single': 'Único',
        'tab_batch': 'Lote',
        'btn_download': 'Descarregar',
        'btn_download_all': 'Descarregar todos',
        'init_title': 'Configuração inicial',
        'init_body': 'Antes de descarregar o primeiro vídeo, escolha a pasta onde os ficheiros serão guardados.\n\nPode alterar isto mais tarde no botão "Alterar...".',
        'dialog_folder': 'Escolha a pasta de transferências',
        'err_create_folder': 'Não foi possível criar a pasta:\n{e}',
        'err_dialog_title': 'Erro',
        'err_no_url': 'Indique um URL.',
        'err_no_urls_batch': 'Cole pelo menos um URL.',
        'err_no_folder': 'Configure primeiro a pasta de transferências.',
        'folder_saving_to': 'A guardar em: {path}',
        'folder_unconfigured': 'Pasta de transferências não configurada.',
        'status_starting': 'A iniciar...',
        'status_fetching': 'A obter vídeo...',
        'status_downloading_n': 'A descarregar {i}/{total}: {url}',
        'status_downloading_pct': 'A descarregar... {pct}%  {speed}',
        'status_processing': 'A processar...',
        'status_updating': 'A atualizar o programa de transferência...',
        'status_saved': 'Guardado: {name}',
        'status_failed': 'Falhou: {err}',
        'status_no_file': 'A transferência terminou mas o ficheiro não foi encontrado.',
        'status_batch_done': '{ok} de {total} vídeos descarregados.',
        'failed_header': 'Falharam:',
        'reason_no_file': 'ficheiro não encontrado após transferência',
        'format_mp4': 'MP4 · Vídeo',
        'format_mp3': 'MP3 · Áudio',
        'url_hint': 'Cole um link do YouTube',
        'btn_open': 'Abrir',
        'btn_change': 'Alterar...',
        'theme_system': 'Tema do sistema',
        'theme_light': 'Claro',
        'theme_dark': 'Escuro',
    },
}


def detect_language():
    candidates = []
    try:
        candidates.append((locale.getlocale()[0] or '').replace('-', '_'))
    except Exception:
        pass
    candidates.append((os.environ.get('LANG', '') or '').split('.')[0].replace('-', '_'))
    candidates.append((os.environ.get('LC_ALL', '') or '').split('.')[0].replace('-', '_'))
    for c in candidates:
        cu = c.upper()
        if cu.startswith('PT_BR'):
            return 'pt-BR'
        if cu.startswith('PT_PT'):
            return 'pt-PT'
        if cu.startswith('PT'):
            return 'pt-BR'
    return 'en'


def format_duration(seconds):
    try:
        seconds = int(seconds)
    except (TypeError, ValueError):
        return None
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def truncate(text, n=60):
    return text if len(text) <= n else text[: n - 1] + '…'


FORMATS = {
    'mp4': 'bv*[vcodec^=avc1]+ba[acodec^=mp4a]/b[ext=mp4]/bv*+ba/b',
    'mp3': 'ba[acodec^=mp4a]/ba/b',
}
FORMATS_HLS = {
    'mp4': 'bv*[vcodec^=avc1][protocol^=m3u8]+ba[protocol^=m3u8]/' + FORMATS['mp4'],
    'mp3': 'ba[protocol^=m3u8]/' + FORMATS['mp3'],
}


def download_video(url, target_dir, progress_hook=None, media='mp4'):
    # YouTube sometimes answers a valid media URL with 403. A new attempt gets
    # fresh URLs; the last ones use HLS, which goes through another endpoint.
    yt_dlp = ENGINE.load()
    attempts = (FORMATS[media], FORMATS_HLS[media], FORMATS_HLS[media])
    for n, fmt in enumerate(attempts, 1):
        try:
            if media == 'mp3':
                return _download_audio(url, target_dir, fmt, progress_hook)
            return _download_once(url, target_dir, fmt, progress_hook, media)
        except yt_dlp.utils.DownloadError as e:
            if n == len(attempts) or 'HTTP Error 403' not in str(e):
                raise


def download_with_update(url, target_dir, progress_hook=None, media='mp4', on_update=None):
    # Most lasting failures come from a YouTube change that a newer yt-dlp
    # already handles, so look for one before giving up.
    try:
        return download_video(url, target_dir, progress_hook, media)
    except Exception:
        used = ENGINE.loaded
        if on_update:
            on_update()
        update_engine(force=True)
        if ENGINE.version == used:
            raise
    return download_video(url, target_dir, progress_hook, media)


def update_engine(force=False):
    # From source, pip manages yt-dlp.
    if not getattr(sys, 'frozen', False):
        return
    try:
        ENGINE.update(force)
    except Exception as e:
        # Offline or PyPI unavailable: keep the current copy and try again later.
        if sys.stderr:
            print(f'yt-dlp update failed: {e}', file=sys.stderr)


def _download_audio(url, target_dir, fmt, progress_hook=None):
    # The audio track may arrive as .mp4 and is deleted after the conversion.
    # Working in a private folder keeps it from replacing the user's own video.
    with tempfile.TemporaryDirectory(prefix='.ytd-', dir=target_dir) as work_dir:
        filepath, info = _download_once(url, work_dir, fmt, progress_hook, 'mp3')
        if not filepath or not os.path.exists(filepath):
            return None, info
        final = os.path.join(target_dir, os.path.basename(filepath))
        os.replace(filepath, final)
        return final, info


def _download_once(url, target_dir, fmt, progress_hook=None, media='mp4'):
    yt_dlp = ENGINE.load()
    ydl_opts = {
        'format': fmt,
        'outtmpl': os.path.join(target_dir, '%(title).120s [%(id)s].%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'noprogress': True,
        'impersonate': yt_dlp.networking.impersonate.ImpersonateTarget('chrome'),
        'restrictfilenames': True,
    }
    if media == 'mp3':
        ydl_opts['postprocessors'] = [
            {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'},
            {'key': 'FFmpegMetadata'},
        ]
    else:
        ydl_opts['merge_output_format'] = 'mp4'
    if FFMPEG_PATH:
        ydl_opts['ffmpeg_location'] = FFMPEG_PATH
    if progress_hook:
        ydl_opts['progress_hooks'] = [progress_hook]
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
    if not isinstance(info, dict):
        return None, {}
    done = info.get('requested_downloads') or [{}]
    return done[0].get('filepath'), info


def shorten_path(path, n=52):
    home = os.path.expanduser('~')
    if path == home or path.startswith(home + os.sep):
        path = '~' + path[len(home):]
    return path if len(path) <= n else '…' + path[-(n - 1):]


def system_env():
    # PyInstaller points LD_LIBRARY_PATH at the bundle; other programs need the original.
    env = dict(os.environ)
    original = env.pop('LD_LIBRARY_PATH_ORIG', None)
    if original is not None:
        env['LD_LIBRARY_PATH'] = original
    elif getattr(sys, 'frozen', False):
        env.pop('LD_LIBRARY_PATH', None)
    return env


ACCENT = ('#c4302b', '#d63c36')
ACCENT_HOVER = ('#a32622', '#b8302b')
BG = ('#f4f4f6', '#151518')
CARD = ('#ffffff', '#202024')
FIELD = ('#f4f4f6', '#2a2a30')
BORDER = ('#dedee3', '#34343b')
TRACK = ('#e6e6eb', '#2a2a30')
SELECTED = ('#ffffff', '#4a4a54')
TEXT = ('#1b1b1f', '#f2f2f5')
MUTED = ('#6b6b75', '#9d9da8')
OK = ('#1c7c3c', '#5fd08a')
WARN = ('#9a5b00', '#f0b45a')
ERR = ('#b3261e', '#ff8a80')
LANGUAGES = {'English': 'en', 'Português': 'pt-BR', 'Português (Portugal)': 'pt-PT'}
THEMES = ('system', 'light', 'dark')


class App(ctk.CTk):
    def __init__(self):
        self.config_data = load_config()
        self._theme = self.config_data.get('theme')
        if self._theme not in THEMES:
            self._theme = 'system'
        ctk.set_appearance_mode(self._theme)
        super().__init__(className='Ytd', fg_color=BG)
        self._set_icon()
        self.geometry('680x600')
        self.minsize(620, 560)

        self._language = self.config_data.get('language') or detect_language()
        if self._language not in TRANSLATIONS:
            self._language = 'en'
        self._media = 'mp3' if self.config_data.get('format') == 'mp3' else 'mp4'
        self._mode = 'single'
        self._busy = False

        self._build_widgets()
        self._apply_language()

        self.after(150, self._ensure_download_dir)
        self.after(500, self._refresh_engine)

    def t(self, key, **kwargs):
        translations = TRANSLATIONS.get(self._language, TRANSLATIONS['en'])
        text = translations.get(key) or TRANSLATIONS['en'].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def _set_icon(self):
        try:
            if sys.platform == 'win32':
                self.iconbitmap(resource_path('ytd.ico'))
            else:
                self._icon = tk.PhotoImage(file=resource_path('ytd-256.png'))
                self.iconphoto(True, self._icon)
        except tk.TclError:
            pass

    def _font(self, size, weight='normal'):
        return ctk.CTkFont(size=size, weight=weight)

    def _segmented(self, parent, command):
        return ctk.CTkSegmentedButton(
            parent, command=command, height=34, corner_radius=8, font=self._font(13, 'bold'),
            fg_color=TRACK, unselected_color=TRACK, unselected_hover_color=BORDER,
            selected_color=SELECTED, selected_hover_color=SELECTED, text_color=TEXT,
        )

    def _secondary_button(self, parent, command, width=90):
        return ctk.CTkButton(
            parent, command=command, width=width, height=30, corner_radius=8, font=self._font(12),
            fg_color=FIELD, hover_color=BORDER, text_color=TEXT,
        )

    def _option_menu(self, parent, command, width):
        return ctk.CTkOptionMenu(
            parent, command=command, width=width, height=30, corner_radius=8, font=self._font(12),
            dropdown_font=self._font(12), fg_color=CARD, button_color=CARD, button_hover_color=BORDER,
            text_color=TEXT, dropdown_fg_color=CARD, dropdown_text_color=TEXT, dropdown_hover_color=FIELD,
        )

    def _build_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color='transparent')
        header.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 16))
        header.grid_columnconfigure(1, weight=1)
        try:
            image = ctk.CTkImage(Image.open(resource_path('ytd-256.png')), size=(46, 46))
            ctk.CTkLabel(header, image=image, text='').grid(row=0, column=0, rowspan=2, padx=(0, 14))
        except OSError:
            pass
        self._title_label = ctk.CTkLabel(header, font=self._font(22, 'bold'), text_color=TEXT, anchor='w', height=26)
        self._title_label.grid(row=0, column=1, sticky='ew')
        self._sub_label = ctk.CTkLabel(header, font=self._font(13), text_color=MUTED, anchor='w', height=20)
        self._sub_label.grid(row=1, column=1, sticky='ew')

        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER)
        card.grid(row=1, column=0, sticky='nsew', padx=28)
        card.grid_columnconfigure(0, weight=1)
        self._card = card

        top = ctk.CTkFrame(card, fg_color='transparent')
        top.grid(row=0, column=0, sticky='ew', padx=20, pady=(18, 12))
        top.grid_columnconfigure(0, weight=1)
        self._mode_switch = self._segmented(top, self._on_mode)
        self._mode_switch.grid(row=0, column=0, sticky='w')
        self._format_switch = self._segmented(top, self._on_format)
        self._format_switch.grid(row=0, column=1, sticky='e')

        inputs = ctk.CTkFrame(card, fg_color='transparent')
        inputs.grid(row=1, column=0, sticky='nsew', padx=20)
        inputs.grid_columnconfigure(0, weight=1)
        inputs.grid_rowconfigure(0, weight=1)
        self._url_entry = ctk.CTkEntry(
            inputs, height=44, corner_radius=10, font=self._font(14), fg_color=FIELD, border_color=BORDER,
            border_width=1, text_color=TEXT, placeholder_text_color=MUTED,
        )
        self._url_entry.grid(row=0, column=0, sticky='new')
        self._url_entry.bind('<Return>', lambda _e: self._start())
        self._batch_text = ctk.CTkTextbox(
            inputs, height=130, corner_radius=10, font=self._font(13), fg_color=FIELD, border_color=BORDER,
            border_width=1, text_color=TEXT, wrap='none', undo=True,
        )

        self._btn = ctk.CTkButton(
            card, height=44, corner_radius=10, font=self._font(15, 'bold'), command=self._start,
            fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color='#ffffff', text_color_disabled='#f1d5d3',
        )
        self._btn.grid(row=2, column=0, sticky='ew', padx=20, pady=(14, 14))

        self._progress = ctk.CTkProgressBar(card, height=8, corner_radius=4, fg_color=TRACK, progress_color=TRACK)
        self._progress.grid(row=3, column=0, sticky='ew', padx=20)
        self._set_progress(0)

        self._status = ctk.CTkLabel(card, text='', font=self._font(13), text_color=MUTED, anchor='w', justify='left')
        self._status.grid(row=4, column=0, sticky='ew', padx=20, pady=(8, 0))
        self._info = ctk.CTkLabel(card, text='', font=self._font(13), text_color=TEXT, anchor='w', justify='left')
        self._info.grid(row=5, column=0, sticky='ew', padx=20, pady=(0, 14))
        card.bind('<Configure>', self._on_resize)

        folder = ctk.CTkFrame(self, fg_color='transparent')
        folder.grid(row=2, column=0, sticky='ew', padx=28, pady=(14, 0))
        folder.grid_columnconfigure(0, weight=1)
        self._folder_label = ctk.CTkLabel(folder, font=self._font(12), text_color=MUTED, anchor='w')
        self._folder_label.grid(row=0, column=0, sticky='ew', padx=(0, 10))
        self._btn_open = self._secondary_button(folder, self._open_folder)
        self._btn_open.configure(fg_color=CARD)
        self._btn_open.grid(row=0, column=1, padx=(0, 8))
        self._btn_change = self._secondary_button(folder, self._configure_download_dir)
        self._btn_change.configure(fg_color=CARD)
        self._btn_change.grid(row=0, column=2)

        footer = ctk.CTkFrame(self, fg_color='transparent')
        footer.grid(row=3, column=0, sticky='ew', padx=28, pady=(10, 18))
        footer.grid_columnconfigure(2, weight=1)
        self._language_menu = self._option_menu(footer, self._on_language, 170)
        self._language_menu.configure(values=list(LANGUAGES))
        self._language_menu.grid(row=0, column=0, padx=(0, 8))
        self._theme_menu = self._option_menu(footer, self._on_theme, 130)
        self._theme_menu.grid(row=0, column=1)
        self._version_label = ctk.CTkLabel(footer, font=self._font(12), text_color=MUTED)
        self._version_label.grid(row=0, column=3)
        self._show_versions()

    def _show_versions(self):
        self._version_label.configure(text=f'v{__version__}  ·  yt-dlp {ENGINE.version}')

    def _refresh_engine(self):
        def work():
            update_engine()
            self.after(0, self._show_versions)

        threading.Thread(target=work, daemon=True).start()
        self.after(engine.CHECK_EVERY * 1000, self._refresh_engine)

    def _on_resize(self, _event):
        width = int(self._status.master.winfo_width() / self._get_window_scaling()) - 44
        if width > 100 and width != getattr(self, '_wrap', None):
            self._wrap = width
            self._status.configure(wraplength=width)
            self._info.configure(wraplength=width)

    def _apply_language(self):
        self.title(self.t('app_title'))
        self._title_label.configure(text=self.t('app_title'))
        self._sub_label.configure(text=self.t('subtitle'))
        self._modes = {self.t('tab_single'): 'single', self.t('tab_batch'): 'batch'}
        self._mode_switch.configure(values=list(self._modes))
        self._formats = {self.t('format_mp4'): 'mp4', self.t('format_mp3'): 'mp3'}
        self._format_switch.configure(values=list(self._formats))
        self._format_switch.set(self.t('format_' + self._media))
        self._url_entry.configure(placeholder_text=self.t('url_hint'))
        self._btn_open.configure(text=self.t('btn_open'))
        self._btn_change.configure(text=self.t('btn_change'))
        self._language_menu.set(next(k for k, v in LANGUAGES.items() if v == self._language))
        self._themes = {self.t('theme_' + name): name for name in THEMES}
        self._theme_menu.configure(values=list(self._themes))
        self._theme_menu.set(self.t('theme_' + self._theme))
        self._show_mode()
        self._update_folder_label()

    def _save(self, key, value):
        self.config_data[key] = value
        save_config(self.config_data)

    def _on_language(self, name):
        self._language = LANGUAGES[name]
        self._save('language', self._language)
        self._apply_language()

    def _on_theme(self, label):
        self._theme = self._themes[label]
        ctk.set_appearance_mode(self._theme)
        self._save('theme', self._theme)

    def _on_format(self, label):
        self._media = self._formats[label]
        self._save('format', self._media)
        self._update_button()

    def _on_mode(self, label):
        self._mode = self._modes[label]
        self._show_mode()

    def _show_mode(self):
        self._mode_switch.set(self.t('tab_' + self._mode))
        # The text box grows with the window; the single field leaves the space at the bottom.
        self._card.grid_rowconfigure(1, weight=int(self._mode == 'batch'))
        self._card.grid_rowconfigure(6, weight=int(self._mode == 'single'))
        if self._mode == 'single':
            self._batch_text.grid_forget()
            self._url_entry.grid(row=0, column=0, sticky='new')
        else:
            self._url_entry.grid_forget()
            self._batch_text.grid(row=0, column=0, sticky='nsew')
        self._update_button()

    def _update_button(self):
        key = 'btn_download' if self._mode == 'single' else 'btn_download_all'
        self._btn.configure(text=f'{self.t(key)}  ·  {self._media.upper()}')

    def _set_progress(self, fraction):
        self._progress.configure(progress_color=ACCENT if fraction > 0 else TRACK)
        self._progress.set(fraction)

    def _set_status(self, text, color=MUTED):
        self._status.configure(text=text, text_color=color)

    def _update_folder_label(self):
        path = self.config_data.get('download_dir')
        self._folder_label.configure(text=self.t('folder_saving_to', path=shorten_path(path)) if path else self.t('folder_unconfigured'))

    def _current_dir_valid(self):
        path = self.config_data.get('download_dir')
        return bool(path) and os.path.isdir(path)

    def _ensure_download_dir(self):
        if self._current_dir_valid():
            return
        messagebox.showinfo(self.t('init_title'), self.t('init_body'), parent=self)
        self._configure_download_dir()

    def _configure_download_dir(self):
        current = self.config_data.get('download_dir') or os.path.expanduser('~')
        chosen = filedialog.askdirectory(
            parent=self,
            initialdir=current,
            title=self.t('dialog_folder'),
            mustexist=False,
        )
        if not chosen:
            return
        try:
            os.makedirs(chosen, exist_ok=True)
        except OSError as e:
            messagebox.showerror(self.t('err_dialog_title'), self.t('err_create_folder', e=e), parent=self)
            return
        self._save('download_dir', chosen)
        self._update_folder_label()

    def _open_folder(self):
        if not self._current_dir_valid():
            self._set_status(self.t('err_no_folder'), ERR)
            return
        path = self.config_data['download_dir']
        try:
            if sys.platform == 'win32':
                os.startfile(path)
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', path])
            else:
                subprocess.Popen(['xdg-open', path], env=system_env())
        except OSError as e:
            self._set_status(str(e), ERR)

    def _start(self):
        if self._busy:
            return
        if self._mode == 'single':
            urls = [self._url_entry.get().strip()]
            missing = 'err_no_url'
        else:
            urls = [line.strip() for line in self._batch_text.get('1.0', 'end').split('\n')]
            missing = 'err_no_urls_batch'
        urls = [u for u in urls if u]
        if not urls:
            self._set_status(self.t(missing), ERR)
            return
        if not self._current_dir_valid():
            self._set_status(self.t('err_no_folder'), ERR)
            self._ensure_download_dir()
            if not self._current_dir_valid():
                return
        self._busy = True
        self._info.configure(text='')
        for w in (self._btn, self._mode_switch, self._format_switch):
            w.configure(state='disabled')
        self._set_progress(0)
        self._set_status(self.t('status_starting'))
        args = (urls, self.config_data['download_dir'], self._media)
        threading.Thread(target=self._worker, args=args, daemon=True).start()

    def _worker(self, urls, target_dir, media):
        succeeded = []
        failed = []
        total = len(urls)
        for i, url in enumerate(urls, 1):
            if total > 1:
                self.after(0, self._update_progress, 0, self.t('status_downloading_n', i=i, total=total, url=truncate(url, 70)))
            else:
                self.after(0, self._update_progress, 0, self.t('status_fetching'))
            try:
                filepath, info = download_with_update(
                    url, target_dir, self._progress_hook, media,
                    on_update=lambda: self.after(0, self._update_progress, 0, self.t('status_updating')),
                )
                if filepath and os.path.exists(filepath):
                    succeeded.append((url, filepath, info or {}))
                else:
                    failed.append((url, self.t('reason_no_file')))
            except Exception as e:
                failed.append((url, truncate(str(e), 200)))
        self.after(0, self._on_done, succeeded, failed, total)

    def _progress_hook(self, d):
        status = d.get('status')
        if status == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            done = d.get('downloaded_bytes') or 0
            pct = min(done / total * 100, 100) if total else 0
            speed = d.get('speed') or 0
            speed_str = f'{speed / 1024 / 1024:.1f} MB/s' if speed else ''
            text = self.t('status_downloading_pct', pct=int(pct), speed=speed_str).strip()
            self.after(0, self._update_progress, pct, text)
        elif status == 'finished':
            self.after(0, self._update_progress, 100, self.t('status_processing'))

    def _update_progress(self, pct, text):
        self._set_progress(pct / 100)
        self._set_status(text)

    def _on_done(self, succeeded, failed, total):
        self._busy = False
        self._show_versions()
        for w in (self._btn, self._mode_switch, self._format_switch):
            w.configure(state='normal')

        if total == 1:
            if succeeded:
                _url, filepath, info = succeeded[0]
                title = info.get('title') or os.path.basename(filepath)
                uploader = info.get('uploader') or info.get('channel') or ''
                duration = format_duration(info.get('duration')) or ''
                meta = ' · '.join(x for x in (uploader, duration) if x)
                self._info.configure(text=f'{title}\n{meta}' if meta else title)
                self._set_progress(1)
                self._set_status(self.t('status_saved', name=os.path.basename(filepath)), OK)
            else:
                _url, err = failed[0]
                self._set_progress(0)
                self._set_status(self.t('status_failed', err=err), ERR)
            return

        n_ok = len(succeeded)
        self._set_progress(n_ok / total)
        color = OK if not failed else WARN if n_ok else ERR
        self._set_status(self.t('status_batch_done', ok=n_ok, total=total), color)
        if failed:
            lines = [f'• {truncate(url, 70)}\n   ({truncate(err, 90)})' for url, err in failed[:3]]
            if len(failed) > 3:
                lines.append(f'• +{len(failed) - 3}')
            self._info.configure(text=self.t('failed_header') + '\n' + '\n'.join(lines))


def self_test():
    # Used by the release build: proves the packaged app opens on that system.
    app = App()
    app.update_idletasks()
    app.destroy()
    subprocess.run([FFMPEG_PATH, '-version'], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    yt_dlp = ENGINE.load()
    with yt_dlp.YoutubeDL({'impersonate': yt_dlp.networking.impersonate.ImpersonateTarget('chrome'), 'quiet': True}):
        pass


def main():
    if '--self-test' in sys.argv:
        self_test()
        return
    if '--update-test' in sys.argv:
        engine.update_test()
        return
    if '--verify-engine' in sys.argv:
        engine.verify(sys.argv[sys.argv.index('--verify-engine') + 1])
        return
    App().mainloop()


if __name__ == '__main__':
    main()
