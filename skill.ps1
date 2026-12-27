# Ejecuta un script del skill con el Python del entorno local, sin escribir rutas largas.
# Uso:   .\skill.ps1 <script.py> [argumentos]        Ejemplos:
#        .\skill.ps1 director.py -s shorts\decimales\storyboard.json -t shorts\decimales\tiempos.json --validar
#        .\skill.ps1 render_short.py --storyboard sb.json --tiempos t.json --tramo 0 12 --salida salida\t0.mp4
#        .\skill.ps1 blender_preparar.py -s sb.json -t t.json -o tomas
# (Sin bloque param a propósito: así -s, -t, -o… llegan intactos al script.)
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { throw 'Falta el entorno. Ejecuta primero: powershell -ExecutionPolicy Bypass -File .\instalar_windows.ps1' }
if ($args.Count -lt 1) { throw 'Uso: .\skill.ps1 <script.py> [argumentos]' }
$resto = if ($args.Count -gt 1) { $args[1..($args.Count - 1)] } else { @() }
$env:PATH = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') + ';' + $env:PATH
& $py (Join-Path $PSScriptRoot "scripts\$($args[0])") @resto
exit $LASTEXITCODE
