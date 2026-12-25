# ejecutar despues de descargar una cancion
# ffprobe -v error \
# -show_entries format_tags \
# -of json "downloads/Uno.mp3"

# ffprobe -v error \
# -show_entries format_tags \
# -of default=noprint_wrappers=1 \
# "downloads/Mi canción.mp3"

from services.youtube_service import YouTubeService
from config import DOWNLOAD_PATH


def select_option(message, valid_options):
    while True:
        option = input(message).strip()

        if option == "0":
            print("\nOperación cancelada.")
            return None

        if option in valid_options:
            return option

        print("\n❌ Opción inválida. Inténtalo nuevamente.\n")


def main():
    service = YouTubeService(DOWNLOAD_PATH)

    print(f"\n📁 Carpeta de descargas: {DOWNLOAD_PATH}")

    url = input("\nIngresa la URL de YouTube: ").strip()

    try:
        info = service.get_info(url)

        video = service.get_video_info(info)
        resolutions = service.get_video_resolutions(info)

        print("\n========== INFORMACIÓN ==========")
        print(f"Título: {video['title']}")
        print(f"Canal: {video['uploader']}")
        print(
            f"Duración: "
            f"{service.format_duration(video['duration'])}"
        )

        print("\n========== DESCARGA ==========")
        print("[1] Video")
        print("[2] Audio MP3")
        print("[0] Cancelar")

        option = select_option(
            "\nSelecciona una opción: ",
            ["1", "2"],
        )

        if option is None:
            return

        # =========================
        # DESCARGA DE VIDEO
        # =========================
        if option == "1":
            print("\n========== RESOLUCIONES ==========")

            for index, resolution in enumerate(
                resolutions,
                start=1,
            ):
                print(f"[{index}] {resolution}p")

            best_option = len(resolutions) + 1

            print(f"[{best_option}] Mejor disponible")
            print("[0] Cancelar")

            valid_options = [
                str(index)
                for index in range(1, best_option + 1)
            ]

            selection = select_option(
                "\nSelecciona una resolución: ",
                valid_options,
            )

            if selection is None:
                return

            if int(selection) == best_option:
                print("\nDescargando video en la mejor calidad...")
                service.download_video(url)
            else:
                resolution = resolutions[int(selection) - 1]

                print(f"\nDescargando video en {resolution}p...")

                service.download_video(url, resolution)

        # =========================
        # DESCARGA DE AUDIO
        # =========================
        elif option == "2":
            print("\n========== CALIDAD DE AUDIO ==========")

            audio_options = {
                "1": "128",
                "2": "192",
                "3": "256",
                "4": "320",
            }

            print("[1] 128 kbps")
            print("[2] 192 kbps")
            print("[3] 256 kbps")
            print("[4] 320 kbps")
            print("[0] Cancelar")

            selection = select_option(
                "\nSelecciona una calidad: ",
                audio_options,
            )

            if selection is None:
                return

            quality = audio_options[selection]

            print(f"\nDescargando MP3 a {quality} kbps...")

            service.download_audio(url, quality)

    except (ValueError, RuntimeError) as error:
        print(f"\n❌ Error: {error}")


if __name__ == "__main__":
    main()