param(
    [Parameter(Mandatory)] [string]$Bundle,
    [Parameter(Mandatory)] [string]$Destination
)
$ErrorActionPreference = 'Stop'
$bundlePath = (Resolve-Path -LiteralPath $Bundle).Path
$destinationPath = [IO.Path]::GetFullPath($Destination)
if (Test-Path -LiteralPath $destinationPath) { throw 'Choose a new destination.' }
$bundleDigest = (Get-FileHash -LiteralPath $bundlePath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($bundleDigest -ne '74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3') { throw 'Source differs.' }
$instrument = Join-Path $PSScriptRoot 'capture.py'
$python = (Get-Command python -CommandType Application | Select-Object -First 1).Source
$env:PYTHONHASHSEED = '0'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$instance = 'RAPL_Package0_PKG'
$jouleCounter = [Diagnostics.PerformanceCounter]::new('Energy Meter','Energy',$instance,$true)
$timeCounter = [Diagnostics.PerformanceCounter]::new('Energy Meter','Time',$instance,$true)

function Get-MeterSample {
    # Bracket the energy read with both monotonic meter time and host clock.
    $ticks = [Diagnostics.Stopwatch]::GetTimestamp()
    $ms = $timeCounter.NextSample().RawValue
    [ordered]@{
        stopwatch_before = $ticks
        meter_ms_before = $ms
        energy_pwh = $jouleCounter.NextSample().RawValue
        meter_ms_after = $timeCounter.NextSample().RawValue
        stopwatch_after = [Diagnostics.Stopwatch]::GetTimestamp()
    }
}

$readings = @()
$scratch = [IO.Directory]::CreateTempSubdirectory('eic-energy-')
try {
    if ($jouleCounter.CounterHelp -notmatch 'picowatt-hours' -or $timeCounter.CounterHelp -notmatch 'milliseconds') {
        throw 'Unverified counter units.'
    }
    foreach ($i in 1..30) {
        $domain = 'D{0:D2}' -f $i
        $expected = Join-Path $PSScriptRoot "readings/$domain.json"
        $out = Join-Path $scratch.FullName "$domain.json"
        $idleStart = Get-MeterSample
        Start-Sleep -Milliseconds 600
        $start = Get-MeterSample
        & $python -B $instrument domain $bundlePath $domain $out
        $exitCode = $LASTEXITCODE
        $end = Get-MeterSample
        if ($exitCode -ne 0) { throw "$domain failed replay." }
        $sha = (Get-FileHash -LiteralPath $out).Hash.ToLowerInvariant()
        if ($sha -ne (Get-FileHash -LiteralPath $expected).Hash.ToLowerInvariant()) { throw "$domain numerical replay differs." }
        if ($end.energy_pwh -le $start.energy_pwh -or $end.meter_ms_after -le $start.meter_ms_before) { throw 'Counter did not advance.' }
        $readings += [ordered]@{domain=$domain; reading_sha256=$sha; preceding_background=$idleStart; start=$start; end=$end}
        Remove-Item -LiteralPath $out
        Write-Host "$domain package counter recorded"
    }
    $receipt = [ordered]@{
        bundle_sha256=$bundleDigest; meter='Energy Meter'; instance=$instance
        energy_description=$jouleCounter.CounterHelp; time_description=$timeCounter.CounterHelp
        stopwatch_ticks_per_second=[Diagnostics.Stopwatch]::Frequency
        source_runner_sha256=(Get-FileHash -LiteralPath $instrument).Hash.ToLowerInvariant()
        source_meters_sha256=(Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'meters.py')).Hash.ToLowerInvariant()
        sampling_script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant()
        scope='Entire processor package during each original reference/probe pair, including process setup, staging, and concurrent host work. The preceding background sample is descriptive. Per-process electricity, wall-plug draw, cooling and deployed site electricity are unmeasured.'
        readings=$readings
    }
    [IO.File]::WriteAllText($destinationPath, ($receipt | ConvertTo-Json -Depth 7) + [Environment]::NewLine)
} finally {
    $jouleCounter.Dispose()
    $timeCounter.Dispose()
    if ((Get-ChildItem -LiteralPath $scratch.FullName | Measure-Object).Count -eq 0) { $scratch.Delete() }
}
