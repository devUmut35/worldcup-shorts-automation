$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Dist = Join-Path $Root "dist"
$Stage = Join-Path $Dist "worldcup-shorts-automation"
$Zip = Join-Path $Dist "worldcup-shorts-automation-github.zip"

New-Item -ItemType Directory -Force -Path $Dist | Out-Null

$ResolvedDist = Resolve-Path $Dist
if (Test-Path $Stage) {
    $ResolvedStage = Resolve-Path $Stage
    if (-not $ResolvedStage.Path.StartsWith($ResolvedDist.Path)) {
        throw "Refusing to remove unexpected path: $ResolvedStage"
    }
    Remove-Item -LiteralPath $ResolvedStage.Path -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $Stage | Out-Null

$skipDirs = @(
    ".git",
    "output",
    "models",
    "tools",
    "dist",
    "github_upload",
    "__pycache__",
    ".pytest_cache",
    ".vscode",
    ".idea"
)

$skipExtensions = @(
    ".mp4",
    ".mp3",
    ".wav",
    ".m4a",
    ".aac",
    ".flac",
    ".ogg",
    ".onnx",
    ".ort",
    ".dll",
    ".exe",
    ".zip",
    ".rar",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".pyc"
)

Get-ChildItem -LiteralPath $Root -Recurse -File -Force | ForEach-Object {
    $file = $_
    $rootPrefix = $Root.Path.TrimEnd('\') + '\'
    $relative = $file.FullName.Substring($rootPrefix.Length)
    $parts = $relative -split '[\\/]'

    foreach ($dir in $skipDirs) {
        if ($parts -contains $dir) {
            return
        }
    }

    if ($skipExtensions -contains $file.Extension.ToLowerInvariant()) {
        return
    }

    $target = Join-Path $Stage $relative
    New-Item -ItemType Directory -Force -Path (Split-Path $target -Parent) | Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $target
}

if (Test-Path $Zip) {
    Remove-Item -LiteralPath $Zip -Force
}

Compress-Archive -Path $Stage -DestinationPath $Zip -CompressionLevel Optimal

Write-Host "Wrote $Zip"
