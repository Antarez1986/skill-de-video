# Prepara Windows para usar el skill SIN instalar Python a mano: usa uv (descarga su propio Python), ffmpeg (winget) y un entorno local (.venv).
# Uso (desde la carpeta del repo):   powershell -ExecutionPolicy Bypass -File .\instalar_windows.ps1
$ErrorActionPreference = 'Stop'
function Paso($t) { Write-Host "`n== $t ==" -ForegroundColor Cyan }
function RecargarPath {
    $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') + ";$env:USERPROFILE\.local\bin"
}
Set-Location $PSScriptRoot
Paso '1. uv'
RecargarPath
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host 'Instalando uv...'
    powershell -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
    RecargarPath
}
Write-Host "uv: $((Get-Command uv).Source)"
Paso '2. ffmpeg'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host 'Instalando ffmpeg con winget...'
    winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
    RecargarPath
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Warning 'ffmpeg se instaló pero esta ventana aún no lo ve: cierra PowerShell, ábrelo de nuevo y repite este script.'; exit 1 }
}
Write-Host "ffmpeg: $((Get-Command ffmpeg).Source)"
Paso '3. Entorno de Python del skill (.venv)'
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe numpy pillow edge-tts soundfile
Write-Host 'Voz local opcional (Kokoro): uv pip install --python .venv\Scripts\python.exe kokoro-onnx'
Paso '4. Prueba'
& .\.venv\Scripts\python.exe scripts\prueba_nivel_a.py
if ($LASTEXITCODE -eq 0) { Write-Host "`nTodo listo. Ejemplo:  .\skill.ps1 director.py -s shorts\mi-video\storyboard.json -t shorts\mi-video\tiempos.json --validar" -ForegroundColor Green }
else { Write-Warning 'Alguna prueba falló: copia el mensaje y envíalo.' }

# Blender (opcional): para renderizar los fondos 3D con calidad de estudio, instala Blender 5.1 o superior y el servidor MCP con conectar_blender_claude.ps1
$bl = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
if ($bl) { Write-Host "Blender encontrado: $($bl.FullName)" } else { Write-Host 'Blender no encontrado (solo hace falta para el render de estudio).' }
