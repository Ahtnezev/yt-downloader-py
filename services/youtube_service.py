
import re
from pathlib import Path

import yt_dlp

from PIL import Image

from mutagen.id3 import (
    ID3,
    TIT2,
    TPE1,
    TALB,
    APIC,
    TDRC,
    error,
)

from mutagen.id3 import (
    ID3, TIT2, TPE1, TALB, APIC, TDRC, error
)


class YouTubeService:

    def __init__(self, download_path):
        self.download_path = Path(download_path)
        self.download_path.mkdir(parents=True, exist_ok=True)

    # ==========================================
    # INFORMACION
    # ==========================================

    def get_info(self, url):

        options = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "noplaylist": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.extract_info(url, download=False)

    def get_video_info(self, info):

        return {
            "title": info.get("title", "Sin título"),
            "uploader": info.get("uploader", "Desconocido"),
            "duration": info.get("duration", 0),
            "thumbnail": info.get("thumbnail"),
            "artist": info.get("artist") or info.get("creator"),
            "album": info.get("album"),
        }

    def get_video_resolutions(self, info):

        resolutions = set()

        for fmt in info.get("formats", []):

            height = fmt.get("height")

            if (
                height
                and fmt.get("vcodec") != "none"
                and height >= 144
            ):
                resolutions.add(height)

        return sorted(resolutions)

    def format_duration(self, seconds):

        if not seconds:
            return "Desconocida"

        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)

        if hours:
            return f"{hours:02}:{minutes:02}:{seconds:02}"

        return f"{minutes:02}:{seconds:02}"

    # ==========================================
    # DESCARGAR VIDEO
    # ==========================================

    def download_video(self, url, resolution=None):

        if resolution:
            format_option = (
                f"bestvideo[height<={resolution}]"
                f"+bestaudio/best"
            )
        else:
            format_option = "bestvideo+bestaudio/best"

        options = {
            "format": format_option,
            "merge_output_format": "mp4",
            "outtmpl": str(
                self.download_path / "%(title)s.%(ext)s"
            ),
            "noplaylist": True,
            "quiet": False,

            # Convertir a H.264 + AAC para QuickTime
            "postprocessors": [
                {
                    "key": "FFmpegVideoConvertor",
                    "preferedformat": "mp4",
                }
            ],
            "postprocessor_args": {
                "videoconvertor": [
                    "-c:v", "libx264",
                    "-preset", "medium",
                    "-crf", "23",
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-movflags", "+faststart",
                ]
            },
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        print("\nVideo descargado correctamente.")


    # ==========================================
    # DESCARGAR AUDIO MP3
    # ==========================================

    def download_audio(self, url, quality="192"):
        options = {
            "format": "bestaudio/best",
            "outtmpl": str(
                self.download_path / "%(title)s.%(ext)s"
            ),
            "noplaylist": True,
            "writethumbnail": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": quality,
                }
            ],
            "quiet": False,
        }

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=False)

                original_filename = Path(ydl.prepare_filename(info))

                # Descargar y convertir el audio.
                ydl.download([url])

            mp3_path = original_filename.with_suffix(".mp3")

            if not mp3_path.exists():
                raise RuntimeError(
                    f"No se encontró el MP3 generado: {mp3_path}"
                )

            # Buscar la miniatura descargada.
            thumbnail_path = None

            for extension in [".webp", ".jpg", ".jpeg", ".png"]:
                candidate = original_filename.with_suffix(extension)

                if candidate.exists():
                    thumbnail_path = candidate
                    break

            # Obtener información para los metadatos.
            original_title = info.get("title", "Sin título")

            match = re.match(r"^(.+?)\s+-\s+(.+)$", original_title)

            if match:
                artist = match.group(1).strip()
                title = match.group(2).strip()
            else:
                artist = (
                    info.get("artist")
                    or info.get("creator")
                    or info.get("uploader")
                    or "Desconocido"
                )
                title = original_title

            album = info.get("album")

            release_date = info.get("release_date")
            year = (
                str(release_date)[:4]
                if release_date
                else info.get("release_year")
            )

            print(f"\nArtista: {artist}")
            print(f"Canción: {title}")
            print(f"Álbum: {album or 'Desconocido'}")

            # Incrustar metadatos y portada.
            self.set_mp3_metadata(
                file_path=mp3_path,
                title=title,
                artist=artist,
                album=album,
                year=year,
                thumbnail=thumbnail_path,
            )

            # Eliminar miniatura temporal.
            if thumbnail_path and thumbnail_path.exists():
                thumbnail_path.unlink()

            print(f"\nMP3 guardado correctamente: {mp3_path}")

            return str(mp3_path)

        except Exception as error:
            raise RuntimeError(
                f"No se pudo descargar el audio: {error}"
            )

    # ==========================================
    # METADATOS ID3
    # ==========================================

    def set_mp3_metadata(
        self,
        file_path,
        title,
        artist,
        album=None,
        year=None,
        thumbnail=None,
    ):
        try:
            file_path = Path(file_path)

            try:
                tags = ID3(file_path)
            except error:
                tags = ID3()

            # Información de la canción.
            tags["TIT2"] = TIT2(encoding=3, text=title)
            tags["TPE1"] = TPE1(encoding=3, text=artist)

            if album:
                tags["TALB"] = TALB(encoding=3, text=album)

            if year:
                tags["TDRC"] = TDRC(encoding=3, text=str(year))

            # Convertir e incrustar portada.
            if thumbnail and Path(thumbnail).exists():
                thumbnail = Path(thumbnail)
                converted_thumbnail = thumbnail.with_name(
                    thumbnail.stem + "_cover.jpg"
                )

                try:
                    with Image.open(thumbnail) as image:
                        image.convert("RGB").save(
                            converted_thumbnail,
                            "JPEG",
                            quality=90,
                        )

                    with open(converted_thumbnail, "rb") as image_file:
                        image_data = image_file.read()

                    tags["APIC"] = APIC(
                        encoding=3,
                        mime="image/jpeg",
                        type=3,
                        desc="Portada",
                        data=image_data,
                    )

                finally:
                    if converted_thumbnail.exists():
                        converted_thumbnail.unlink()

            tags.save(file_path, v2_version=3)

        except Exception as e:
            raise RuntimeError(
                f"Error al guardar metadatos: {e}"
            )