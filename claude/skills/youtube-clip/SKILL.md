---
name: youtube-clip
description: Download a YouTube video to this computer, either the whole video or only a time range (e.g. "1:05부터 1:30까지", "90초~120초"), as MP4 or audio-only MP3. Use when the user gives a YouTube link and asks to download, save, keep, cut, clip or trim it (유튜브 다운로드, 영상 저장, 구간 자르기, 몇 초부터 몇 초까지).
---

# YouTube download and clip

Uses `yt-dlp` (installed with `uv tool install "yt-dlp[default]"`, which includes the YouTube challenge solver; the script passes `--js-runtimes node`) and `ffmpeg` (winget `Gyan.FFmpeg`).
The script is `scripts/yt-clip.ps1` next to this file:
`{{HOME}}\.claude\skills\youtube-clip\scripts\yt-clip.ps1`.

## Run it (PowerShell tool)

Whole video:
```powershell
& "{{HOME}}\.claude\skills\youtube-clip\scripts\yt-clip.ps1" -Url "<url>"
```

Only a range (both times required; seconds `90`, `90.5` or clock `1:30`, `1:02:03`):
```powershell
& "{{HOME}}\.claude\skills\youtube-clip\scripts\yt-clip.ps1" -Url "<url>" -Start 1:05 -End 1:30
```

Options:
- `-OutDir <folder>`: where to save. Default `{{HOME}}\Downloads\YouTube`. Use the folder the user names.
- `-AudioOnly`: MP3 only (whole video or the range).
- `-BestQuality`: highest resolution (may be VP9/AV1, 4K). The default is H.264 MP4 up to 1080p, which plays everywhere.

Give the command a generous timeout (long videos take minutes) or run it in the background.
The last line printed is the saved file's full path.

## Converting what the user says

- "1분 5초부터 1분 30초까지" → `-Start 1:05 -End 1:30`
- "30초부터 45초" → `-Start 30 -End 45`
- "처음부터 20초까지" → `-Start 0 -End 20`
- "2분 10초부터 끝까지" → get the length first with `yt-dlp --print duration "<url>"`, then use it as `-End`.
- A link with `&t=` or `?t=` does not set the range; only the user's words do.

## After it runs

Tell the user the saved file path (from the last printed line) and its size. If the user asked for several ranges, run the script once per range.

## Troubleshooting

- "Sign in to confirm you're not a bot" / age-restricted / members-only: add `--cookies-from-browser chrome` (or `edge`) by editing the call to yt-dlp, only if the user agrees, since it reads their browser cookies.
- Errors right after YouTube changes: update with `uv tool upgrade yt-dlp`.
- Downloading is for the user's personal use; remind them once if they seem to plan redistribution of someone else's video.
