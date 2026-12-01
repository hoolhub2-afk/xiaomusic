from xiaomusic.utils.system_utils import download_and_extract

if __name__ == "__main__":
    import asyncio

    url = "https://https://github.com/hoolhub2-afk/xiaomusic/releases/download/main/download/main/app-amd64-lite.tar.gz"
    target_directory = "./tmp/app"
    asyncio.run(download_and_extract(url, target_directory))
