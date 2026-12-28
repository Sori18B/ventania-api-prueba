# ventania-api-prueba

API ficticia para probar las Conexiones externas de VentanIA. No guarda nada y no usa datos reales.

| Endpoint | Autenticación | Para probar |
| :-- | :-- | :-- |
| `GET /hola/?nombre=` | Ninguna | Que hay conexión |
| `GET /hola/privado/` | Header `x-api-key` | Llave correcta (200) o incorrecta (401) |
| `GET /hola/lento/?segundos=3` | Header `x-api-key` | Tiempo máximo (0 a 15 segundos) |
| `GET /pruebita/` | Ninguna | Una operación creada desde el dashboard |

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
