from config import (
    AUDIO_FORMATS,
    VIDEO_FORMATS,
    AUDIO_QUALITIES,
    VIDEO_QUALITIES,
)


class FormatService:

    @staticmethod
    def ask_option(title: str, options: dict) -> str:
        while True:
            print(f"\n{title}")

            for key, value in options.items():
                print(f"[{key}] {value}")

            selected = input("\nSelecciona una opción: ").strip()

            if selected in options:
                return selected

            print("Opción inválida. Inténtalo nuevamente.")

    @classmethod
    def select_media_type(
        cls,
        has_video: bool,
        has_audio: bool,
    ) -> str:
        options = {}

        if has_audio:
            options["1"] = "Audio"

        if has_video:
            options["2"] = "Video"

        if not options:
            raise RuntimeError(
                "No se encontraron pistas multimedia compatibles."
            )

        return cls.ask_option(
            "¿Qué deseas obtener?",
            options,
        )

    @classmethod
    def select_audio_format(cls) -> str:
        selected = cls.ask_option(
            "Selecciona el formato de audio:",
            AUDIO_FORMATS,
        )

        return AUDIO_FORMATS[selected]

    @classmethod
    def select_video_format(cls) -> str:
        selected = cls.ask_option(
            "Selecciona el formato de video:",
            VIDEO_FORMATS,
        )

        return VIDEO_FORMATS[selected]

    @classmethod
    def select_audio_quality(cls, extension: str) -> int | None:
        if extension in ("wav", "flac"):
            print(
                "\nEl formato seleccionado no utiliza "
                "un bitrate de salida configurable en este menú."
            )

            return None

        options = {
            key: f"{value} kbps"
            for key, value in AUDIO_QUALITIES.items()
        }

        selected = cls.ask_option(
            "Selecciona la calidad de audio:",
            options,
        )


        return AUDIO_QUALITIES[selected]

    @staticmethod
    def resolution_label(height: int) -> str:
        labels = {
            360: "360p",
            480: "480p",
            720: "720p HD",
            1080: "1080p Full HD",
            1440: "1440p QHD",
            2160: "2160p 4K",
        }

        return labels.get(height, f"{height}p")

    @classmethod
    def select_video_quality(
        cls,
        video_streams: list,
    ) -> tuple[int | None, int]:
        if not video_streams:
            raise RuntimeError("No hay pistas de video.")

        if len(video_streams) == 1:
            stream_index = 0

        else:
            streams_options = {}

            for index, stream in enumerate(video_streams):
                width = stream.get("width", "?")
                height = stream.get("height", "?")
                codec = stream.get("codec_name", "?")

                streams_options[str(index + 1)] = (
                    f"{width}x{height} | {codec}"
                )

            selected_stream = cls.ask_option(
                "Selecciona la pista de video:",
                streams_options,
            )

            stream_index = int(selected_stream) - 1

        stream = video_streams[stream_index]

        width = stream.get("width")
        height = stream.get("height")

        if not width or not height:
            print(
                "\nNo se pudo detectar la resolución. "
                "Se conservarán las dimensiones originales."
            )

            return None, stream_index

        options = {
            "0": (
                f"Resolución original ({width}x{height})"
            )
        }

        for key, target_height in VIDEO_QUALITIES.items():
            if target_height <= height:
                options[key] = cls.resolution_label(
                    target_height
                )

        selected = cls.ask_option(
            "Selecciona la resolución máxima de salida:",
            options,
        )

        if selected == "0":
            return None, stream_index

        return VIDEO_QUALITIES[selected], stream_index

    @classmethod
    def select_audio_stream(
        cls,
        audio_streams: list,
    ) -> int | None:
        if not audio_streams:
            return None

        if len(audio_streams) == 1:
            return 0

        options = {}

        for index, stream in enumerate(audio_streams):
            codec = stream.get("codec_name", "?")

            language = stream.get(
                "tags", {}
            ).get("language", "desconocido")

            channels = stream.get("channels", "?")

            options[str(index + 1)] = (
                f"{codec} | {language} | "
                f"{channels} canales"
            )

        selected = cls.ask_option(
            "Selecciona la pista de audio:",
            options,
        )

        return int(selected) - 1