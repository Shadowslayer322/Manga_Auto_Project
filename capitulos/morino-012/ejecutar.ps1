param(
    [ValidateSet('completo', 'limpieza', 'typeo', 'verificar')]
    [string] $Etapa = 'completo'
)
$ErrorActionPreference = 'Stop'
& python (Join-Path $PSScriptRoot 'ejecutar.py') $Etapa
exit $LASTEXITCODE
