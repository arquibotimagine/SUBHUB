# SUBHUB — Windows Edition

Aplicación nativa de escritorio para buscar metadatos en TMDB, buscar subtítulos en SubDL y OpenSubtitles, y guardar el archivo seleccionado junto al vídeo local.

## Inicio rápido
1. Windows 10/11 de 64 bits y Python 3.11+.
2. Ejecuta `install.bat` y luego `run.bat`.
3. En Ajustes introduce tus claves TMDB, SubDL y OpenSubtitles.
4. Busca una película/serie, selecciona el resultado, indica temporada/episodio si aplica, elige idioma y pulsa Buscar.
5. Selecciona el vídeo local y el resultado de subtítulos; pulsa Descargar. El archivo se guarda junto al vídeo.

## Crear EXE
Ejecuta `build_windows.bat`. El resultado estará en `dist\SUBHUB\SUBHUB.exe` (distribuye la carpeta completa).

## Claves
- TMDB: https://www.themoviedb.org/settings/api
- SubDL: https://subdl.com/api-doc/
- OpenSubtitles: https://www.opensubtitles.com/

Las claves se guardan localmente en `%APPDATA%\SUBHUB\settings.json`.

## Alcance y limitaciones
Los proveedores entregan archivos que tienen disponibles y autorizados para ofrecer. SUBHUB no extrae pistas protegidas de servicios de streaming. Revisa la versión y sincronización antes de usarla. Los límites y términos de las APIs pueden cambiar.
