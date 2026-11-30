param(
    [ValidateSet(
        'isekai-walking-091',
        'isekai-walking-092',
        'isekai-walking-093',
        'isekai-walking-094',
        'isekai-walking-095',
        'isekai-walking-096',
        'isekai-walking-097',
        'isekai-walking-098'
    )]
    [string[]] $Capitulos = @(
        'isekai-walking-091',
        'isekai-walking-092',
        'isekai-walking-093',
        'isekai-walking-094',
        'isekai-walking-095',
        'isekai-walking-096',
        'isekai-walking-097',
        'isekai-walking-098'
    ),
    [ValidateSet('ejecutar', 'limpieza', 'typeo')]
    [string] $Etapa = 'ejecutar',
    [switch] $CerrarGuardados
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$iniciador = Join-Path $raiz 'iniciar_mangaia.ps1'

if (-not $env:PHOTOSHOP_EXE) {
    $ps2025 = 'C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe'
    if (Test-Path $ps2025) {
        $env:PHOTOSHOP_EXE = $ps2025
    }
}

$modo = if ($Etapa -eq 'ejecutar') { 'preparado' } else { $Etapa }

foreach ($cap in $Capitulos) {
    Write-Host "=== $cap :: $Etapa ===" -ForegroundColor Cyan
    if ($CerrarGuardados -and $modo -eq 'typeo') {
        & $iniciador $cap $modo -CerrarGuardados
    } else {
        & $iniciador $cap $modo
    }
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
