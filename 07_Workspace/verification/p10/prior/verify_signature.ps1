# Run with PowerShell 7 on .NET 6 or newer.
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$keyPath = Join-Path $PSScriptRoot 'reviewer.pem'
$keyHash = (Get-FileHash -LiteralPath $keyPath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($keyHash -cne "5e58ca2d9c068576108af26002aea13c5d8d93e23e38b68d5857a0ff3ca6a06e") {
    throw "Reviewer key commitment failed"
}
$manifest = [IO.File]::ReadAllBytes((Join-Path $PSScriptRoot "SHA256SUMS.txt"))
$signature = [IO.File]::ReadAllBytes((Join-Path $PSScriptRoot "signature.bin"))
$rsa = [System.Security.Cryptography.RSA]::Create()
try {
    $rsa.ImportFromPem([IO.File]::ReadAllText($keyPath))
    $valid = $rsa.VerifyData($manifest, $signature, [System.Security.Cryptography.HashAlgorithmName]::SHA256, [System.Security.Cryptography.RSASignaturePadding]::Pkcs1)
    if (-not $valid) { throw "Invalid reviewer signature" }
} finally {
    $rsa.Dispose()
}
$seen = @{}
foreach ($line in [Text.Encoding]::UTF8.GetString($manifest).Split([char]10)) {
    if (-not $line) { continue }
    if ($line -cnotmatch '^([0-9a-f]{64})  ([a-zA-Z0-9_./-]+)$') { throw "Invalid manifest entry" }
    $expected = $Matches[1]
    $relative = $Matches[2]
    if ($relative.StartsWith('/') -or $relative.Contains('..') -or $seen.ContainsKey($relative)) {
        throw "Invalid or duplicate manifest path"
    }
    $seen[$relative] = $true
    $actual = (Get-FileHash -LiteralPath (Join-Path $PSScriptRoot $relative) -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($expected -cne $actual) { throw "Modified file $relative" }
}
if ($seen.Count -lt 1) { throw "No files signed" }
Write-Output "Reviewer signature and $($seen.Count) file hashes verified."
