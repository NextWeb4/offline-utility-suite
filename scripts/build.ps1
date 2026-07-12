param(
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Build = Join-Path $Root "build"
$Dist = Join-Path $Root "dist"
$Assets = Join-Path $Root "release-assets"
$Version = "1.0.0"

function Remove-WorkspaceDirectory([string]$Path) {
    $full = [System.IO.Path]::GetFullPath($Path)
    $rootPrefix = $Root.TrimEnd('\') + '\'
    if (-not $full.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to remove a path outside the workspace: $full"
    }
    if (Test-Path -LiteralPath $full) {
        Remove-Item -LiteralPath $full -Recurse -Force
    }
}

Set-Location $Root
$env:PYTHONPATH = Join-Path $Root "src"

& $Python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed; build stopped." }

Remove-WorkspaceDirectory $Build
Remove-WorkspaceDirectory $Dist
Remove-WorkspaceDirectory $Assets
New-Item -ItemType Directory -Path $Build, $Dist, $Assets -Force | Out-Null

& $Python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name "folder-locker" `
    --paths (Join-Path $Root "src") `
    --version-file (Join-Path $Root "resources\folder-locker-version.txt") `
    --distpath $Dist `
    --workpath (Join-Path $Build "folder-locker") `
    --specpath $Build `
    (Join-Path $Root "scripts\entry_folder_locker.py")
if ($LASTEXITCODE -ne 0) { throw "Folder Locker packaging failed." }

& $Python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name "srt-dedupe" `
    --paths (Join-Path $Root "src") `
    --collect-all "tkinterdnd2" `
    --version-file (Join-Path $Root "resources\srt-dedupe-version.txt") `
    --distpath $Dist `
    --workpath (Join-Path $Build "srt-dedupe") `
    --specpath $Build `
    (Join-Path $Root "scripts\entry_srt_dedupe.py")
if ($LASTEXITCODE -ne 0) { throw "SRT De-duplicator packaging failed." }

$FolderAsset = Join-Path $Assets "folder-locker-v$Version-windows-x64.exe"
$SrtAsset = Join-Path $Assets "srt-dedupe-v$Version-windows-x64.exe"
$HtmlAsset = Join-Path $Assets "srt-editor-v$Version.html"
Copy-Item -LiteralPath (Join-Path $Dist "folder-locker.exe") -Destination $FolderAsset
Copy-Item -LiteralPath (Join-Path $Dist "srt-dedupe.exe") -Destination $SrtAsset
Copy-Item -LiteralPath (Join-Path $Root "web\srt-editor.html") -Destination $HtmlAsset

$PortableName = "offline-utility-suite-v$Version-windows-x64"
$Portable = Join-Path $Build $PortableName
New-Item -ItemType Directory -Path $Portable -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $Dist "folder-locker.exe") -Destination (Join-Path $Portable "folder-locker.exe")
Copy-Item -LiteralPath (Join-Path $Dist "srt-dedupe.exe") -Destination (Join-Path $Portable "srt-dedupe.exe")
Copy-Item -LiteralPath (Join-Path $Root "web\srt-editor.html") -Destination (Join-Path $Portable "srt-editor.html")
Copy-Item -LiteralPath (Join-Path $Root "README.md") -Destination $Portable
Copy-Item -LiteralPath (Join-Path $Root "LICENSE") -Destination $Portable
Copy-Item -LiteralPath (Join-Path $Root "THIRD_PARTY_NOTICES.md") -Destination $Portable

$ZipAsset = Join-Path $Assets "$PortableName.zip"
Compress-Archive -LiteralPath $Portable -DestinationPath $ZipAsset -CompressionLevel Optimal

$ChecksumPath = Join-Path $Assets "SHA256SUMS.txt"
$checksumLines = Get-ChildItem -LiteralPath $Assets -File |
    Where-Object { $_.Name -ne "SHA256SUMS.txt" } |
    Sort-Object Name |
    ForEach-Object {
        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        "$hash  $($_.Name)"
    }
[System.IO.File]::WriteAllLines($ChecksumPath, $checksumLines, [System.Text.UTF8Encoding]::new($false))

Write-Output "Build completed: $Assets"
Get-ChildItem -LiteralPath $Assets -File | Select-Object Name, Length
