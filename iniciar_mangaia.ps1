param(
    [Parameter(Mandatory, Position = 0)]
    [string] $Capitulo,

    [Parameter(Position = 1)]
    [ValidateSet('lienzos', 'traduccion', 'limpieza', 'typeo', 'preparado', 'completo')]
    [string] $Modo = 'completo',

    [switch] $CerrarGuardados
)

$ErrorActionPreference = 'Stop'
if (-not $env:PHOTOSHOP_EXE) {
    $ps2025 = 'C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe'
    if (Test-Path -LiteralPath $ps2025 -PathType Leaf) {
        $env:PHOTOSHOP_EXE = $ps2025
    }
}
$programa = Join-Path $PSScriptRoot 'traduccion_typeo/scripts/iniciar_capitulo.py'
$argumentos = @($Capitulo, $Modo)
if ($CerrarGuardados) { $argumentos += '--cerrar-guardados' }
& python $programa @argumentos
exit $LASTEXITCODE
