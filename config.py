
from pathlib import Path
from Foundation import NSFileManager, NSSearchPathForDirectoriesInDomains
from Foundation import NSUserDomainMask
from Foundation import NSDownloadsDirectory

# Directorio raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent

# Directorio temporal/local del proyecto
DOWNLOAD_DIR = BASE_DIR / "downloads"

# Detectar la carpeta Descargas real de macOS
def get_downloads_directory():
    try:
        paths = NSSearchPathForDirectoriesInDomains(
            NSDownloadsDirectory,
            NSUserDomainMask,
            True
        )

        if paths:
            return Path(str(paths[0]))

    except Exception:
        pass

    return Path.home() / "Downloads"


DOWNLOADS_DIR = get_downloads_directory()

# Carpeta donde se guardará la música para VLC
DOWNLOAD_PATH = DOWNLOADS_DIR / "Musica VLC"
DOWNLOAD_PATH.mkdir(parents=True, exist_ok=True)

# Ejecutables
FFMPEG_BIN = "ffmpeg"
FFPROBE_BIN = "ffprobe"

# Formatos de salida
AUDIO_FORMATS = {
    "1": "mp3",
    "2": "m4a",
    "3": "wav",
    "4": "opus",
    "5": "flac",
}

VIDEO_FORMATS = {
    "1": "mp4",
    "2": "mkv",
    "3": "webm",
}

# Calidad de audio en kbps
AUDIO_QUALITIES = {
    "1": 128,
    "2": 192,
    "3": 256,
    "4": 320,
}

DEFAULT_AUDIO_BITRATE = 320

# Altura máxima para limitar resolución
VIDEO_QUALITIES = {
    "1": 360,
    "2": 480,
    "3": 720,
    "4": 1080,
    "5": 1440,
    "6": 2160,
}

# Extensiones locales admitidas
SUPPORTED_EXTENSIONS = {
    ".mp4",
    ".mkv",
    ".webm",
    ".mov",
    ".avi",
    ".mp3",
    ".m4a",
    ".wav",
    ".flac",
    ".ogg",
    ".opus",
    ".m3u8",
}
