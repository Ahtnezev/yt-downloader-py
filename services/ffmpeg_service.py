import re
import shutil
import subprocess

from pathlib import Path

from config import (
    DOWNLOAD_DIR,
    FFMPEG_BIN,
    FFPROBE_BIN,
)


class FFmpegService:

    @staticmethod
    def check_dependencies():
        missing = []

        if not shutil.which(FFMPEG_BIN):
            missing.append(FFMPEG_BIN)

        if not shutil.which(FFPROBE_BIN):
            missing.append(FFPROBE_BIN)

        if missing:
            raise RuntimeError(
                "Faltan dependencias: "
                + ", ".join(missing)
                + "\nInstala FFmpeg antes de continuar."
            )

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        filename = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]',
            "",
            filename,
        )

        filename = re.sub(r"\s+", " ", filename).strip()

        filename = filename.strip(". ")

        return filename[:150] or "media"

    @classmethod
    def get_output_path(
        cls,
        title: str,
        extension: str,
    ) -> Path:
        filename = cls.sanitize_filename(title)

        output = DOWNLOAD_DIR / f"{filename}.{extension}"

        counter = 1

        while output.exists():
            output = DOWNLOAD_DIR / (
                f"{filename} ({counter}).{extension}"
            )

            counter += 1

        return output

    @staticmethod
    def parse_progress_time(value: str) -> float:
        try:
            hours, minutes, seconds = value.split(":")

            return (
                float(hours) * 3600
                + float(minutes) * 60
                + float(seconds)
            )

        except (ValueError, AttributeError):
            return 0

    @staticmethod
    def display_progress(
        current: float,
        duration: float,
    ):
        if duration <= 0:
            return

        percentage = min(
            100,
            max(0, current / duration * 100),
        )

        bar_size = 30

        filled = int(
            bar_size * percentage / 100
        )

        bar = (
            "█" * filled
            + "░" * (bar_size - filled)
        )

        print(
            f"\r[{bar}] {percentage:6.2f}%",
            end="",
            flush=True,
        )

    @classmethod
    def execute(
        cls,
        command: list,
        duration: float = 0,
    ):
        from tempfile import TemporaryFile

        with TemporaryFile(mode="w+t") as error_file:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=error_file,
                text=True,
                bufsize=1,
            )

            try:
                for line in process.stdout:
                    line = line.strip()

                    if line.startswith("out_time="):
                        current = cls.parse_progress_time(
                            line.split("=", 1)[1]
                        )

                        cls.display_progress(
                            current,
                            duration,
                        )

                return_code = process.wait()

            except KeyboardInterrupt:
                process.kill()
                process.wait()

                raise

            finally:
                process.stdout.close()

            if return_code != 0:
                error_file.seek(0)
                error_message = error_file.read()

                raise RuntimeError(
                    "FFmpeg no pudo procesar el recurso.\n"
                    f"{error_message[-3000:]}"
                )

        if duration > 0:
            cls.display_progress(duration, duration)

        print()

    @staticmethod
    def get_audio_codec_options(
        extension: str,
        bitrate: int | None,
    ) -> list:
        codecs = {
            "mp3": "libmp3lame",
            "m4a": "aac",
            "wav": "pcm_s16le",
            "opus": "libopus",
            "flac": "flac",
        }

        if extension not in codecs:
            raise ValueError(
                f"Formato de audio no soportado: {extension}"
            )

        if bitrate is None and extension not in ("wav", "flac"):
            return ["-c:a", "copy"]

        options = ["-c:a", codecs[extension]]

        if bitrate and extension not in ("wav", "flac"):
            options.extend([
                "-b:a",
                f"{bitrate}k",
            ])

        return options

    @classmethod
    def convert_audio(
        cls,
        source: str,
        output: Path,
        extension: str,
        bitrate: int | None,
        duration: float,
        audio_stream_index: int = 0,
    ):
        command = [
            FFMPEG_BIN,
            "-hide_banner",
            "-nostdin",
            "-y",
            "-i", source,
            "-map", f"0:a:{audio_stream_index}",
            "-vn",
            *cls.get_audio_codec_options(
                extension,
                bitrate,
            ),
            "-progress", "pipe:1",
            "-nostats",
            str(output),
        ]

        try:
            cls.execute(command, duration)

        except BaseException:
            output.unlink(missing_ok=True)
            raise

    @staticmethod
    def get_video_codec_options(extension: str) -> list:
        codecs = {
            "mp4": [
                "-c:v", "libx264",
                "-crf", "20",
                "-preset", "medium",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
            ],
            "mkv": [
                "-c:v", "libx264",
                "-crf", "20",
                "-preset", "medium",
            ],
            "webm": [
                "-c:v", "libvpx-vp9",
                "-crf", "28",
                "-b:v", "0",
            ],
        }

        if extension not in codecs:
            raise ValueError(
                f"Formato de video no soportado: {extension}"
            )

        return codecs[extension]

    @staticmethod
    def get_video_audio_options(extension: str) -> list:
        if extension == "webm":
            return [
                "-c:a", "libopus",
                "-b:a", "128k",
            ]

        return [
            "-c:a", "aac",
            "-b:a", "192k",
        ]

    @classmethod
    def convert_video(
        cls,
        source: str,
        output: Path,
        extension: str,
        resolution: int | None,
        duration: float,
        video_stream_index: int = 0,
        audio_stream_index: int | None = 0,
    ):
        command = [
            FFMPEG_BIN,
            "-hide_banner",
            "-nostdin",
            "-y",
            "-i", source,
            "-map", f"0:v:{video_stream_index}",
        ]

        if audio_stream_index is not None:
            command.extend([
                "-map",
                f"0:a:{audio_stream_index}",
            ])

        command.extend(
            cls.get_video_codec_options(extension)
        )

        if resolution:
            command.extend([
                "-vf",
                f"scale=-2:'min({resolution},ih)'",
            ])

        if audio_stream_index is not None:
            command.extend(
                cls.get_video_audio_options(extension)
            )

        command.extend([
            "-progress", "pipe:1",
            "-nostats",
            str(output),
        ])

        try:
            cls.execute(command, duration)

        except BaseException:
            output.unlink(missing_ok=True)
            raise