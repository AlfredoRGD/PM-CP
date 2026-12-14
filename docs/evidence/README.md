# Evidencia visual

`pnpm evidence` genera aquí, por cada pantalla, dos imágenes: `<Tablero>.app.png` (la consola en modo demostración) y `<Tablero>.prototype.png` (el mismo tablero del prototipo, `docs/prototype/`). `pnpm a11y` comprueba la accesibilidad de cada pantalla.

Las imágenes no se versionan: se regeneran en cada ejecución. En una máquina sin el Chromium de Playwright, usar Chrome instalado: `CHROME_PATH=/usr/bin/google-chrome pnpm evidence`.
