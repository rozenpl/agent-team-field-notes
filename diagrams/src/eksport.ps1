# Экспорт всех схем .drawio в SVG и PNG через draw.io для рабочего стола.
# Запуск из любой папки: pwsh diagrams/src/eksport.ps1
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$root = Split-Path $src -Parent
$drawio = Join-Path $env:ProgramFiles 'draw.io\draw.io.exe'
python (Join-Path $src 'sobrat_shemy.py')
if ($LASTEXITCODE -ne 0) { throw 'генератор упал' }
Get-ChildItem $src -Filter *.drawio | ForEach-Object {
    $name = $_.BaseName
    & $drawio --export --format svg --svg-theme light --border 20 --output (Join-Path $root "svg\$name.svg") $_.FullName | Out-Null
    & $drawio --export --format png --scale 2 --border 20 --output (Join-Path $root "png\$name.png") $_.FullName | Out-Null
}
python (Join-Path $src 'belyj_fon.py') @((Get-ChildItem (Join-Path $root 'svg') -Filter *.svg).FullName)
Get-ChildItem (Join-Path $root 'svg'), (Join-Path $root 'png') | Select-Object Name, Length
