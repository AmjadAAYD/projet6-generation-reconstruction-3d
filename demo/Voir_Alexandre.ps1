$viewer = Join-Path $PSScriptRoot 'Alexandre_3D.html'
if (-not (Test-Path -LiteralPath $viewer -PathType Leaf)) {
    throw 'Visionneuse introuvable. Consulter demo/viewer/README.md.'
}
Start-Process -FilePath (Resolve-Path -LiteralPath $viewer).Path
