"""유튜브 전체 영상 저장과 선택 구간 추출. Python 표준 라이브러리만 사용한다."""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

TOOLS = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "tools" / "youtube-video"


def run(command, capture=False):
    return subprocess.run([str(p) for p in command], check=True, text=True,
                          encoding="utf-8",
                          stdout=subprocess.PIPE if capture else None)


def seconds(value):
    parts = value.split(":")
    if not 1 <= len(parts) <= 3 or any(not re.fullmatch(r"\d+(?:\.\d+)?", p) for p in parts):
        raise argparse.ArgumentTypeError("시간은 초, 분:초, 시:분:초로 입력하세요.")
    if any(float(p) >= 60 for p in parts[1:]):
        raise argparse.ArgumentTypeError("초와 시:분:초의 분은 60 미만이어야 합니다.")
    total = 0.0
    for part in parts:
        total = total * 60 + float(part)
    if not math.isfinite(total):
        raise argparse.ArgumentTypeError("유효한 시간을 입력하세요.")
    return total


def youtube_url(value):
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https"):
        raise ValueError("유튜브 영상의 전체 https 주소를 입력하세요.")
    if host in ("youtu.be", "www.youtu.be"):
        video_id = parsed.path.strip("/")
    elif host in ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"):
        video_id = parse_qs(parsed.query).get("v", [""])[0]
        if parsed.path.startswith(("/shorts/", "/live/", "/embed/")):
            video_id = parsed.path.split("/")[2]
    else:
        raise ValueError("유튜브 영상 주소만 지원합니다.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("주소에서 유튜브 영상 번호를 찾을 수 없습니다.")
    return "https://www.youtube.com/watch?v=" + video_id


def probe(path):
    data = json.loads(run([TOOLS / "ffprobe.exe", "-v", "error", "-show_format",
                           "-show_streams", "-of", "json", path], capture=True).stdout)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("파일에서 영상 트랙을 찾지 못했습니다.")
    return {"파일": str(path), "길이_초": float(data["format"]["duration"]),
            "해상도": f"{video['width']}x{video['height']}",
            "소리": any(s["codec_type"] == "audio" for s in data["streams"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("url", nargs="?", help="유튜브 영상 주소")
    source.add_argument("--input", type=Path, help="이미 받은 영상 파일")
    parser.add_argument("--start", type=seconds, help="발췌 시작 시간")
    parser.add_argument("--end", type=seconds, help="발췌 종료 시간")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd() / "outputs", help="결과 저장 폴더")
    parser.add_argument("--check-tools", action="store_true", help="공용 도구 확인")
    args = parser.parse_args()
    if (args.start is None) != (args.end is None):
        parser.error("시작과 종료 시간을 함께 입력하세요.")
    if args.start is not None and args.end <= args.start:
        parser.error("종료 시간은 시작 시간보다 커야 합니다.")
    for name in ("yt-dlp.exe", "ffmpeg.exe", "ffprobe.exe"):
        if not (TOOLS / name).is_file():
            raise FileNotFoundError(f"공용 도구가 없습니다: {TOOLS / name}")
    if args.check_tools:
        for name in ("yt-dlp.exe", "ffmpeg.exe", "ffprobe.exe"):
            flag = "--version" if name == "yt-dlp.exe" else "-version"
            print(name + ": " + run([TOOLS / name, flag], capture=True).stdout.splitlines()[0])
        return
    if not (args.url or args.input):
        parser.error("유튜브 주소 또는 --input 파일을 입력하세요.")
    if args.input and args.start is None:
        parser.error("기존 파일을 사용할 때는 시작과 종료 시간을 지정하세요.")
    url = youtube_url(args.url) if args.url else None
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if url:
        command = [TOOLS / "yt-dlp.exe", "--encoding", "utf-8", "--ignore-config", "--no-playlist", "--no-overwrites",
                   "--no-simulate", "--no-progress", "--retries", "3", "--fragment-retries", "3",
                   "--socket-timeout", "30", "--ffmpeg-location", TOOLS,
                   "-f", "bv[vcodec^=avc1]+ba[acodec^=mp4a]/b[ext=mp4]/bv+ba/b",
                   "--merge-output-format", "mp4", "--print", "after_move:filepath",
                   "-o", output / "%(title).100B [%(id)s].%(ext)s"]
        node = shutil.which("node")
        if node:
            command += ["--js-runtimes", "node:" + node]
        print("전체 영상을 다운로드합니다.", flush=True)
        original = Path(run(command + [url], capture=True).stdout.strip().splitlines()[-1]).resolve()
    else:
        original = args.input.resolve()
    result = [probe(original)]
    if args.start is not None:
        if args.end > result[0]["길이_초"]:
            raise ValueError("종료 시간이 영상 전체 길이를 초과합니다. 전체 파일은 보존했습니다.")
        duration = args.end - args.start
        stamp = lambda value: f"{value:g}".replace(".", "_")
        clip = output / f"{original.stem}_발췌_{stamp(args.start)}초-{stamp(args.end)}초.mp4"
        if clip.exists():
            raise FileExistsError(f"같은 이름의 발췌 파일이 있습니다: {clip}")
        print(f"{args.start:g}초부터 {duration:g}초 분량을 추출합니다.", flush=True)
        run([TOOLS / "ffmpeg.exe", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
             "-ss", str(args.start), "-i", original, "-t", str(duration),
             "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "libx264", "-preset", "fast",
             "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", clip])
        info = probe(clip)
        if abs(info["길이_초"] - duration) > 0.15 or info["소리"] != result[0]["소리"]:
            raise ValueError("발췌 파일의 길이 또는 소리 검사가 실패했습니다.")
        run([TOOLS / "ffmpeg.exe", "-hide_banner", "-loglevel", "error", "-nostdin", "-xerror",
             "-i", clip, "-map", "0:v:0", "-map", "0:a:0?", "-f", "null", "-"])
        result.append(info)
    print(json.dumps({"결과": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"작업 실패: {error}", file=sys.stderr)
        sys.exit(1)
