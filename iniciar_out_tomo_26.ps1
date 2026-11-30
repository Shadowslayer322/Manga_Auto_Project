param(
    [ValidateSet(235, 236, 237, 238, 239, 240, 241, 242, 243)]
    [int[]] $Capitulos = @(235, 236, 237, 238, 239, 240, 241, 242, 243)
)

$ErrorActionPreference = 'Stop'
$iniciador = Join-Path $PSScriptRoot 'iniciar_mangaia.ps1'
$photoshop2025 = Join-Path $env:ProgramFiles 'Adobe\Adobe Photoshop 2025\Photoshop.exe'
if (-not (Test-Path -LiteralPath $photoshop2025 -PathType Leaf)) {
    throw "Falta Photoshop 2025 en $photoshop2025."
}

foreach ($numero in $Capitulos) {
    $capitulo = "out-$numero"
    $carpeta = Join-Path $PSScriptRoot "capitulos\$capitulo"
    $paginas = @(Get-ChildItem -LiteralPath (Join-Path $carpeta 'raw') -File -Filter '*.jpg')
    if ($paginas.Count -eq 0) {
        throw "El capitulo $numero no tiene RAW."
    }
    foreach ($pagina in $paginas) {
        foreach ($entrada in @('perfiles', 'geometria', 'guion')) {
            $json = Join-Path $carpeta "$entrada\$($pagina.BaseName).json"
            if (-not (Test-Path -LiteralPath $json -PathType Leaf)) {
                throw "Falta la entrada editorial $json."
            }
            if ($entrada -eq 'geometria') {
                $datos = Get-Content -LiteralPath $json -Raw -Encoding UTF8 | ConvertFrom-Json
                if ($datos.estado -ne 'revisada') {
                    throw "La pagina $($pagina.Name) del capitulo $numero sigue pendiente de revision."
                }
            }
        }
    }
}

$photoshopAnterior = $env:PHOTOSHOP_EXE
try {
    $env:PHOTOSHOP_EXE = $photoshop2025
    foreach ($numero in $Capitulos) {
        $capitulo = "out-$numero"
        $referencia = Join-Path $PSScriptRoot "capitulos\$capitulo\lienzos.json"
        if (-not (Test-Path -LiteralPath $referencia -PathType Leaf)) {
            & $iniciador $capitulo 'lienzos'
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        }
        & $iniciador $capitulo 'limpieza'
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & $iniciador $capitulo 'typeo'
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
} finally {
    $env:PHOTOSHOP_EXE = $photoshopAnterior
}
