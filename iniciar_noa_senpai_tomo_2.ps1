param(
    [ValidateSet(
        'noa-senpai-009', 'noa-senpai-010', 'noa-senpai-011', 'noa-senpai-012',
        'noa-senpai-013', 'noa-senpai-014', 'noa-senpai-015', 'noa-senpai-016',
        'noa-senpai-017', 'noa-senpai-018', 'noa-senpai-extra-002'
    )]
    [string[]] $Capitulos = @(
        'noa-senpai-009', 'noa-senpai-010', 'noa-senpai-011', 'noa-senpai-012',
        'noa-senpai-013', 'noa-senpai-014', 'noa-senpai-015', 'noa-senpai-016',
        'noa-senpai-017', 'noa-senpai-018', 'noa-senpai-extra-002'
    ),

    [ValidateSet('ejecutar', 'limpieza', 'typeo')]
    [string] $Etapa = 'ejecutar',

    [switch] $CerrarGuardados
)

$ErrorActionPreference = 'Stop'
if ($CerrarGuardados -and $Etapa -eq 'limpieza') {
    throw 'Usa -CerrarGuardados con -Etapa typeo o ejecutar.'
}
$iniciador = Join-Path $PSScriptRoot 'iniciar_mangaia.ps1'
$photoshop2025 = Join-Path $env:ProgramFiles 'Adobe\Adobe Photoshop 2025\Photoshop.exe'

if (-not (Test-Path -LiteralPath $iniciador)) {
    throw "No existe iniciar_mangaia.ps1: $iniciador"
}

$modo = $Etapa
if ($Etapa -eq 'ejecutar') { $modo = 'preparado' }

$anteriorPs = $env:PHOTOSHOP_EXE
try {
    if (Test-Path -LiteralPath $photoshop2025) {
        $env:PHOTOSHOP_EXE = $photoshop2025
    }
    foreach ($cap in $Capitulos) {
        Write-Host "`n=========================================" -ForegroundColor Cyan
        Write-Host "Iniciando $Etapa para $cap" -ForegroundColor Cyan
        Write-Host "=========================================" -ForegroundColor Cyan
        & $iniciador $cap $modo -CerrarGuardados:($CerrarGuardados -and $modo -eq 'typeo')
        if ($LASTEXITCODE -ne 0) {
            throw "Fallo '$Etapa' para $cap (exit code $LASTEXITCODE)."
        }
    }
} finally {
    if ($null -eq $anteriorPs) {
        Remove-Item Env:\PHOTOSHOP_EXE -ErrorAction SilentlyContinue
    } else {
        $env:PHOTOSHOP_EXE = $anteriorPs
    }
}
