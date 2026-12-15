# Standalone installer for refgraph (Windows x86_64).
# Usage:
#   irm https://github.com/LostDocument/refgraph/releases/latest/download/install.ps1 | iex
# Optional env vars:
#   $env:REFGRAPH_VERSION      Release tag (e.g. v0.1.0) or "latest" (default: latest)
#   $env:REFGRAPH_INSTALL_DIR  Destination directory (default: $env:LOCALAPPDATA\refgraph\bin)

$ErrorActionPreference = "Stop"

$Repo = "LostDocument/refgraph"
$Version = if ($env:REFGRAPH_VERSION) { $env:REFGRAPH_VERSION } else { "latest" }
$InstallDir = if ($env:REFGRAPH_INSTALL_DIR) {
    $env:REFGRAPH_INSTALL_DIR
} else {
    Join-Path $env:LOCALAPPDATA "refgraph\bin"
}

$Archive = "refgraph-x86_64-pc-windows-msvc.zip"
$BaseUrl = if ($Version -eq "latest") {
    "https://github.com/$Repo/releases/latest/download"
} else {
    "https://github.com/$Repo/releases/download/$Version"
}

$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("refgraph-install-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TmpDir -Force | Out-Null

try {
    $ArchivePath = Join-Path $TmpDir $Archive
    $SumsPath = Join-Path $TmpDir "SHA256SUMS.txt"

    Write-Host "Downloading $Archive ($Version)..."
    Invoke-WebRequest -Uri "$BaseUrl/$Archive" -OutFile $ArchivePath -UseBasicParsing
    Invoke-WebRequest -Uri "$BaseUrl/SHA256SUMS.txt" -OutFile $SumsPath -UseBasicParsing

    $ExpectedLine = Get-Content $SumsPath | Where-Object { $_ -match "\s+$([regex]::Escape($Archive))$" } | Select-Object -First 1
    if (-not $ExpectedLine) {
        throw "$Archive not found in SHA256SUMS.txt"
    }
    $ExpectedHash = ($ExpectedLine -split "\s+")[0].ToLowerInvariant()
    $ActualHash = (Get-FileHash -Path $ArchivePath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($ActualHash -ne $ExpectedHash) {
        throw "SHA-256 checksum mismatch for $Archive (expected $ExpectedHash, got $ActualHash)"
    }

    Expand-Archive -Path $ArchivePath -DestinationPath $TmpDir -Force
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    Copy-Item -Path (Join-Path $TmpDir "refgraph.exe") -Destination (Join-Path $InstallDir "refgraph.exe") -Force

    $UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $PathEntries = if ($UserPath) { $UserPath -split ";" } else { @() }
    if ($PathEntries -notcontains $InstallDir) {
        $NewPath = (@($PathEntries) + $InstallDir | Where-Object { $_ }) -join ";"
        [Environment]::SetEnvironmentVariable("Path", $NewPath, "User")
        Write-Host "Added $InstallDir to your user PATH. Restart your terminal to use 'refgraph'."
    }

    Write-Host "Installed refgraph to $(Join-Path $InstallDir 'refgraph.exe')"
} finally {
    Remove-Item -Path $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
}
