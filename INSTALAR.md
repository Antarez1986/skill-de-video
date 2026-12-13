# Instalar «estudio-shorts» en Antigravity

## 1) Requisitos (una vez)
- **Python 3.9+**, **ffmpeg**, y `pip install pillow numpy`
  - Mac: `brew install ffmpeg` · Windows: `winget install ffmpeg` · Linux: `sudo apt install ffmpeg`
- Opcional (**voz neural gratis** con tiempos por palabra): `pip install edge-tts` · otras voces: claves `GEMINI_API_KEY` / `ELEVENLABS_API_KEY` como variables de entorno
- Opcional (tiempos de voz exactos para tu propia grabación): `pip install faster-whisper`
- **Voces (recomendado):** `python3 scripts/instalar_voces.py --estado` y luego `--todo` (edge-tts + Kokoro local + limpieza con IA + whisper). Escucha las opciones con `python3 scripts/probar_voces.py` (abre `muestras/index.html`). Lista completa: `requirements-voz.txt`.
- Comprobar que todo funciona: `python3 scripts/autotest.py`
- Opcional (todo tu arte en calidad original): `gh auth login` (o variable `GITHUB_TOKEN`) y `python3 scripts/sincronizar_repo.py`

> Si no instalas nada de lo opcional, funciona igual con las 830 imágenes incluidas y tiempos de voz estimados (±0,3 s).

## 2) Poner la skill donde Antigravity la lea
Descomprime (o clona el repo: `git clone https://github.com/Antarez1986/skill-de-video.git`) y elige UNA opción:

**A. Solo para un proyecto** (recomendado)
```
python3 scripts/instalar_skill.py --proyecto /ruta/a/tu/proyecto
```
Equivale a copiar la carpeta `estudio-shorts/` a `<proyecto>/.agents/skills/estudio-shorts/`.

**B. Para todos tus proyectos**
```
python3 scripts/instalar_skill.py --global
```
Equivale a copiarla a `~/.gemini/config/skills/estudio-shorts/` (en Windows: `%USERPROFILE%\.gemini\config\skills\`).

*Según la versión de Antigravity, la ruta puede ser `.agent/skills/` (por proyecto) o `~/.gemini/antigravity/skills/` (global). Si la skill no aparece, copia la carpeta a la otra ruta y reinicia. El archivo clave es `SKILL.md`, que debe quedar en `estudio-shorts/SKILL.md`.*

## 3) Usarla
Abre el proyecto en Antigravity y escribe, por ejemplo:

> Usa la skill **estudio-shorts**. Idea: la historia real de [tema]. Quiero un short de ~45 s. Propón 3 historias con giro y fuentes y espera a que elija.

o con guion ya hecho:

> Usa la skill **estudio-shorts**. Aquí está mi guion: «…». Ya tengo la voz en `shorts/mi-short/public/voz.wav`. Haz el short, revísalo con la skill y dime qué corregiste.

Flujo típico (5 pasos): historia → guion + voz → montaje (borrador → final) → revisión → entrega.

## 4) Seguridad
- **No pegues tu token de GitHub en el chat ni en archivos.** Si ya lo hiciste, revócalo en GitHub → Settings → Developer settings → Personal access tokens, y crea otro con permiso de **solo lectura** a ese repo.
- Esta skill nunca guarda credenciales; `sincronizar_repo.py` las toma de `gh` o de `GITHUB_TOKEN` solo mientras se ejecuta.

## 5) Añadir tu arte nuevo
- Pon PNG/WebP con fondo transparente en `assets_propios/assets/...` dentro del proyecto (o súbelos al repo y vuelve a sincronizar) y refiérelos por su ruta `assets/...` en el storyboard.
