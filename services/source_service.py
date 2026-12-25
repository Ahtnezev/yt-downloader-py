import json
import subprocess

from pathlib import Path
from urllib.parse import urlparse, unquote

from config import FFPROBE_BIN, SUPPORTED_EXTENSIONS


class SourceService:

    @classmethod
    def is_youtube_url(cls, source: str) -> bool:
        if not cls.is_url(source):
            return False

        hostname = (
            urlparse(source).hostname or ""
        ).lower()

        youtube_hosts = (
            "youtube.com",
            "youtu.be",
            "youtube-nocookie.com",
        )

        return any(
            hostname == host
            or hostname.endswith("." + host)
            for host in youtube_hosts
        )

    @staticmethod
    def is_url(source: str) -> bool:
        parsed = urlparse(source)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
        )

    @classmethod
    def validate_source(cls, source: str) -> str:
        source = source.strip().strip('"').strip("'")

        if not source:
            raise ValueError(
                "Debes introducir una URL o archivo."
            )

        if cls.is_youtube_url(source):
            raise ValueError(
                "Has introducido una página de YouTube.\n"
                "Esta versión admite archivos locales y "
                "URLs multimedia directas.\n"
                "FFprobe no puede interpretar directamente "
                "una página HTML como archivo multimedia."
            )

        if cls.is_url(source):
            return source

        path = Path(source).expanduser().resolve()

        if not path.exists():
            raise FileNotFoundError(
                f"No existe el archivo: {path}"
            )

        if not path.is_file():
            raise ValueError(
                "La ruta no corresponde a un archivo."
            )

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Extensión no soportada: {path.suffix}"
            )

        return str(path)

    @staticmethod
    def get_metadata(source: str) -> dict:
        command = [
            FFPROBE_BIN,
            "-v", "error",
            "-show_format",
            "-show_streams",
            "-of", "json",
            source,
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )

            return json.loads(result.stdout)

        except subprocess.TimeoutExpired:
            raise RuntimeError(
                "El recurso tardó demasiado en responder."
            )

        except FileNotFoundError:
            raise RuntimeError(
                "FFprobe no está instalado o no está en el PATH."
            )

        except subprocess.CalledProcessError as error:
            raise RuntimeError(
                "No se pudo analizar el recurso.\n"
                f"{error.stderr.strip()}"
            )

    @staticmethod
    def get_streams(metadata: dict) -> tuple[list, list]:
        streams = metadata.get("streams", [])

        video_streams = [
            stream for stream in streams
            if stream.get("codec_type") == "video"
            and not stream.get("disposition", {}).get(
                "attached_pic", 0
            )
        ]

        audio_streams = [
            stream for stream in streams
            if stream.get("codec_type") == "audio"
        ]

        return video_streams, audio_streams

    @classmethod
    def get_title(cls, source: str, metadata: dict) -> str:
        tags = metadata.get("format", {}).get("tags", {})

        title = tags.get("title")

        if title:
            return title

        if cls.is_url(source):
            parsed = urlparse(source)
            name = Path(unquote(parsed.path)).name

            return Path(name).stem or "media"

        return Path(source).stem

    @staticmethod
    def format_duration(seconds: float) -> str:
        seconds = max(0, int(seconds))

        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours:
            return f"{hours:02}:{minutes:02}:{seconds:02}"

        return f"{minutes:02}:{seconds:02}"

    @classmethod
    def display_metadata(cls, source: str, metadata: dict):
        format_data = metadata.get("format", {})

        title = cls.get_title(source, metadata)

        duration = float(
            format_data.get("duration") or 0
        )

        size = int(format_data.get("size") or 0)

        video_streams, audio_streams = cls.get_streams(metadata)

        print("\n--- Información del recurso ---")
        print(f"Título: {title}")
        print(
            f"Duración: {cls.format_duration(duration)}"
        )

        if size:
            print(f"Tamaño: {size / 1024 / 1024:.2f} MB")

        print(f"Pistas de video: {len(video_streams)}")
        print(f"Pistas de audio: {len(audio_streams)}")

        for index, stream in enumerate(video_streams, 1):
            width = stream.get("width", "?")
            height = stream.get("height", "?")
            codec = stream.get("codec_name", "desconocido")

            print(
                f"Video {index}: "
                f"{width}x{height} | {codec}"
            )

        for index, stream in enumerate(audio_streams, 1):
            codec = stream.get("codec_name", "desconocido")
            sample_rate = stream.get("sample_rate", "?")
            channels = stream.get("channels", "?")

            print(
                f"Audio {index}: {codec} | "
                f"{sample_rate} Hz | "
                f"{channels} canales"
            )