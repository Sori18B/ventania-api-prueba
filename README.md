# ventania-api-prueba

API ficticia para probar las Conexiones externas de VentanIA. Usa solo datos ficticios.
Las citas viven en memoria: se borran con cada reinicio o despliegue, y por eso corre con un solo proceso (`--workers 1`).

| Endpoint | Autenticación | Para probar |
| :-- | :-- | :-- |
| `GET /hola/?nombre=` | Ninguna | Que hay conexión |
| `GET /hola/privado/` | Header `x-api-key` | Llave correcta (200) o incorrecta (401) |
| `GET /hola/lento/?segundos=3` | Header `x-api-key` | Tiempo máximo (0 a 15 segundos) |
| `GET /pruebita/` | Ninguna | Una operación creada desde el dashboard |
| `GET /citas/horarios/?fecha=AAAA-MM-DD` | Header `x-api-key` | Guardar una lista de la respuesta |
| `POST /citas/` con `nombre`, `fecha` y `hora` | Header `x-api-key` | Mandar un cuerpo (201 con folio, 409 si está ocupado) |
| `GET /citas/{folio}/` | Header `x-api-key` | Parámetro en la ruta (404 si no existe) |
| `PUT /citas/{folio}/` con todos los campos | Header `x-api-key` | Reemplazar un registro |
| `PATCH /citas/{folio}/` con los que cambian | Header `x-api-key` | Cambiar solo una parte |
| `DELETE /citas/{folio}/` | Header `x-api-key` | Respuesta 204 sin cuerpo |

Las rutas llevan diagonal al final. Sin ella Django redirige, y VentanIA no sigue redirecciones.

## Correr en local (Windows, PowerShell)

Necesita Python 3.12 o más nuevo.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:API_KEY = "una-llave-local"
python manage.py runserver 8000
```

Pruebas: `python manage.py test` (con `API_KEY` definida).

## Railway

1. New Project > Deploy from GitHub repo > este repositorio.
2. Variables: `API_KEY`. Se genera con `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
3. Settings > Networking > Generate Domain.
4. Abrir `https://<dominio>/hola/`.

`railway.json` trae el comando de arranque y la revisión de salud. `PORT` la pone Railway.
"# ventania-api-prueba" 
