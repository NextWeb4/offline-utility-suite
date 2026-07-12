param(
    [switch]$SkipLaunch
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Assets = Join-Path $Root "release-assets"
$Build = Join-Path $Root "build"
$Version = "1.0.0"
$ExpectedAuthor = "HaoXiang Huang"

function Assert-True([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}

$executables = @(
    (Join-Path $Assets "folder-locker-v$Version-windows-x64.exe"),
    (Join-Path $Assets "srt-dedupe-v$Version-windows-x64.exe")
)

foreach ($path in $executables) {
    Assert-True (Test-Path -LiteralPath $path) "Missing executable: $path"
    $versionInfo = (Get-Item -LiteralPath $path).VersionInfo
    Assert-True ($versionInfo.CompanyName -eq $ExpectedAuthor) "Wrong CompanyName in $path"
    Assert-True ($versionInfo.LegalCopyright -like "*$ExpectedAuthor*") "Wrong copyright in $path"
    Assert-True ($versionInfo.ProductVersion -eq "1.0.0") "Wrong version in $path"
}

$html = Join-Path $Assets "srt-editor-v$Version.html"
Assert-True (Test-Path -LiteralPath $html) "Missing HTML editor asset."
$htmlText = Get-Content -Raw -Encoding UTF8 -LiteralPath $html
Assert-True ($htmlText.Contains("HaoXiang Huang")) "HTML author metadata is missing."
Assert-True ($htmlText.Contains("srtEditorLanguage")) "HTML language persistence is missing."

$zip = Join-Path $Assets "offline-utility-suite-v$Version-windows-x64.zip"
Assert-True (Test-Path -LiteralPath $zip) "Missing portable ZIP."
$extractRoot = Join-Path $Build "smoke-zip"
$fullExtract = [System.IO.Path]::GetFullPath($extractRoot)
$rootPrefix = $Root.TrimEnd('\') + '\'
Assert-True ($fullExtract.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) "Unsafe smoke extraction path."
if (Test-Path -LiteralPath $extractRoot) { Remove-Item -LiteralPath $extractRoot -Recurse -Force }
Expand-Archive -LiteralPath $zip -DestinationPath $extractRoot
$portable = Join-Path $extractRoot "offline-utility-suite-v$Version-windows-x64"
Assert-True (Test-Path -LiteralPath (Join-Path $portable "folder-locker.exe")) "ZIP is missing Folder Locker."
Assert-True (Test-Path -LiteralPath (Join-Path $portable "srt-dedupe.exe")) "ZIP is missing SRT De-duplicator."
Assert-True (Test-Path -LiteralPath (Join-Path $portable "srt-editor.html")) "ZIP is missing the HTML editor."

if (-not $SkipLaunch) {
    foreach ($path in ($executables + @((Join-Path $portable "folder-locker.exe"), (Join-Path $portable "srt-dedupe.exe")))) {
        $resolvedExecutable = [System.IO.Path]::GetFullPath($path)
        $process = Start-Process -FilePath $path -PassThru
        Start-Sleep -Seconds 4
        Assert-True (-not $process.HasExited) "Application exited during startup smoke test: $path"
        $matching = Get-CimInstance Win32_Process | Where-Object {
            $_.ExecutablePath -and
            [System.IO.Path]::GetFullPath($_.ExecutablePath).Equals($resolvedExecutable, [System.StringComparison]::OrdinalIgnoreCase)
        }
        foreach ($item in $matching) {
            $running = Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue
            if ($running) { $null = $running.CloseMainWindow() }
        }
        Start-Sleep -Milliseconds 800
        $matching = Get-CimInstance Win32_Process | Where-Object {
            $_.ExecutablePath -and
            [System.IO.Path]::GetFullPath($_.ExecutablePath).Equals($resolvedExecutable, [System.StringComparison]::OrdinalIgnoreCase)
        }
        foreach ($item in $matching) {
            Stop-Process -Id $item.ProcessId -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Milliseconds 300
        $remaining = Get-CimInstance Win32_Process | Where-Object {
            $_.ExecutablePath -and
            [System.IO.Path]::GetFullPath($_.ExecutablePath).Equals($resolvedExecutable, [System.StringComparison]::OrdinalIgnoreCase)
        }
        Assert-True (-not $remaining) "Application process remained after smoke cleanup: $path"
    }
}

Write-Output "UI smoke checks passed."
