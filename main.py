from services.youtube_service import YouTubeService

# ejecutar despues de descargar una cancion
# ffprobe -v error \
# -show_entries format_tags \
# -of json "downloads/Uno.mp3"

# ffprobe -v error \
# -show_entries format_tags \
# -of default=noprint_wrappers=1 \
# "downloads/Mi canción.mp3"

from config import DOWNLOAD_PATH

def main():
    service = YouTubeService(DOWNLOAD_PATH)

    url = input("Ingresa la URL de YouTube: ").strip()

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

        option = input("\nSelecciona una opción: ")

        if option == "1":
            print("\nResoluciones disponibles:")

            for index, resolution in enumerate(
                resolutions, start=1
            ):
                print(f"[{index}] {resolution}p")

            best_option = len(resolutions) + 1

            print(f"[{best_option}] Mejor disponible")

            selection = int(
                input("\nSelecciona una resolución: ")
            )

            if selection == best_option:
                service.download_video(url)

            elif 1 <= selection <= len(resolutions):
                resolution = resolutions[selection - 1]

                service.download_video(url, resolution)

            else:
                print("Resolución inválida.")

        elif option == "2":
            print("\nCalidades de audio:")
            print("[1] 128 kbps")
            print("[2] 192 kbps")
            print("[3] 256 kbps")
            print("[4] 320 kbps")

            audio_options = {
                "1": "128",
                "2": "192",
                "3": "256",
                "4": "320",
            }

            selection = input("\nSelecciona una calidad: ")

            if selection not in audio_options:
                print("Calidad inválida.")
                return

            service.download_audio(
                url,
                audio_options[selection],
            )

        else:
            print("Opción inválida.")

    except (ValueError, RuntimeError) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()