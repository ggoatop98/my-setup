<#
.SYNOPSIS
  Download a whole YouTube video, or only the part between -Start and -End.

.EXAMPLE
  yt-clip.ps1 -Url "https://youtu.be/xxxx"
  yt-clip.ps1 -Url "https://youtu.be/xxxx" -Start 1:05 -End 1:30
  yt-clip.ps1 -Url "https://youtu.be/xxxx" -Start 90 -End 120 -AudioOnly
#>
param(
    [Parameter(Mandatory = $true)][string]$Url,
    [string]$Start,
    [string]$End,
    [string]$OutDir = (Join-Path $env:USERPROFILE "Downloads\YouTube"),
    [switch]$AudioOnly,
    [switch]$BestQuality
)

$ErrorActionPreference = "Stop"

# Pick up tools installed after this shell started (winget ffmpeg, uv yt-dlp).
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
            [Environment]::GetEnvironmentVariable("Path", "User") + ";" +
            (Join-Path $env:USERPROFILE ".local\bin")

foreach ($tool in "yt-dlp", "ffmpeg") {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        throw "$tool not found. Install: yt-dlp -> 'uv tool install yt-dlp', ffmpeg -> 'winget install Gyan.FFmpeg'"
    }
}

function ConvertTo-Seconds([string]$t) {
    # Accepts 90, 90.5, 1:30, 01:02:03, 1:02:03.5
    $parts = $t.Trim().Split(":")
    if ($parts.Count -gt 3) { throw "Bad time: $t" }
    $sec = 0.0
    foreach ($p in $parts) { $sec = $sec * 60 + [double]::Parse($p, [Globalization.CultureInfo]::InvariantCulture) }
    return $sec
}

function Format-Stamp([double]$s) {
    $ts = [TimeSpan]::FromSeconds($s)
    $txt = "{0:00}m{1:00}s" -f [math]::Floor($ts.TotalMinutes), $ts.Seconds
    if ($ts.Milliseconds -gt 0) { $txt += ("{0:000}" -f $ts.Milliseconds) }
    return $txt
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$ytArgs = @("--no-playlist", "--restrict-filenames", "--windows-filenames", "-P", $OutDir, "--print", "after_move:filepath")

if ($AudioOnly) {
    $ytArgs += @("-f", "ba/b", "-x", "--audio-format", "mp3", "--audio-quality", "0")
} elseif ($BestQuality) {
    $ytArgs += @("-f", "bv*+ba/b", "--merge-output-format", "mp4")
} else {
    # Default: H.264 + AAC in MP4 so it plays everywhere (max 1080p on YouTube).
    $ytArgs += @("-f", "bv*+ba/b", "-S", "vcodec:h264,res,acodec:m4a", "--merge-output-format", "mp4")
}

if ($Start -or $End) {
    if (-not ($Start -and $End)) { throw "Give both -Start and -End for a clip." }
    $s = ConvertTo-Seconds $Start
    $e = ConvertTo-Seconds $End
    if ($e -le $s) { throw "-End ($End) must be after -Start ($Start)." }
    $ytArgs += @("--download-sections", ("*{0}-{1}" -f $s.ToString([Globalization.CultureInfo]::InvariantCulture), $e.ToString([Globalization.CultureInfo]::InvariantCulture)),
               "--force-keyframes-at-cuts",
               "-o", ("%(title).80B [%(id)s] {0}-{1}.%(ext)s" -f (Format-Stamp $s), (Format-Stamp $e)))
} else {
    $ytArgs += @("-o", "%(title).80B [%(id)s].%(ext)s")
}

# YouTube needs a JavaScript runtime for its player challenges; Node.js is installed here.
if (Get-Command node -ErrorAction SilentlyContinue) { $ytArgs += @("--js-runtimes", "node") }

$ytArgs += $Url

# yt-dlp writes progress and warnings to stderr; don't let PowerShell treat that as a failure.
$ErrorActionPreference = "Continue"
& yt-dlp @ytArgs 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { throw "yt-dlp failed (exit $LASTEXITCODE)." }
