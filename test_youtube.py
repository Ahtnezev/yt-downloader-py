import yt_dlp

url = "https://www.youtube.com/watch?v=ZXQGN0RkZ4Y"

options = {
    "format": (
        "bestvideo[height<=1080]+bestaudio/"
        "best[height<=1080]"
    ),
    "merge_output_format": "mp4",
    "outtmpl": "downloads/%(title)s.%(ext)s",
}

# unicamente mp3
    # "format": "bestaudio/best",
    # "outtmpl": "downloads/%(title)s.%(ext)s",
    # "postprocessors": [
    #     {
    #         "key": "FFmpegExtractAudio",
    #         "preferredcodec": "mp3",
    #         "preferredquality": "192",
    #     }
    # ],

with yt_dlp.YoutubeDL(options) as ydl:
    info = ydl.extract_info(url, download=False)

    print("Título:", info.get("title"))
    print("Duración:", info.get("duration"), "segundos")

    print("\nFormatos disponibles:")

    for fmt in info.get("formats", []):
        print(
            fmt.get("format_id"),
            fmt.get("ext"),
            fmt.get("resolution"),
            fmt.get("vcodec"),
            fmt.get("acodec"),
        )