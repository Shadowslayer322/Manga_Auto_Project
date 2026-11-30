param(
    [Parameter(Mandatory, Position = 0)]
    [string[]] $Capitulos,

    [Parameter(Position = 1)]
    [ValidateSet('preparar', 'validar', 'ejecutar', 'cola-continua')]
    [string] $Modo = 'cola-continua',

    [int] $TamanoLote = 6,

    [int] $SegundosSondeo = 5
)

$ErrorActionPreference = 'Stop'
if (-not $env:PHOTOSHOP_EXE) {
    $ps2025 = 'C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe'
    if (Test-Path -LiteralPath $ps2025 -PathType Leaf) {
        $env:PHOTOSHOP_EXE = $ps2025
    }
}
$raiz = $PSScriptRoot
$iniciador = Join-Path $raiz 'iniciar_mangaia.ps1'
$paralelo = Join-Path $raiz 'traduccion_typeo\scripts\paralelo.py'
$dirCapitulos = Join-Path $raiz 'capitulos'

$resueltos = New-Object System.Collections.Generic.List[string]
foreach ($patron in $Capitulos) {
    foreach ($token in ($patron -split ',')) {
        $limpio = $token.Trim()
        if (-not $limpio) { continue }
        if ($limpio.Contains('*') -or $limpio.Contains('?')) {
            $coincidencias = @(Get-ChildItem -Path $dirCapitulos -Directory -Filter $limpio | Sort-Object Name)
            if ($coincidencias.Count -eq 0) {
                throw "Ningún capítulo en capitulos\ coincide con el patrón '$limpio'."
            }
            foreach ($c in $coincidencias) {
                if (-not $resueltos.Contains($c.Name)) { [void]$resueltos.Add($c.Name) }
            }
        } else {
            $rutaCap = Join-Path $dirCapitulos $limpio
            if (-not (Test-Path -LiteralPath $rutaCap -PathType Container)) {
                throw "No existe la carpeta del capítulo: $rutaCap"
            }
            if (-not $resueltos.Contains($limpio)) { [void]$resueltos.Add($limpio) }
        }
    }
}

if ($resueltos.Count -eq 0) {
    throw 'Indica al menos un capítulo (ej. .\iniciar_lote_mangaia.ps1 nue-exorcist-169,nue-exorcist-170).'
}

function Invoke-EtapasPhotoshop([string] $Cap) {
    $carpeta = Join-Path $dirCapitulos $Cap
    $refLienzos = Join-Path $carpeta 'lienzos.json'
    if (-not (Test-Path -LiteralPath $refLienzos -PathType Leaf)) {
        & $iniciador $Cap 'lienzos'
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    & $iniciador $Cap 'limpieza'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $iniciador $Cap 'typeo'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ($Modo -eq 'preparar') {
    & python $paralelo 'preparar' @resueltos '--tamano-lote' $TamanoLote
    exit $LASTEXITCODE
}

if ($Modo -eq 'validar') {
    & python $paralelo 'validar' @resueltos '--verificar-mascaras'
    exit $LASTEXITCODE
}

if ($Modo -eq 'ejecutar') {
    Write-Host "Validando entradas editoriales de $($resueltos.Count) capítulo(s)..."
    & python $paralelo 'validar' @resueltos
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    foreach ($cap in $resueltos) {
        Write-Host "=== Procesando en Photoshop: $cap ==="
        Invoke-EtapasPhotoshop $cap
    }
    exit 0
}

# Modo cola-continua:
# - Prepara propuestas pendientes en paralelo para todos los capítulos.
# - Si es 1 solo capítulo y aún faltan entradas, arranca modo 'completo' (--en-vivo) página por página.
# - Si son varios capítulos, espera a que cada capítulo valide completo y lanza Photoshop enseguida
#   mientras el agente prepara los capítulos siguientes en secuencia.
Write-Host "Preparando propuestas pendientes para: $($resueltos -join ', ')..."
& python $paralelo 'preparar' @resueltos '--tamano-lote' $TamanoLote
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($resueltos.Count -eq 1) {
    $unico = $resueltos[0]
    $planPath = Join-Path $dirCapitulos "$unico\encargos_chat\plan_paralelo.json"
    $planObj = Get-Content -LiteralPath $planPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($planObj.pendientes_totales.Count -eq 0) {
        & python $paralelo 'validar' $unico
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        Invoke-EtapasPhotoshop $unico
    } else {
        Write-Host "Iniciando modo en vivo para $unico ($($planObj.pendientes_totales.Count) páginas pendientes)..."
        & $iniciador $unico 'completo'
        exit $LASTEXITCODE
    }
    exit 0
}

foreach ($cap in $resueltos) {
    Write-Host "Esperando entradas editoriales validadas para $cap (Ctrl+C para cancelar)..."
    while ($true) {
        $null = & python $paralelo 'validar' $cap 2>$null
        if ($LASTEXITCODE -eq 0) {
            break
        }
        Start-Sleep -Seconds $SegundosSondeo
    }
    Write-Host "=== Entradas listas para $cap. Lanzando limpieza y typeo en Photoshop ==="
    Invoke-EtapasPhotoshop $cap
}
