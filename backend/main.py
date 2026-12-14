import os
import sys
import re
import secrets
import string
import shutil
import uuid
import socket
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

def ensure_server_id(dotenv_path: str) -> tuple[str, bool]:
    """
    Verifica si existe el archivo .env y si SERVER_ID está vacía.
    Si está vacía, genera automáticamente un UUID v4 único y la escribe en .env.
    Retorna (server_id, fue_generado_hoy)
    """
    if not os.path.exists(dotenv_path):
        example_path = os.path.join(os.path.dirname(dotenv_path), ".env.example")
        if os.path.exists(example_path):
            shutil.copyfile(example_path, dotenv_path)
        else:
            with open(dotenv_path, "w", encoding="utf-8") as f:
                f.write('SERVER_ID=""\n')

    try:
        with open(dotenv_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"[!] No se pudo leer {dotenv_path}: {e}")
        return os.getenv("SERVER_ID", str(uuid.uuid4())), False

    pattern = r"^[ \t]*SERVER_ID[ \t]*=[ \t]*(['\"]?)(.*?)\1[ \t]*(?:#.*)?$"
    match = re.search(pattern, content, flags=re.MULTILINE)

    server_id = None
    needs_update = False

    if match:
        val = match.group(2).strip()
        if not val:
            server_id = str(uuid.uuid4())
            content = re.sub(
                r"^[ \t]*SERVER_ID[ \t]*=[ \t]*(['\"]?)(?:.*?)\1([ \t]*(?:#.*)?)$",
                lambda m: f'SERVER_ID="{server_id}"{m.group(2)}',
                content,
                flags=re.MULTILINE
            )
            needs_update = True
        else:
            server_id = val
    else:
        server_id = str(uuid.uuid4())
        if content and not content.endswith("\n"):
            content += "\n"
        content += f'SERVER_ID="{server_id}"\n'
        needs_update = True

    if needs_update:
        try:
            with open(dotenv_path, "w", encoding="utf-8") as f:
                f.write(content)
            print("=" * 65)
            print("[IDENTIFICADOR] SERVER_ID generado automáticamente:")
            print(f"-> {server_id}")
            print(f"Guardado en: {dotenv_path}")
            print("=" * 65)
        except Exception as e:
            print(f"[!] No se pudo escribir SERVER_ID en {dotenv_path}: {e}")

    if server_id:
        os.environ["SERVER_ID"] = server_id

    return server_id, needs_update

def ensure_api_secret_key(dotenv_path: str) -> tuple[str, bool]:
    """
    Verifica si existe el archivo .env y si API_SECRET_KEY está vacía (ej. API_SECRET_KEY="").
    Si está vacía, genera automáticamente una contraseña segura y la escribe dentro de las comillas en .env.
    Retorna (secret_key, fue_generada_hoy)
    """
    if not os.path.exists(dotenv_path):
        example_path = os.path.join(os.path.dirname(dotenv_path), ".env.example")
        if os.path.exists(example_path):
            shutil.copyfile(example_path, dotenv_path)
        else:
            with open(dotenv_path, "w", encoding="utf-8") as f:
                f.write('API_SECRET_KEY=""\n')

    try:
        with open(dotenv_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"[!] No se pudo leer {dotenv_path}: {e}")
        return os.getenv("API_SECRET_KEY", ""), False

    pattern = r"^[ \t]*API_SECRET_KEY[ \t]*=[ \t]*(['\"]?)(.*?)\1[ \t]*(?:#.*)?$"
    match = re.search(pattern, content, flags=re.MULTILINE)

    def generate_random_password(length: int = 16) -> str:
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))

    secret_key = None
    needs_update = False

    if match:
        val = match.group(2).strip()
        if not val or val == "cambiar_por_una_llave_segura_generada_aleatoriamente":
            secret_key = generate_random_password(16)
            content = re.sub(
                r"^[ \t]*API_SECRET_KEY[ \t]*=[ \t]*(['\"]?)(?:.*?)\1([ \t]*(?:#.*)?)$",
                lambda m: f'API_SECRET_KEY="{secret_key}"{m.group(2)}',
                content,
                flags=re.MULTILINE
            )
            needs_update = True
        else:
            secret_key = val
    else:
        secret_key = generate_random_password(16)
        if content and not content.endswith("\n"):
            content += "\n"
        content += f'API_SECRET_KEY="{secret_key}"\n'
        needs_update = True

    if needs_update:
        try:
            with open(dotenv_path, "w", encoding="utf-8") as f:
                f.write(content)
            print("=" * 65)
            print("[SEGURIDAD] API_SECRET_KEY estaba vacía en .env.")
            print("Se generó automáticamente una nueva contraseña aleatoria:")
            print(f"-> {secret_key}")
            print(f"Guardada dentro de las comillas en: {dotenv_path}")
            print("=" * 65)
        except Exception as e:
            print(f"[!] No se pudo escribir en {dotenv_path}: {e}")

    if secret_key:
        os.environ["API_SECRET_KEY"] = secret_key

    return secret_key, needs_update

def get_local_ip() -> str:
    """Intenta detectar la dirección IP local principal del servidor."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def print_onboarding_qr(server_id: str, secret_key: str, port: int):
    """
    Imprime en consola un código QR en formato ASCII conteniendo las credenciales
    y dirección del servidor para escaneo rápido con la app móvil InfraMonitor.
    Prioriza PUBLIC_URL > SERVER_URL > IP local.
    """
    url = os.getenv("PUBLIC_URL", "").strip() or os.getenv("SERVER_URL", "").strip()
    hostname = os.getenv("SERVER_NAME", socket.gethostname())
    if not url:
        ip = get_local_ip()
        url = f"http://{ip}:{port}"

    payload = {
        "id": server_id,
        "name": hostname,
        "url": url,
        "api_key": secret_key
    }
    json_payload = json.dumps(payload)
    json_pretty = json.dumps(payload, indent=2)

    print("\n" + "=" * 65)
    print("📱 CÓDIGO QR DE VINCULACIÓN INFRAMONITOR")
    print("Escanea este código desde la App Móvil para agregar el servidor:")
    print("=" * 65)
    try:
        import qrcode
        qr = qrcode.QRCode(border=2)
        qr.add_data(json_payload)
        qr.make(fit=True)
        import io
        f = io.StringIO()
        qr.print_ascii(out=f, invert=True)
        print(f.getvalue())
    except ImportError:
        print("[!] Tip: Instala 'qrcode' (`pip install qrcode`) para ver el código QR en consola.")
    except Exception as e:
        print(f"[!] No se pudo renderizar el código QR en terminal: {e}")

    print("Datos de vinculación (JSON):")
    print(json_pretty)
    print("=" * 65 + "\n")

# Cargar variables de entorno desde el archivo .env en la raíz del proyecto
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
server_id, is_new_id = ensure_server_id(dotenv_path)
secret_key, is_new_key = ensure_api_secret_key(dotenv_path)
was_freshly_generated = is_new_id or is_new_key
load_dotenv(dotenv_path=dotenv_path, override=True)

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.routes import router as http_router
from api.ws_routes import ws_router, api_ws_router
try:
    from services.alert_service import start_alert_background_loop
except ImportError:
    start_alert_background_loop = None
import asyncio

app = FastAPI(
    title="InfraMonitor Backend Agent API",
    description="Servidor de telemetría y orquestación para la aplicación móvil InfraMonitor.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(http_router)
app.include_router(ws_router)
app.include_router(api_ws_router)

_alert_task = None

@app.on_event("startup")
async def startup_event():
    global _alert_task
    port = int(os.getenv("API_PORT", 8001))
    s_id = os.getenv("SERVER_ID", server_id)
    s_key = os.getenv("API_SECRET_KEY", secret_key)
    if was_freshly_generated:
        print_onboarding_qr(s_id, s_key, port)
    if start_alert_background_loop is not None:
        _alert_task = asyncio.create_task(start_alert_background_loop())


@app.on_event("shutdown")
async def shutdown_event():
    global _alert_task
    if _alert_task:
        _alert_task.cancel()

@app.get("/")
def read_root():
    return {
        "status": "online",
        "agent": "InfraMonitor Backend Agent",
        "version": "1.0.0",
        "server_id": os.getenv("SERVER_ID", server_id)
    }


if __name__ == "__main__":
    port = int(os.getenv("API_PORT", 8001))
    host = os.getenv("API_HOST", "0.0.0.0")

    if "--qr" in sys.argv or "--show-qr" in sys.argv:
        print_onboarding_qr(os.getenv("SERVER_ID", server_id), os.getenv("API_SECRET_KEY", secret_key), port)
        sys.exit(0)

    app_target = "backend.main:app" if os.path.exists("backend") else "main:app"
    uvicorn.run(app_target, host=host, port=port, reload=True)

