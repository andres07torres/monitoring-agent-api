<div align="center">

# 🐳 InfraMonitor — Agente Orquestador API

**Backend de telemetría en tiempo real, orquestación Docker y diagnóstico remoto para servidores Linux/Ubuntu.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![WebSockets](https://img.shields.io/badge/WebSockets-Tiempo_Real-4F46E5?style=for-the-badge&logo=socketdotio&logoColor=white)](#-endpoints-websocket)
[![Zero Trust](https://img.shields.io/badge/Zero_Trust-X--API--Key-10B981?style=for-the-badge&logo=cloudflare&logoColor=white)](#-seguridad-y-vinculación-qr)

*El cerebro detrás de la aplicación móvil **InfraMonitor (Android)**, traduciendo peticiones seguras en métricas del sistema, control de contenedores y terminal remota.*

[Características](#-características-principales) •
[Arquitectura](#-arquitectura-del-sistema) •
[Despliegue](#-despliegue-rápido) •
[Configuración](#️-configuración-del-entorno-env) •
[API y WebSockets](#-referencia-de-api) •
[Telemetría](#-telemetría-del-sistema)

</div>

---

## ✨ Características Principales

| Área | Capacidades |
| :--- | :--- |
| 📊 **Telemetría en Tiempo Real** | Lectura precisa de CPU (uso, núcleos, GHz), RAM y disco mediante `psutil`, además de metadatos dinámicos del host (SO, arquitectura, *uptime*, puertos protegidos y túnel Zero Trust). |
| 🐳 **Orquestación Docker** | Ciclo de vida completo de contenedores (`start`, `stop`, `restart`, `pause`, `unpause`, `remove`), estadísticas individuales, lectura de *logs* en vivo y limpieza del sistema (`prune`). |
| ⚡ **Streams WebSocket** | Transmisión continua de métricas del host, *logs* de contenedores y terminal interactiva bidireccional sobre `ws://` / `wss://`. |
| 🩺 **Healthcheck Inteligente** | Diferencia automáticamente entre servicios web (petición HTTP interna con *timeout* de 3s) y bases de datos / servicios no-HTTP como MySQL, Postgres o Redis (verificación de estado en Docker). |
| 💻 **Terminal y Diagnóstico** | Ejecución remota de comandos (`POST /api/v1/diagnostics/exec`) con *timeout* de 15s y consola interactiva por WebSocket. |
| 🔌 **Gestión de Energía** | Reinicio (`/api/v1/system/reboot`) y apagado seguro (`/api/v1/system/shutdown`) diferidos para permitir el cierre limpio de sockets. |
| 🔐 **Seguridad Zero Trust y QR** | Validación por `X-API-Key`, `Authorization: Bearer` o `?token=`. Auto-genera `SERVER_ID` (UUID v4) y `API_SECRET_KEY` en `.env` al primer arranque e imprime un **código QR en ASCII** para vincular la app móvil. |

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart LR
    subgraph Cliente["📱 Cliente Móvil"]
        APP["InfraMonitor App<br/>(Android)"]
    end

    subgraph Red["🛡️ Capa de Transporte"]
        TUNNEL["HTTPS / WSS<br/>(Cloudflare Tunnel, Tailscale, Ngrok o LAN)"]
    end

    subgraph Agente["⚙️ InfraMonitor Agent API (FastAPI :8001)"]
        AUTH["Middleware Auth<br/>X-API-Key / Bearer / Query"]
        REST["Rutas REST<br/>/api/v1/*"]
        WS["WebSockets<br/>/ws/v1/* & /api/v1/diagnostics/ws"]
        SVC["Servicios<br/>system_service • docker_service"]
        AUTH --> REST
        AUTH --> WS
        REST --> SVC
        WS --> SVC
    end

    subgraph Host["🖥️ Servidor Anfitrión (Ubuntu / Linux)"]
        PROC["/proc & /sys<br/>psutil (CPU, RAM, Disco)"]
        DOCKER["Docker Engine<br/>/var/run/docker.sock"]
        SHELL["Subprocess / Shell<br/>Diagnóstico & Energía"]
    end

    APP <-->|JSON / Streams| TUNNEL
    TUNNEL <-->|Puerto 8001| AUTH
    SVC --> PROC
    SVC <--> DOCKER
    SVC --> SHELL
```

---

## 🔐 Seguridad y Vinculación QR

Al iniciar el agente por primera vez sin credenciales configuradas, el sistema genera automáticamente un identificador único y una clave aleatoria de 16 caracteres, los persiste en `.env` y muestra un código QR en terminal listo para escanear desde la app móvil.

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Administrador
    participant API as InfraMonitor Agent
    participant ENV as Archivo .env
    participant App as App Móvil (Android)

    Admin->>API: Inicia el agente (Docker / Bash / Systemd)
    API->>ENV: Verifica SERVER_ID y API_SECRET_KEY
    alt Campos vacíos
        API->>ENV: Genera UUID v4 y clave aleatoria segura
        API-->>Admin: Imprime Código QR ASCII + JSON en consola
    end
    Admin->>App: Escanea el Código QR
    App->>API: GET /api/v1/auth/verify (Header: X-API-Key)
    API-->>App: 200 OK { authenticated: true, server_id, server_name }
    App->>API: WSS /ws/v1/system/stream?token=...
    API-->>App: Stream de métricas cada ~1.5s
```

> [!TIP]
> Si necesitas volver a ver el código QR en cualquier momento sin reiniciar el servidor, ejecuta:
> ```bash
> python backend/main.py --qr
> ```

---

## 🛠️ Stack Tecnológico

| Tecnología | Rol en el Proyecto | Enlace |
| :--- | :--- | :--- |
| ![Python](https://img.shields.io/badge/-Python_3.x-3776AB?style=flat-square&logo=python&logoColor=white) | Lenguaje principal del agente | [python.org](https://www.python.org/) |
| ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) | Framework web REST y WebSockets | [fastapi.tiangolo.com](https://fastapi.tiangolo.com/) |
| ![Pydantic](https://img.shields.io/badge/-Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white) | Validación estricta de esquemas y DTOs | [docs.pydantic.dev](https://docs.pydantic.dev/) |
| ![Uvicorn](https://img.shields.io/badge/-Uvicorn-499848?style=flat-square&logo=uvicorn&logoColor=white) | Servidor ASGI de alto rendimiento | [uvicorn.org](https://www.uvicorn.org/) |
| ![Docker](https://img.shields.io/badge/-Docker_SDK-2496ED?style=flat-square&logo=docker&logoColor=white) | Control de contenedores vía socket | [docker-py](https://docker-py.readthedocs.io/) |
| **Psutil & Httpx** | Telemetría del host y *healthchecks* asíncronos | — |

---

## 🚀 Despliegue Rápido

### Opción 1: Docker Compose (Recomendado)

El archivo `docker-compose.yml` monta el socket de Docker y los directorios `/proc`, `/sys` y `/etc/os-release` en modo solo lectura para obtener métricas reales del anfitrión:

```bash
cp .env.example .env
docker compose up -d --build
docker compose logs -f
```

### Opción 2: Instalación en Ubuntu como Servicio (`systemd`)

Para instalar en el host con servicio automático y permisos configurados:

```bash
bash install.sh
```

### Opción 3: Ejecución Directa en Terminal

```bash
bash run.sh
```

---

## ⚙️ Configuración del Entorno (`.env`)

Crea tu archivo `.env` a partir de `.env.example`. Todas las métricas y metadatos del sistema se detectan automáticamente; las variables opcionales permiten sobrescribir valores si operas detrás de un *proxy*.

| Variable | Valor por Defecto | Descripción |
| :--- | :--- | :--- |
| `API_HOST` / `API_PORT` | `0.0.0.0` / `8001` | Interfaz y puerto de escucha del agente. |
| `PUBLIC_URL` / `SERVER_URL` | `""` | URL pública (ej. dominio de Cloudflare Tunnel) usada para el código QR. |
| `SERVER_ID` | `""` *(Auto)* | UUID v4 único del servidor. Si está vacío, se genera al iniciar. |
| `API_SECRET_KEY` | `""` *(Auto)* | Clave de autenticación. Si está vacía, se genera automáticamente. |
| `ALERT_WEBHOOK_URL` | `""` | URL opcional para enviar alertas POST JSON (Discord, Telegram, FCM). |
| `ALERT_CPU_THRESHOLD` | `85.0` | Umbral (%) de CPU para disparar alertas. |
| `ALERT_RAM_THRESHOLD` | `85.0` | Umbral (%) de RAM para disparar alertas. |
| `ALERT_DISK_THRESHOLD` | `90.0` | Umbral (%) de disco para disparar alertas. |
| `SYSTEM_OS` / `HOST_ARCH` | *(Auto)* | Sobrescribe el SO o arquitectura detectados. |
| `PROTECTED_PORTS` | *(Auto)* | Sobrescribe puertos expuestos (ej. `"443:HTTPS,8443:WSS"`). |
| `ZERO_TRUST_TUNNEL` | *(Auto)* | Sobrescribe el nombre del túnel detectado (ej. `"Cloudflare Tunnel"`). |

---

## 📡 Referencia de API

Todas las rutas bajo `/api/v1` requieren autenticación mediante `X-API-Key: <TOKEN>`, `Authorization: Bearer <TOKEN>` o `?token=<TOKEN>`.

### Endpoints REST

| Categoría | Método | Ruta | Descripción |
| :--- | :---: | :--- | :--- |
| **Estado** | `GET` | `/` | Ping público básico del agente (`status`, `server_id`). |
| **Auth** | `GET` / `POST` | `/api/v1/auth/verify` | Valida la API Key y devuelve `server_id` y `server_name`. |
| **Sistema** | `GET` | `/api/v1/system/stats` | Métricas de CPU, RAM, disco y metadatos del host. |
| **Sistema** | `POST` | `/api/v1/system/reboot` | Reinicia el servidor anfitrión de forma segura. |
| **Sistema** | `POST` | `/api/v1/system/shutdown` | Apaga el servidor anfitrión de forma segura. |
| **Docker** | `GET` | `/api/v1/containers` | Lista contenedores con su uso de CPU y RAM. |
| **Docker** | `GET` | `/api/v1/containers/{id}` | Información detallada de un contenedor. |
| **Docker** | `GET` | `/api/v1/containers/{id}/stats` | Estadísticas en detalle de un contenedor. |
| **Docker** | `GET` | `/api/v1/containers/{id}/logs` | Últimas líneas de logs (`?tail=100`). |
| **Docker** | `POST` | `/api/v1/containers/{id}/{acción}` | Acciones: `start`, `stop`, `restart`, `pause`, `unpause`. |
| **Docker** | `DELETE` | `/api/v1/containers/{id}` | Elimina un contenedor. |
| **Docker** | `POST` | `/api/v1/system/prune` | Limpia contenedores detenidos, redes y volúmenes sin uso. |
| **Eventos** | `GET` | `/api/v1/alerts` | Evalúa el hardware y devuelve alertas activas. |
| **Eventos** | `GET` | `/api/v1/logs` | Historial de eventos del sistema y del orquestador. |
| **Diagnóstico** | `GET` | `/api/v1/healthcheck` | Comprobación inteligente de salud (HTTP o contenedor Docker). |
| **Diagnóstico** | `POST` | `/api/v1/diagnostics/exec` | Ejecuta un comando en el host (timeout de 15s). |

### Endpoints WebSocket

| Ruta | Protocolo | Descripción |
| :--- | :---: | :--- |
| `/ws/v1/system/stream` | `WS` / `WSS` | Envía métricas del sistema en JSON cada ~1.5 segundos. |
| `/ws/v1/containers/{container_id}/logs/stream` | `WS` / `WSS` | Transmite las últimas 30 líneas de *logs* del contenedor en vivo. |
| `/api/v1/diagnostics/ws` *(alias `/ws/v1/diagnostics/ws`)* | `WS` / `WSS` | Terminal interactiva bidireccional (acepta texto plano o `{"command": "..."}`). |

### Flujo de Decisión del Healthcheck (`GET /api/v1/healthcheck`)

```mermaid
flowchart TD
    REQ["GET /api/v1/healthcheck"] --> PARAMS{"¿Tiene url o<br/>container?"}
    PARAMS -- No --> OK_LOCAL["200 OK (Agente activo)"]
    PARAMS -- Sí --> TYPE{"¿Es BD o servicio<br/>no-HTTP? (mysql, redis...)"}
    TYPE -- Sí --> DOCKER_CHK{"¿Contenedor en<br/>estado running?"}
    DOCKER_CHK -- Sí --> RES_RUN["status: 200<br/>Container is Running"]
    DOCKER_CHK -- No --> RES_503["status: 503<br/>Connection refused / Timeout"]
    TYPE -- No --> HTTP_TRY["Petición HTTP interna<br/>(timeout 3s)"]
    HTTP_TRY -- "status < 500" --> RES_OK["status: 200<br/>OK"]
    HTTP_TRY -- Falla --> FALLBACK{"¿Contenedor existe<br/>y está running?"}
    FALLBACK -- Sí --> RES_RUN
    FALLBACK -- No --> RES_503
```

---

## 📊 Telemetría del Sistema

Ejemplo de respuesta de `GET /api/v1/system/stats`:

```json
{
  "cpu_percent": 45.2,
  "cpu_cores": 4,
  "cpu_frequency": 2400.0,
  "ram_percent": 60.1,
  "ram_used_gb": 4.5,
  "ram_total_gb": 8.0,
  "disk_percent": 30.5,
  "disk_used_gb": 150.0,
  "disk_total_gb": 500.0,
  "os": "Ubuntu 22.04.3 LTS (Docker Engine)",
  "architecture": "x86_64",
  "uptime": "12 días, 4 horas, 22 min",
  "protected_ports": "443 (HTTPS), 8443 (WSS)",
  "zero_trust_tunnel": "Cloudflare Tunnel (HTTPS/WSS)"
}
```

| Campo | Origen Dinámico en Tiempo de Ejecución |
| :--- | :--- |
| `os` | `/host/etc/os-release` (host) o `/etc/os-release`, añadiendo `(Docker Engine)` al correr en contenedor. |
| `architecture` | `platform.machine()` normalizado (`x86_64`, `arm64`, etc.). |
| `uptime` | `psutil.boot_time()` del anfitrión (vía `HOST_PROC=/host/proc`). |
| `protected_ports` | Puertos publicados por Docker, puertos en escucha relevantes y el puerto del agente. |
| `zero_trust_tunnel` | Detección de procesos activos (`cloudflared`, `tailscaled`, `ngrok`, `zerotier-one`, `frpc`) y configuración. |

---

## 📂 Estructura del Proyecto

```text
monitoring-agent-api/
├── backend/
│   ├── api/
│   │   ├── routes.py        # Endpoints REST y middleware de autenticación
│   │   └── ws_routes.py     # Streams WebSocket (métricas, logs y terminal)
│   ├── schemas/
│   │   ├── docker_schemas.py
│   │   └── system_schemas.py
│   ├── services/
│   │   ├── docker_service.py
│   │   └── system_service.py
│   └── main.py              # Arranque FastAPI, auto-key, SERVER_ID y código QR
├── tests/
│   ├── test_healthcheck.py
│   └── test_system_stats.py
├── .env.example             # Plantilla de variables de entorno
├── docker-compose.yml       # Despliegue con acceso al host y Docker socket
├── Dockerfile               # Imagen del agente
├── install.sh               # Instalador para Ubuntu con Systemd
├── run.sh                   # Script de ejecución local
└── requirements.txt         # Dependencias de Python
```

---

## 🧪 Pruebas

El repositorio incluye pruebas unitarias en `tests/`:

```bash
pytest
```

---

<div align="center">
Desarrollado con ❤️ para llevar el control de la infraestructura a tu bolsillo.
</div>
