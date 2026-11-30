param(
    [Parameter(Mandatory, Position = 0)]
    [ValidateSet('limpieza', 'typeo')]
    [string] $Etapa
)

$ErrorActionPreference = 'Stop'
$iniciador = Join-Path $PSScriptRoot '..\..\iniciar_mangaia.ps1'
& $iniciador 'omote-ura-033' $Etapa
exit $LASTEXITCODE
