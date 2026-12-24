# Lanzador de Buu's Fury (recompilacion nativa)
# Doble clic en "Jugar Buu's Fury.bat" para usar este menu.
param([switch]$SelfTest)

[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
$root  = Split-Path -Parent $MyInvocation.MyCommand.Path
$exe   = Join-Path $root 'DragonBallZBuusFuryRecomp.exe'
$panorama = Join-Path $root 'DragonBallZBuusFuryRecomp-Panorama.exe'
if (Test-Path -LiteralPath $panorama -PathType Leaf) { $exe = $panorama }
$bios  = Join-Path $root 'recomp-src\gbarecomp\bios\gba_bios.bin'
if (Test-Path -LiteralPath (Join-Path $root 'gba_bios.bin')) { $bios = Join-Path $root 'gba_bios.bin' }
$state = Join-Path $root 'mods\state.toml'
$backups = Join-Path $root '_backup_artifacts'

# Huellas conocidas (recomp-src\baserom.md y game.toml). No se distribuye ninguna ROM.
$biosSha1  = '300c20df6731a33952ded8c436f7f186d25d3492'
$saveBytes = 8192

# Las tres versiones aceptadas (mismas cabeceras de juego). El lanzador usa la que
# el jugador tenga; si hay varias, la que tenga una partida empezada (guardado con datos).
$romVariants = @(
    [pscustomobject]@{
        label = "Espanol (traduccion)"
        path  = (Join-Path $root "Dragon Ball Z - Buu's Fury (Spanish).gba")
        sha1  = @('ee667f656f6c3a128b9d59c657b3686e58b23eb5')
    },
    [pscustomobject]@{
        label = "USA (original)"
        path  = (Join-Path $root "Dragon Ball Z - Buu's Fury (USA).gba")
        sha1  = @('f1c4b07554d2a3b1ad2f325307051e775ce68087',
                  'e65738e9d67688309f09811a54f495523ec9aada')
    }
)

function Get-Sha1([string]$path) {
    return (Get-FileHash -LiteralPath $path -Algorithm SHA1).Hash.ToLower()
}

# Admitir nombres personalizados solo tras comprobar la identidad.
foreach ($file in (Get-ChildItem -LiteralPath $root -Filter '*.gba' -File | Sort-Object Name)) {
    $hash = Get-Sha1 $file.FullName
    foreach ($v in $romVariants) {
        if ($v.sha1 -contains $hash -and (-not (Test-Path -LiteralPath $v.path) -or
            $v.sha1 -notcontains (Get-Sha1 $v.path))) { $v.path = $file.FullName }
    }
}

function Get-SaveProgress([string]$path) {
    if (-not (Test-Path -LiteralPath $path)) { return -1 }
    $b = [IO.File]::ReadAllBytes($path)
    $n = 0
    foreach ($x in $b) { if ($x -ne 0xFF) { $n++ } }
    return $n
}

function Select-RomVariant {
    $present = @($romVariants | Where-Object { (Test-Path -LiteralPath $_.path) -and $_.sha1 -contains (Get-Sha1 $_.path) })
    if ($present.Count -eq 0) { return $null }
    if ($present.Count -gt 1 -and -not $SelfTest) {
        Write-Host '  1) Espanol    2) USA    ENTER) Usar el guardado detectado'
        $pick = Read-Host '  Version'
        if ($pick -in @('1','2')) { return $present[([int]$pick - 1)] }
    }
    $best = $present[0]
    $bestP = [long]::MinValue
    foreach ($v in $present) {
        $p = Get-SaveProgress ([IO.Path]::ChangeExtension($v.path, '.sav'))
        if ($p -gt $bestP) { $bestP = $p; $best = $v }
    }
    return $best
}

function New-BackupPath([string]$path) {
    $dir = Join-Path $backups (Get-Date -Format 'yyyy-MM-dd')
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    $dest = Join-Path $dir ((Split-Path -Leaf $path) + '.' + (Get-Date -Format 'HHmmssfffffff') + '.bak')
    return $dest
}

function Backup-Dated([string]$path) {
    $dest = New-BackupPath $path
    [IO.File]::Copy($path, $dest, $false)
    return $dest
}

function Get-ViewConfig {
    if (Test-Path -LiteralPath $state) { $text = [IO.File]::ReadAllText($state) }
    else { $text = "format_version = 1" + [Environment]::NewLine }
    $id = 'dragon-ball-z-buus-fury.enhancement.adaptive-view'
    $folder = Join-Path $root "mods\packages\$id"
    $package = Get-ChildItem -LiteralPath $folder -Directory |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'manifest.toml') } |
        Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1
    if (-not $package) { throw 'Falta el paquete de pantalla ancha.' }
    $manifest = [IO.File]::ReadAllText((Join-Path $package.FullName 'manifest.toml'))
    $ver = [regex]::Match($manifest,'(?m)^version\s*=\s*"([^"]+)"').Groups[1].Value
    if ($ver -ne $package.Name) { throw 'Version incorrecta del paquete panoramico.' }
    $default = if ($manifest -match '(?m)^default_enabled\s*=\s*true') { 'true' } else { 'false' }
    $nl = [Environment]::NewLine
    if ($text -notmatch '(?m)^[ \t]*id[ \t]*=[ \t]*"adaptive-view"') {
        if ($text -notmatch ('(?m)^[ \t]*id[ \t]*=[ \t]*"' + [regex]::Escape($id) + '"')) {
            $text += $nl + '[[package]]' + $nl + 'id = "' + $id + '"' + $nl + 'version = "' + $ver + '"' + $nl
        }
        $text += $nl + '[[feature]]' + $nl + 'package_id = "' + $id + '"' + $nl + 'id = "adaptive-view"' + $nl
    }
    $flag = Get-ViewFlag $text -AllowDefault
    if ($flag.Value -eq '') {
        $text = $text.Insert($flag.Index, $nl + 'enabled = ' + $default + $nl)
    }
    return $text
}

function Confirm-Recovery([string]$romPath, [string]$choice) {
    $marker = [IO.Path]::ChangeExtension($romPath, '.suspend.pending')
    $snapshot = [IO.Path]::ChangeExtension($romPath, '.suspend.state')
    if (-not ((Test-Path -LiteralPath $marker) -and (Test-Path -LiteralPath $snapshot))) { return $true }
    $stamp = (Get-Item -LiteralPath $snapshot).LastWriteTime
    Write-Host "  Recuperacion de $romLabel ($stamp). El motor comprobara la compatibilidad."
    if (-not $choice) { $choice = Read-Host '  R para intentar recuperar, I para iniciar normalmente, ENTER para cancelar' }
    if ($choice -notin @('R','I')) { return $false }
    foreach ($path in @($snapshot, $marker, [IO.Path]::ChangeExtension($romPath, '.sav'))) {
        if (Test-Path -LiteralPath $path) {
            $copy = Backup-Dated $path
            if ((Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath $path).Hash) {
                throw 'No se pudo verificar el respaldo.'
            }
        }
    }
    if ($choice -eq 'I') {
        [IO.File]::Move($marker, "$marker.$([guid]::NewGuid().ToString('N')).ignored")
    }
    return $true
}

function Get-ViewFlag([string]$text, [switch]$AllowDefault) {
    $blocks = [regex]::Matches($text, '(?ms)^[ \t]*\[\[feature\]\][^\n]*\n.*?(?=^[ \t]*\[|\z)')
    $view = @($blocks | Where-Object {
        $_.Value -match '(?m)^[ \t]*package_id\s*=\s*"dragon-ball-z-buus-fury\.enhancement\.adaptive-view"\s*(?:#.*)?$' -and
        $_.Value -match '(?m)^[ \t]*id\s*=\s*"adaptive-view"\s*(?:#.*)?$'
    })
    if ($view.Count -ne 1) { throw 'Falta la opcion adaptive-view o esta duplicada. Se conserva el archivo.' }
    $flags = [regex]::Matches($view[0].Value, '(?m)^[ \t]*enabled[ \t]*=[ \t]*(true|false)[ \t]*(?:#.*)?\r?$')
    if ($AllowDefault -and $flags.Count -eq 0 -and $view[0].Value -notmatch '(?m)^\s*enabled\s*=') {
        return [pscustomobject]@{ Index = $view[0].Index + $view[0].Length; Value = '' }
    }
    if ($flags.Count -ne 1) { throw 'Valor de pantalla ambiguo. Se conserva el archivo.' }
    $flag = $flags[0].Groups[1]
    return [pscustomobject]@{ Index = $view[0].Index + $flag.Index; Value = $flag.Value }
}

function Set-Widescreen([bool]$on) {
    $original = if (Test-Path -LiteralPath $state) { [IO.File]::ReadAllText($state) } else { $null }
    $text = Get-ViewConfig
    $flag = Get-ViewFlag $text
    $value = $on.ToString().ToLowerInvariant()
    $new = $text.Remove($flag.Index, $flag.Value.Length).Insert($flag.Index, $value)
    if ($new -ceq $original) { return }
    $tmp = "$state.$([guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.File]::WriteAllText($tmp, $new, [Text.UTF8Encoding]::new($false))
        if ($null -eq $original) { [IO.File]::Move($tmp,$state) }
        else {
            if ([IO.File]::ReadAllText($state) -cne $original) { throw 'Otro proceso cambio la configuracion.' }
            [IO.File]::Replace($tmp, $state, (New-BackupPath $state))
        }
    } finally {
        if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
    }
}

function Assert-Files {
    $missing = @()
    if (-not (Test-Path $exe))  { $missing += 'DragonBallZBuusFuryRecomp.exe' }
    if (-not $variant)          { $missing += "Dragon Ball Z - Buu's Fury (Spanish).gba  o  (USA).gba" }
    if (-not (Test-Path $bios)) { $missing += 'recomp-src\gbarecomp\bios\gba_bios.bin' }
    if ($missing.Count -gt 0) {
        Write-Host ''
        Write-Host '  Faltan archivos necesarios:' -ForegroundColor Red
        foreach ($m in $missing) { Write-Host "   - $m" -ForegroundColor Red }
        Write-Host ''
        Read-Host 'Pulsa ENTER para salir'
        exit 1
    }
}

function Test-Integrity([switch]$Quiet) {
    $ok = $true
    if (-not $variant) { Write-Host '  ROM: no encontrada.' -ForegroundColor Red; return $false }
    $h = Get-Sha1 $rom
    if ($romSha1s -contains $h) {
        if (-not $Quiet) { Write-Host "  ROM: correcta ($romLabel)." -ForegroundColor Green }
    } else {
        $ok = $false
        Write-Host "  ROM: la huella NO coincide con una version aceptada ($romLabel)." -ForegroundColor Yellow
        Write-Host "   huella leida: $h" -ForegroundColor DarkGray
    }
    if (Test-Path $bios) {
        if ((Get-Sha1 $bios) -eq $biosSha1) {
            if (-not $Quiet) { Write-Host '  BIOS: correcta.' -ForegroundColor Green }
        } else {
            $ok = $false
            Write-Host '  BIOS: la huella no coincide con la esperada (puede fallar el arranque).' -ForegroundColor Yellow
        }
    } else {
        $ok = $false
        Write-Host '  BIOS: no encontrada.' -ForegroundColor Yellow
    }
    return $ok
}

function Import-Save([string]$SourcePath) {
    $src = $SourcePath
    if (-not $src) {
    Write-Host ''
    Write-Host "  Importar un guardado de emulador para la version $romLabel" -ForegroundColor Cyan
    Write-Host '  Arrastra el archivo .sav aqui o escribe su ruta y pulsa ENTER.' -ForegroundColor Gray
    $src = (Read-Host '  Ruta del .sav').Trim().Trim('"').Trim("'")
    }
    if (-not $src) { Write-Host '  Cancelado.' -ForegroundColor Yellow; return }
    if (-not (Test-Path -LiteralPath $src)) { Write-Host '  No encuentro ese archivo.' -ForegroundColor Red; return }
    $len = (Get-Item -LiteralPath $src).Length
    if ($len -ne $saveBytes) {
        Write-Host ("  Ese archivo pesa {0} bytes; un guardado de este juego pesa {1}." -f $len, $saveBytes) -ForegroundColor Yellow
        Write-Host '  Se conserva la partida actual.' -ForegroundColor Yellow; return
    }
    if (Test-Path -LiteralPath $save) {
        $bk = New-BackupPath $save
        Write-Host "  Copia de seguridad del guardado actual: $bk" -ForegroundColor DarkGray
    }
    $tmp = "$save.$([guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.File]::Copy($src, $tmp, $false)
        if ((Get-Item -LiteralPath $tmp).Length -ne $saveBytes -or
            (Get-FileHash -LiteralPath $tmp).Hash -ne (Get-FileHash -LiteralPath $src).Hash) { throw 'Copia no verificada' }
        if (Test-Path -LiteralPath $save) {
            [IO.File]::Replace($tmp, $save, $bk)
        } else { [IO.File]::Move($tmp, $save) }
    } finally {
        if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
    }
    Write-Host '  Guardado importado. Al abrir el juego, cargalo desde su menu (Partida).' -ForegroundColor Green
}

function Set-GameplayShortcuts([bool]$Faithful) {
    $env:GBARECOMP_BF_SHORTCUTS = $(if ($Faithful) { '0' } else { '1' })
}

function Start-Game([switch]$Extras, [switch]$Faithful) {
    Set-GameplayShortcuts $Faithful
    # Extras opt-in (off in the standard profiles): West City waypoint marker,
    # smoothed audio and the new widescreen title art. Set explicitly so each
    # profile is deterministic.
    $env:GBARECOMP_BF_WAYPOINTS = $(if ($Extras) { '1' } else { '0' })
    $env:GBARECOMP_BF_TITLE_ART = $(if ($Extras) { '1' } else { '0' })
    $env:GBARECOMP_AUDIO_SMOOTH = $(if ($Extras) { '1' } else { '0' })
    $argstr = '--bios "' + $bios + '" --rom "' + $rom + '"'
    Start-Process -FilePath $exe -WorkingDirectory $root -ArgumentList $argstr | Out-Null
}

function Read-GameSection([string]$file, [string]$section, $defaults) {
    $path = Join-Path $root $file
    if (Test-Path -LiteralPath $path) {
        $active = $false
        foreach ($line in [IO.File]::ReadAllLines($path)) {
            if ($line -match '^\s*\[([^\]]+)\]') { $active = $Matches[1] -eq $section }
            elseif ($active -and $line -match '^\s*(\w+)\s*=\s*([^#;]+)') {
                if ($defaults.Contains($Matches[1])) { $defaults[$Matches[1]] = $Matches[2].Trim() }
            }
        }
    }
    return $defaults
}

function Show-Controls {
    $keys = Read-GameSection 'keybinds.ini' 'player1' ([ordered]@{
        a='X'; b='Z'; start='Return'; select='Right Shift'; l='C'; r='V'
        up='Up'; down='Down'; left='Left'; right='Right'
    })
    $pad = Read-GameSection 'input.ini' 'mapping' @{
        a='a'; b='b'; start='start'; select='back'; l='leftshoulder'; r='rightshoulder'
        up='dpup'; down='dpdown'; left='dpleft'; right='dpright'
    }
    $assist = Read-GameSection 'config.ini' 'Launcher' @{
        assist_tools='1'; assist_rewind_key='30'; assist_fast_key='31'
        assist_rewind_pad='109'; assist_fast_pad='111'
    }
    if ($assist.assist_tools -ne '0') {
        $codes = @{ '0'='None'; '40'='Return'; '44'='Space'; '229'='Right Shift' }
        foreach ($i in 0..25) { $codes[[string](4+$i)] = [string][char](65+$i) }
        foreach ($i in 0..9) { $codes[[string](30+$i)] = [string](($i+1)%10) }
        $buttons = @('None','a','b','x','y','back','guide','start','leftstick','rightstick','leftshoulder','rightshoulder','dpup','dpdown','dpleft','dpright')
        foreach ($action in 'rewind','fast') {
            $code = $assist["assist_${action}_key"]
            $button = [int]$assist["assist_${action}_pad"]
            $keys[$action] = if ($codes.ContainsKey($code)) { $codes[$code] } else { "SDL $code" }
            $pad[$action] = if ($button -eq 109) { 'LT' } elseif ($button -eq 111) { 'RT' }
                elseif ($button -ge 0 -and $button -lt $buttons.Count) { $buttons[$button] } else { "SDL $button" }
        }
    }
    Write-Host '  GBA          Teclado           Mando general'
    $seen = @{}
    foreach ($action in $keys.Keys) {
        Write-Host ('  {0,-12} {1,-17} {2}' -f $action,$keys[$action],$pad[$action])
        foreach ($pair in @("teclado $($keys[$action])","mando $($pad[$action])")) {
            if ($pair -match ' None$') { continue }
            if ($seen.ContainsKey($pair)) { Write-Warning "$pair se comparte entre $($seen[$pair]) y $action." }
            $seen[$pair] = $action
        }
    }
    Write-Host '  Rewind = rebobinar. Fast = avance rapido. Un mando con perfil propio puede variar.'
    Write-Host '  Para reasignar, abre el ejecutable y entra en Controles.'
}

function Show-Tips {
    Write-Host ''
    Write-Host '  Dentro del juego:' -ForegroundColor DarkCyan
    Write-Host '   - START + SELECT abre el menu: cheats, guardado rapido, avance y rebobinado.' -ForegroundColor Gray
    Write-Host '   Solo en Mejorado y en la comparacion panoramica:' -ForegroundColor Cyan
    Write-Host '   - MANTEN SELECT pulsado para avanzar dialogos y cinemáticas solo.' -ForegroundColor Gray
    Write-Host '   - MANTEN L mientras caminas: turbo de movimiento (x1,5), sin tocar la velocidad del juego.' -ForegroundColor Gray
    Write-Host '   - MANTEN L+R y pulsa IZQUIERDA/DERECHA en menus o cinemáticas: cambia la música (53 pistas).' -ForegroundColor Gray
    Write-Host '   En todos los perfiles:' -ForegroundColor Cyan
    Write-Host '   - Consulta los controles del teclado y mando con la opcion 7.' -ForegroundColor Gray
    Write-Host '   - Shift+F1..F9: guardar estado; F1..F9: cargar estado.' -ForegroundColor Gray
    Write-Host '   - Usa el circulo de guardado y comprueba la confirmacion en pantalla.' -ForegroundColor Gray
}

# Version en uso: la que tenga partida empezada; si no, la primera presente.
$variant = Select-RomVariant
if ($variant) {
    $rom = $variant.path
    $romSha1s = $variant.sha1
    $romLabel = $variant.label
} else {
    $rom = Join-Path $root "Dragon Ball Z - Buu's Fury (USA).gba"
    $romSha1s = @()
    $romLabel = 'sin ROM'
}
$save = [IO.Path]::ChangeExtension($rom, '.sav')

if ($SelfTest) {
    Assert-Files
    Set-GameplayShortcuts $true
    if ($env:GBARECOMP_BF_SHORTCUTS -ne '0') { throw 'Atajos activos en Fiel' }
    Set-GameplayShortcuts $false
    if ($env:GBARECOMP_BF_SHORTCUTS -ne '1') { throw 'Faltan atajos en Mejorado' }
    Show-Controls
    if (-not (Test-Integrity -Quiet)) { throw 'Integridad incorrecta' }
    $testRoot = Join-Path ([IO.Path]::GetTempPath()) ('buu-profile-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $testRoot | Out-Null
    $backups = $testRoot
    $state = Join-Path $testRoot 'state.toml'
    Set-Widescreen $false
    if ((Get-ViewFlag (Get-ViewConfig)).Value -ne 'false') { throw 'Perfil inicial incorrecto' }
    $sample = @'
format_version = 1
[[package]]
id = "dragon-ball-z-buus-fury.enhancement.adaptive-view"
version = "1.0.4"
[[feature]]
package_id = "dragon-ball-z-buus-fury.cheats.progress"
id = "all-exhibits"
enabled = false
[[feature]]
package_id = "dragon-ball-z-buus-fury.enhancement.adaptive-view"
id = "adaptive-view"
enabled = false # view
[[feature]]
package_id = "gbarecomp.feature.gameplay-diagnostics"
id = "record-gameplay"
enabled = true
'@
    [IO.File]::WriteAllText($state, $sample)
    Set-Widescreen $true
    if ([IO.File]::ReadAllText($state) -cne $sample.Replace('false # view','true # view')) { throw 'Cambio ajeno al perfil' }
    Set-Widescreen $false
    if ([IO.File]::ReadAllText($state) -cne $sample) { throw 'No se pudo restaurar el perfil' }
    foreach ($bad in @($sample.Replace('adaptive-view','unknown'), ($sample + [Environment]::NewLine + $sample))) {
        $blocked = $false
        try { Get-ViewFlag $bad | Out-Null } catch { $blocked = $true }
        if (-not $blocked) { throw 'Se acepto una configuracion ambigua' }
    }
    # Exercise save replacement and both recovery choices only on synthetic data.
    $rom = Join-Path $testRoot 'fixture.gba'
    $save = [IO.Path]::ChangeExtension($rom, '.sav')
    $source = Join-Path $testRoot 'source.sav'
    $bytes = [byte[]]::new($saveBytes)
    [IO.File]::WriteAllBytes($save, $bytes)
    $savedLabel = $romLabel
    $romLabel = "TEST"
    $originalHash = (Get-FileHash -LiteralPath $save).Hash
    $bytes[0] = 23
    [IO.File]::WriteAllBytes($source, $bytes)
    Import-Save -SourcePath $source
    if ((Get-FileHash -LiteralPath $save).Hash -ne (Get-FileHash -LiteralPath $source).Hash) { throw 'Fallo de importacion' }
    $previous = Get-ChildItem -LiteralPath $testRoot -Recurse -Filter 'fixture.sav.*.bak' | Select-Object -First 1
    if ((Get-FileHash -LiteralPath $previous.FullName).Hash -ne $originalHash) { throw 'Fallo de respaldo' }
    [IO.File]::WriteAllText($source, 'short')
    Import-Save -SourcePath $source
    if ([IO.File]::ReadAllBytes($save)[0] -ne 23) { throw 'Se importo un archivo truncado' }
    $marker = Join-Path $testRoot 'fixture.suspend.pending'
    $snapshot = Join-Path $testRoot 'fixture.suspend.state'
    [IO.File]::WriteAllText($marker, 'pending')
    [IO.File]::WriteAllText($snapshot, 'snapshot')
    if ((Confirm-Recovery $rom 'cancel') -or -not (Test-Path -LiteralPath $marker)) { throw 'Fallo al cancelar' }
    if (-not (Confirm-Recovery $rom 'R') -or -not (Test-Path -LiteralPath $marker)) { throw 'Fallo al reanudar' }
    if (-not (Confirm-Recovery $rom 'I') -or (Test-Path -LiteralPath $marker)) { throw 'Fallo al ignorar' }
    if ([IO.File]::ReadAllText($snapshot) -ne 'snapshot') { throw 'Estado alterado' }
    foreach ($item in (Get-ChildItem -LiteralPath $testRoot -File -Recurse)) {
        if ($item.Name -like 'fixture.*' -or $item.Name -eq 'source.sav' -or
            $item.Name -eq 'state.toml' -or $item.Name -like 'state.toml.*.bak') { Remove-Item -LiteralPath $item.FullName }
    }
    foreach ($dir in (Get-ChildItem -LiteralPath $testRoot -Directory)) { [IO.Directory]::Delete($dir.FullName) }
    [IO.Directory]::Delete($testRoot)
    $romLabel = $savedLabel
    Write-Host "SELFTEST OK  version=$romLabel"
    exit 0
}

Assert-Files

$launch = $false
$extras = $false
$profile = ''

while (-not $launch) {
    $enabled = (Get-ViewFlag (Get-ViewConfig)).Value -eq 'true'

    Clear-Host
    Write-Host ''
    Write-Host '  ================================================' -ForegroundColor DarkYellow
    Write-Host "   DRAGON BALL Z: BUU'S FURY  -  Recompilacion" -ForegroundColor Yellow
    Write-Host '  ================================================' -ForegroundColor DarkYellow
    Write-Host ''
    Write-Host "  Version del juego: $romLabel" -ForegroundColor Cyan
    Write-Host ('  Perfil actual: ' + $(if ($enabled) { 'MEJORADO (pantalla ancha)' } else { 'FIEL (240 px, como el cartucho)' })) -ForegroundColor Cyan
    Write-Host ''
    Write-Host '  1) Jugar MEJORADO (pantalla ancha + mejoras, recomendado)' -ForegroundColor White
    Write-Host '  2) Jugar FIEL (240 px, como el cartucho)' -ForegroundColor White
    Write-Host '  3) Jugar MEJORADO + extras (portada ancha dibujada, marcador en West City y sonido suavizado)' -ForegroundColor White
    Write-Host '  4) Importar un guardado de emulador (.sav)' -ForegroundColor White
    Write-Host '  5) Comprobar los archivos del juego (ROM y BIOS)' -ForegroundColor White
    Write-Host '  6) Salir' -ForegroundColor White
    Write-Host '  7) Ver controles y avisos de botones repetidos' -ForegroundColor White
    Write-Host ''
    Show-Tips
    Write-Host ''
    Write-Host '  8) Comparar pantalla ancha sin ampliar el paisaje' -ForegroundColor White
    $op = (Read-Host '  Elige una opcion (1-8)').Trim()

    switch ($op) {
        '1' { Set-Widescreen $true;  $launch = $true; $extras = $false; $profile = 'pantalla ancha' }
        '2' { Set-Widescreen $false; $launch = $true; $extras = $false; $profile = 'pantalla clasica' }
        '3' { Set-Widescreen $true;  $launch = $true; $extras = $true;  $profile = 'con extras (portada ancha + marcador West City + sonido suavizado)' }
        '4' { Import-Save; Read-Host '  Pulsa ENTER para volver al menu' | Out-Null }
        '5' { Write-Host ''; Test-Integrity | Out-Null; Read-Host '  Pulsa ENTER para volver al menu' | Out-Null }
        '6' { exit 0 }
        '8' { Set-Widescreen $true; $env:GBARECOMP_BF_SCENERY = '0'; $launch = $true; $extras = $false; $profile = 'pantalla ancha sin ampliar el paisaje' }
        '7' { Show-Controls; Read-Host '  Pulsa ENTER para volver al menu' | Out-Null }
        default { }
    }
}

if (-not (Test-Integrity -Quiet)) {
    Write-Host ''
    Write-Host '  Aviso: comprueba la ROM y la BIOS antes de iniciar.' -ForegroundColor Yellow
    exit 1
}

Write-Host ''
if (-not (Confirm-Recovery $rom)) { exit 0 }
Write-Host "  Abriendo el juego en $profile..." -ForegroundColor Green
Start-Game -Extras:$extras -Faithful:($op -eq '2')
