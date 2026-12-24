<#
Compare native 240x160 with a wider capture at the same frame.
Run on a disposable build with no other game instance. The original mod
state is restored byte for byte. Only use -MovedHud for a scene where
the status panel moves to the left edge. Compare a reviewed full frame
separately with check_release.py --frames NATIVE WIDE --reference EXPECTED.
#>
param(
    [Parameter(Mandatory = $true)][string]$StateDir,
    [string]$Rom = '',
    [string]$Bios = '',
    [string]$BuildDir = '',
    [string]$Exe = '',
    [int]$Frames = 90,
    [ValidateSet(240)][int]$NativeWidth = 240,
    [ValidateRange(241,480)][int]$WideWidth = 480,
    [ValidateRange(0.0, 100.0)][double]$MaxDiffPercent = 0,
    [ValidateRange(0,255)][int]$PixelThreshold = 0,
    [switch]$MovedHud
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

if (-not $Exe) {
    $dir = if ($BuildDir) { (Resolve-Path $BuildDir).Path } else { Join-Path $root 'build' }
    $Exe = Join-Path $dir 'DragonBallZBuusFuryRecomp.exe'
}
if (-not (Test-Path -LiteralPath $Exe)) { throw "Missing executable: $Exe" }

# ROM/BIOS live beside the executable or one level above the build tree.
$searchDirs = @(
    (Split-Path -Parent $Exe),
    $root,
    (Split-Path -Parent $root)
) | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -Unique

if (-not $Bios) {
    $Bios = ($searchDirs | ForEach-Object { Join-Path $_ 'gba_bios.bin' } |
        Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1)
}
if (-not $Bios -or -not (Test-Path -LiteralPath $Bios)) {
    throw "Missing GBA BIOS. Place gba_bios.bin beside the exe or pass -Bios <path>."
}

# A save state is bound to the exact ROM it was captured against (the runtime
# verifies the ROM SHA-1 on load), so collect every dump we can find and let the
# state pick the one that loads. -Rom pins a single dump.
$preferredNames = @(
    'Dragon Ball Z - Buu''s Fury (USA).gba',
    'Dragon Ball Z - Buu''s Fury (U) [!].gba',
    'Dragon Ball Z - Buu''s Fury (Spanish).gba'
)
$romCandidates = @()
if ($Rom) {
    if (-not (Test-Path -LiteralPath $Rom)) { throw "ROM not found: $Rom" }
    $romCandidates = @((Resolve-Path -LiteralPath $Rom).Path)
} else {
    foreach ($dir in $searchDirs) {
        foreach ($name in $preferredNames) {
            $candidate = Join-Path $dir $name
            if (Test-Path -LiteralPath $candidate) { $romCandidates += $candidate }
        }
    }
    $found = @($searchDirs | ForEach-Object {
            Get-ChildItem -LiteralPath $_ -Filter '*.gba' -File -ErrorAction SilentlyContinue |
                Select-Object -ExpandProperty FullName
        })
    $romCandidates += ($found | Where-Object { $romCandidates -notcontains $_ })
}
$romCandidates = @($romCandidates | Select-Object -Unique)
if ($romCandidates.Count -eq 0) {
    throw "No ROM found. Pass -Rom <path to your legally obtained .gba>."
}

$stateRoot = (Resolve-Path -LiteralPath $StateDir).Path
$states = @(Get-ChildItem -LiteralPath $stateRoot -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match '\.state[0-9]*$' } |
    Sort-Object FullName)
if ($states.Count -eq 0) { throw "No .state files under $stateRoot." }

# Select only adaptive-view. Another mod may have a higher version.
$exeDir = Split-Path -Parent $Exe
$modsDir = Join-Path $exeDir 'mods'
$modStatePath = Join-Path $modsDir 'state.toml'
$modStateBackup = $null
$modEnabled = $false
$packagesDir = Join-Path $modsDir 'packages'
if (Test-Path -LiteralPath $packagesDir) {
    $manifests = @(Get-ChildItem -LiteralPath $packagesDir -Recurse -File -Filter 'manifest.toml')
    # Prefer the highest package version (stale build copies can linger).
    $manifest = $manifests |
        Where-Object { $_.Directory.Parent.Name -eq 'dragon-ball-z-buus-fury.enhancement.adaptive-view' } |
        Sort-Object -Property {
            [version](Split-Path -Leaf (Split-Path -Parent $_.FullName))
        } -Descending | Select-Object -First 1
    if ($manifest) {
        $text = Get-Content -LiteralPath $manifest.FullName -Raw
        $pkgId = [regex]::Match($text, '(?m)^\s*id\s*=\s*"([^"]+)"').Groups[1].Value
        $pkgVer = [regex]::Match($text, '(?m)^\s*version\s*=\s*"([^"]+)"').Groups[1].Value
        $featIds = [regex]::Matches($text, '(?s)\[\[feature\]\](.*?)(?=\n\[\[|\Z)') |
            ForEach-Object {
                [regex]::Match($_.Groups[1].Value, '(?m)^\s*id\s*=\s*"([^"]+)"').Groups[1].Value
            }
        if ($pkgId -eq 'dragon-ball-z-buus-fury.enhancement.adaptive-view' -and
            $pkgVer -eq $manifest.Directory.Name -and $featIds -contains 'adaptive-view') {
            $featIds = @('adaptive-view')
            if (Test-Path -LiteralPath $modStatePath) {
                $modStateBackup = [IO.File]::ReadAllBytes($modStatePath)
            }
            $sb = [System.Text.StringBuilder]::new()
            [void]$sb.AppendLine('format_version = 1')
            [void]$sb.AppendLine('')
            [void]$sb.AppendLine('[[package]]')
            [void]$sb.AppendLine("id = `"$pkgId`"")
            [void]$sb.AppendLine("version = `"$pkgVer`"")
            foreach ($fid in $featIds) {
                [void]$sb.AppendLine('')
                [void]$sb.AppendLine('[[feature]]')
                [void]$sb.AppendLine("package_id = `"$pkgId`"")
                [void]$sb.AppendLine("id = `"$fid`"")
                [void]$sb.AppendLine('enabled = true')
            }
            New-Item -ItemType Directory -Force -Path $modsDir | Out-Null
            $modTemplate = $sb.ToString()
            $modEnabled = $true
            Write-Host "Selected mod package $pkgId $pkgVer ($($featIds -join ', ')) for the check."
        }
    }
}

if (-not $modEnabled) { throw 'No valid adaptive-view manifest found.' }
$scratch = Join-Path ([System.IO.Path]::GetTempPath()) ('buus_fury_regression_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $scratch | Out-Null

function Invoke-Frame([string]$state, [int]$width, [string]$pngOut, [string]$rom) {
    $setting = if ($width -eq 240) { 'false' } else { 'true' }
    [IO.File]::WriteAllText($modStatePath, $modTemplate.Replace('enabled = true', "enabled = $setting"))
    $save = Join-Path $scratch ([guid]::NewGuid().ToString('N') + '.sav')
    $romCopy = Join-Path $scratch 'test.gba'
    [IO.File]::Copy($rom, $romCopy, $true)
    # The runtime logs to stderr; merging it with 2>&1 under a global
    # ErrorActionPreference=Stop turns each log line into a terminating error,
    # so relax it around the native call.
    $previous = $ErrorActionPreference
    $savedEnv = @{}
    $overrides = @{SDL_JOYSTICK_HIDAPI='0'; SDL_XINPUT_ENABLED='0'; SDL_JOYSTICK_RAWINPUT='0';
                   SDL_DIRECTINPUT_ENABLED='0'; SDL_AUDIODRIVER='dummy'}
    $ErrorActionPreference = 'Continue'
    try {
        foreach ($name in $overrides.Keys) {
            $savedEnv[$name] = [Environment]::GetEnvironmentVariable($name)
            [Environment]::SetEnvironmentVariable($name,$overrides[$name])
        }

        # GPU-only engines (Dec 2026) render pictures only through the GPU
        # presenter, so use its unattended capture (a never-shown window):
        # load the state, capture presented frame $Frames, exit.
        $capDir = Join-Path $scratch ("cap_$width")
        Remove-Item -LiteralPath $capDir -Recurse -Force -ErrorAction SilentlyContinue
        $out = & $Exe --bios $Bios --rom $romCopy --save-path $save `
            --view-width $width --volume 0 --load-state $state `
            --capture-out $capDir --capture-size "${width}x160" `
            --capture-from $Frames --capture-to $Frames `
            --exit-at-frame ($Frames + 2) 2>&1
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previous
        foreach ($name in $savedEnv.Keys) { [Environment]::SetEnvironmentVariable($name,$savedEnv[$name]) }
    }
    if ($code -eq 0 -and -not ($out -match 'savestate_loaded ')) { throw "State was not loaded" }
    if ($code -ne 0) {
        $tail = (@($out | Select-Object -Last 3) -join ' | ')
        throw "runtime exited $code ($tail)"
    }
    $shot = Join-Path $capDir ('frame_{0:D6}.png' -f $Frames)
    if (-not (Test-Path -LiteralPath $shot)) { throw "no frame was captured" }
    Move-Item -LiteralPath $shot -Destination $pngOut -Force
}

function Compare-Strip([string]$widePng, [string]$nativePng) {
    $wide = [System.Drawing.Bitmap]::FromFile($widePng)
    $native = [System.Drawing.Bitmap]::FromFile($nativePng)
    try {
        if ($native.Width -ne 240 -or $native.Height -ne 160 -or
            $wide.Width -ne $WideWidth -or $wide.Height -ne 160) { throw "Unexpected frame dimensions" }
        $height = 160
        $offsetX = [int](($wide.Width - $native.Width) / 2)
        if ($wide.Width -le $native.Width) {
            throw "wide frame ($($wide.Width)) did not widen past native ($($native.Width)): the adaptive-view mod is disabled or not expanding"
        }
        $diff = 0
        $compared = 0
        for ($y = 0; $y -lt $height; $y++) {
            for ($x = 0; $x -lt $native.Width; $x++) {
                # Skip the status group's native rect: the mod deliberately
                # relocates it to the physical left edge in expanded views
                # (see header). Its world pixels must still match.
                if ($MovedHud -and $x -lt 96 -and $y -lt 32) { continue }
                $compared++
                $a = $wide.GetPixel($offsetX + $x, $y)
                $b = $native.GetPixel($x, $y)
                $d = [Math]::Max(
                    [Math]::Abs($a.R - $b.R),
                    [Math]::Max([Math]::Abs($a.G - $b.G), [Math]::Abs($a.B - $b.B)))
                if ($d -gt $PixelThreshold) { $diff++ }
            }
        }
        return ($diff / ([double]$compared) * 100.0)
    } finally {
        $wide.Dispose()
        $native.Dispose()
    }
}

$failures = 0
$results = @()
try {
    foreach ($state in $states) {
        $label = $state.FullName.Substring($stateRoot.Length).TrimStart('\', '/')
        $widePng = Join-Path $scratch 'wide.png'
        $nativePng = Join-Path $scratch 'native.png'
        $pct = [double]::NaN
        $usedRom = $null
        $lastError = $null
        foreach ($rom in $romCandidates) {
            try {
                Invoke-Frame $state.FullName $WideWidth $widePng $rom
                Invoke-Frame $state.FullName $NativeWidth $nativePng $rom
                $pct = Compare-Strip $widePng $nativePng
                $usedRom = $rom
                break
            } catch {
                $lastError = "$_"
            }
        }
        if (-not $usedRom) {
            $failures++
            $results += [pscustomobject]@{ State = $label; DiffPercent = [double]::NaN; Status = "FAIL ($lastError)" }
            continue
        }
        $ok = $pct -le $MaxDiffPercent
        if (-not $ok) { $failures++ }
        $results += [pscustomobject]@{ State = $label; DiffPercent = $pct; Status = ($(if ($ok) { 'PASS' } else { 'FAIL' })) }
    }
} finally {
    if ($modEnabled) {
        if ($null -ne $modStateBackup) {
            [IO.File]::WriteAllBytes($modStatePath, $modStateBackup)
        } else {
            Remove-Item -LiteralPath $modStatePath -Force -ErrorAction SilentlyContinue
        }
    }
    Remove-Item -LiteralPath $scratch -Recurse -Force -ErrorAction SilentlyContinue
}

$results | Sort-Object -Property DiffPercent -Descending | ForEach-Object {
    $pct = if ([double]::IsNaN($_.DiffPercent)) { '       -' } else { '{0,8:F4}' -f $_.DiffPercent }
    Write-Host ("{0}%  {1,-5}  {2}" -f $pct, $_.Status, $_.State)
}

$passed = $results.Count - $failures
Write-Host "$passed / $($results.Count) states within tolerance ($MaxDiffPercent%)."
if ($failures -gt 0) {
    Write-Error "$failures state(s) diverged beyond tolerance."
    exit 1
}
Write-Host 'Center PASS. Check margins separately with check_release.py --frames and --reference.'
