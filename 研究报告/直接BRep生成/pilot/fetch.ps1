param(
    [Parameter(Mandatory=$true)][string]$Cache
)
$ErrorActionPreference = 'Stop'
$destination = [System.IO.Path]::GetFullPath($Cache)
[void][System.IO.Directory]::CreateDirectory($destination)
$seen = @{}
foreach ($item in (Import-Csv -LiteralPath (Join-Path $PSScriptRoot 'sources.csv') -Encoding UTF8)) {
    if ($item.sha256 -notmatch '^[0-9a-f]{64}$' -or $item.source -notmatch '^https://raw\.githubusercontent\.com/(AutodeskAILab/BRepNet|Open-Cascade-SAS/OCCT)/') {
        throw 'Unexpected sample identifier'
    }
    if ($seen.ContainsKey($item.sha256)) { continue }
    $path = Join-Path $destination ($item.sha256 + '.step')
    if (-not (Test-Path -LiteralPath $path)) {
        $tempPath = Join-Path $destination ([guid]::NewGuid().ToString('N') + '.tmp')
        try {
            Invoke-WebRequest -UseBasicParsing -Uri $item.source -TimeoutSec 90 -OutFile $tempPath
            if ((Get-FileHash -Algorithm SHA256 -LiteralPath $tempPath).Hash -ne $item.sha256) {
                throw "Hash mismatch for $($item.file)"
            }
            Move-Item -LiteralPath $tempPath -Destination $path
        } finally {
            if (Test-Path -LiteralPath $tempPath) { Remove-Item -LiteralPath $tempPath }
        }
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash -ne $item.sha256) {
        throw "Unexpected cached file at $path"
    }
    $seen[$item.sha256] = $true
}
Write-Output "Verified $($seen.Count) unique files."
