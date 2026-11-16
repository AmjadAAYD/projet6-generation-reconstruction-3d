param(
    [string]$Brush = (Join-Path $PSScriptRoot '..\..\..\work\brush\brush_app.exe'),
    [ValidateSet('compact', 'full')]
    [string]$Modele = 'compact'
)

$checkpoint = Join-Path $PSScriptRoot "..\results\valiant_$Modele\export_7000.ply"
if (-not (Test-Path -LiteralPath $Brush -PathType Leaf)) {
    throw "Binaire Brush 0.3.0 introuvable. Indiquer son chemin avec -Brush."
}
if (-not (Test-Path -LiteralPath $checkpoint -PathType Leaf)) {
    throw "Modèle introuvable. Exécuter d'abord src/train_splats.py pour ce modèle."
}

& (Resolve-Path -LiteralPath $Brush).Path --with-viewer (Resolve-Path -LiteralPath $checkpoint).Path
