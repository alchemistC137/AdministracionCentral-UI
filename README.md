# Administración Central UI

Frontal independiente en Python y NiceGUI. Requiere Python 3.14 o superior y
[uv](https://docs.astral.sh/uv/).

Desde la raíz del proyecto:

```powershell
uv sync
uv run python main.py
```

Abre http://127.0.0.1:8000. En VS Code, selecciona el intérprete
`.venv\Scripts\python.exe` para que Pylance encuentre las dependencias.

La configuración es opcional: copia `.env.example` a `.env` y ajusta
`API_BASE_URL` si la API no está en http://127.0.0.1:8080. El botón «Ver demo»
prueba la conexión al endpoint `/users/`; la API debe estar arrancada por
separado. El inicio de sesión y las respuestas del chat son simulados.

La identidad corporativa está en `utils/`: `brand.css` define la paleta (azul
marino `#0F172A`, azul `#1A73E8`, azul modo oscuro `#4285F4`, azul claro
`#BBD3FB` y blanco) y las tipografías (Federo solo para títulos de 24 px o más
y con un único peso, Roboto para el texto y Roboto Mono para citas y datos).
`branding.py` aplica la marca a cada página y ofrece los logotipos. Los
logotipos, el favicon y las fuentes Federo y Roboto Mono (licencia OFL) se
sirven en local desde `utils/assets`.

El panel `/admin` también es una demostración: sus cifras, documentos y
operaciones son simulados y no tiene control de acceso. No lo expongas en
producción sin implementar autenticación y autorización.

Para despliegue, configura un `NICEGUI_STORAGE_SECRET` propio y seguro; el valor
por defecto solo sirve para desarrollo local.

Para ejecutar las pruebas:

```powershell
uv run python -m pytest
```
