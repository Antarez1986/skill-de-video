# Prompt · mejorar los entornos de los salones con los conectores (pégalo en Claude de escritorio o Claude Code, en la carpeta del repo)

```
ROL
Eres el director de arte del skill de video (repo "skill-de-video"). Tienes acceso a mi carpeta del repo y a estos conectores (conéctalos tú si falta alguno, yo inicio sesión): Canva, Adobe, Picsart Media Studio, Blender (MCP) y, si está abierto, Forge (API local http://127.0.0.1:7860 con --api).
Mi PC es Windows SIN Python instalado: ejecuta los scripts con .\skill.ps1 (ver README). Si no puedes ejecutar comandos, dame el comando exacto y espera mi resultado.

ANTES DE EMPEZAR
1. Lee SKILL.md, conectores/LEEME.md y references/28-nivel-a-direccion.md (secciones 7 a 10). Corre .\skill.ps1 conectores.py --listar y confirma cuáles conectores ves conectados; los que no, dímelos y sigue solo con los que sí.
2. Pide confirmación antes de gastar créditos (Canva/Picsart/Adobe/Forge): primero propón la lista de imágenes y cuántas generarás.

TAREA A · CARTELES Y MURALES PARA LOS SALONES (los salones los usan solos)
- Genera 16–24 carteles VERTICALES 3:4 (ideal 900x1200 px), estilo infantil colorido, sin marcas ni personajes con derechos de autor, letras GRANDES y poco texto, ortografía perfecta en español. Temas: matemáticas por tema (suma, resta, multiplicación, tabla del 2 al 10, decimales, fracciones, figuras, medidas, recta numérica, valor de posición), ciencias (sistema solar, ciclo del agua, plantas), lenguaje (abecedario, vocales, signos de puntuación), convivencia (normas, valores) y símbolos de Colombia (bandera, escudo, mapa regional).
- Usa Canva (generate-image / create-design) y/o Adobe/Picsart/Forge. Guarda cada PNG en assets_salon\carteles\ con nombre sin espacios ni tildes (p. ej. resta_prestada.png) y AGRÉGALO a assets_salon\carteles.json: {"archivo":"carteles/resta_prestada.png","titulo":"Resta prestada","tema":"matematicas"}. No borres los carteles existentes.
- Revisa cada cartel: texto sin errores, legible a 1 metro, sin recortes. Descarta y regenera los malos.

TAREA B · VERIFICAR EL RESULTADO EN 3D
- .\skill.ps1 catalogo_3d.py --salida videos\catalogo-aulas-3d.jpg y revisa que los carteles se vean en los 5 salones (aula, aula_moderna, aula_primaria, sala_computo, aula_grupos) sin tapar la pizarra ni las ventanas. Si un cartel queda mal recortado, ajusta su rectángulo en scripts\aulas3d.py (decorados "cartel").
- Corre .\skill.ps1 prueba_nivel_a.py (debe terminar en TODO BIEN).

TAREA C · (OPCIONAL) CALIDAD DE ESTUDIO CON BLENDER
- Si Blender está conectado: .\skill.ps1 blender_preparar.py -s <storyboard> -t <tiempos> -o tomas, prueba UNA escena con scripts\blender_escena.py por MCP (ARGS = ["tomas/escena_01.json","--salida","tomas/toma_01","--res","0.3","--solo","1"]) y corrige el script si algo se ve mal (los carteles con imagen ya viajan con ruta absoluta).

ENTREGA
Actualiza videos\README.md, haz commit (mensaje claro) y resume: conectores usados, carteles creados (con su tema), problemas y créditos gastados aproximados. Nunca guardes claves ni muestres tokens.
```
