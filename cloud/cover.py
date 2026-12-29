"""Generate a private, persistent Notion thumbnail from a public Reel."""
import base64
import json
import os
import subprocess
import tempfile
import uuid
from pathlib import Path
from urllib.request import Request, urlopen


def upload(video, notion):
    import imageio_ffmpeg
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "reel.mp4").write_bytes(base64.b64decode(video))
        jpg = subprocess.check_output([
            imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-protocol_whitelist", "file",
            "-f", "mov", "-i", "reel.mp4", "-vf", "scale=480:-2,thumbnail=30",
            "-frames:v", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "-"],
            cwd=folder, env={}, stderr=subprocess.DEVNULL, timeout=20)
    if not jpg.startswith(b"\xff\xd8"):
        raise ValueError()
    token = notion("file_uploads", {"mode": "single_part", "filename": "reel.jpg",
                                    "content_type": "image/jpeg"})["id"]
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="reel.jpg"\r\n'
            'Content-Type: image/jpeg\r\n\r\n').encode() + jpg + f'\r\n--{boundary}--\r\n'.encode()
    req = Request(f"https://api.notion.com/v1/file_uploads/{token}/send", data=body,
                  headers={"Authorization": "Bearer " + os.environ["NOTION_TOKEN"],
                           "Notion-Version": "2025-09-03",
                           "Content-Type": "multipart/form-data; boundary=" + boundary})
    with urlopen(req, timeout=30) as response:
        if json.load(response)["status"] != "uploaded":
            raise ValueError()
    return {"files": [{"type": "file_upload", "file_upload": {"id": token}, "name": "reel.jpg"}]}
