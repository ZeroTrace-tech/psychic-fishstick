# ZeroTrace Recon

Plataforma profesional de **reconocimiento pasivo (OSINT)** e **inteligencia artificial local**, ultra-ligera, lista para producción y 100% visual desde el navegador. Diseñada para auditorías empresariales autorizadas, investigación defensiva y programas legítimos de Bug Bounty dentro del alcance definido.

> **Arquitectura:** exactamente tres microservicios desacoplados (Core Web + OSINT Worker + AI Engine) sobre Alpine Linux + Python 3.11 + FastAPI. Frontend con HTMX y Tailwind CSS vía CDN (sin Node.js, sin compilaciones, sin dependencias JavaScript pesadas).

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-white)](https://fastapi.tiangolo.com/)
[![HTMX](https://img.shields.io/badge/HTMX-2.0-blue)](https://htmx.org/)
[![Alpine Linux](https://img.shields.io/badge/Alpine-3.19-lightgrey)](https://alpinelinux.org/)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-blue)](https://docs.docker.com/compose/)

---

## Tabla de contenido

1. [¿Qué es ZeroTrace Recon?](#1-qué-es-zerotrace-recon)
2. [Arquitectura de microservicios](#2-arquitectura-de-microservicios)
3. [Flujo de trabajo](#3-flujo-de-trabajo)
4. [Stack tecnológico](#4-stack-tecnológico)
5. [Estructura del repositorio](#5-estructura-del-repositorio)
6. [Presupuesto de memoria y almacenamiento](#6-presupuesto-de-memoria-y-almacenamiento)
7. [Seguridad y Zero Trust](#7-seguridad-y-zero-trust)
8. [Requisitos](#8-requisitos)
9. [Despliegue con un clic](#9-despliegue-con-un-clic)
10. [Endpoints de la API](#10-endpoints-de-la-api)
11. [Limitaciones técnicas](#11-limitaciones-técnicas)
12. [Aviso ético y legal](#12-aviso-ético-y-legal)
13. [Hoja de ruta y escalado futuro](#13-hoja-de-ruta-y-escalado-futuro)
14. [Licencia](#14-licencia)

---

## 1. ¿Qué es ZeroTrace Recon?

ZeroTrace Recon es una plataforma de reconocimiento pasivo (OSINT) pensada para equipos de seguridad defensiva, analistas de Bug Bounty y auditores corporativos. Permite ingresar un dominio autorizado desde un navegador web y obtener, sin escribir comandos ni usar terminal, un informe estructurado con subdominios expuestos, archivos de configuración potencialmente sensibles, endpoints de API y URLs con parámetros GET.

El sistema ejecuta todo el flujo de extremo a extremo desde el navegador: entrada de dominio, recolección pasiva de fuentes públicas, correlación con un modelo de lenguaje local cuantizado (GGUF), visualización de métricas en tiempo real y exportación de resultados en JSON directamente desde el cliente web.

Está construido bajo una filosofía **zero trust**, **aislamiento por contenedores** y **peso mínimo**, ideal para despliegue rápido en plataformas PaaS conectadas a GitHub como Railway, Koyeb o Render.


## 2. Arquitectura de microservicios

El sistema se divide estrictamente en tres contenedores desacoplados que se comunican mediante nombres de servicio DNS internos de Docker Compose:

```mermaid
flowchart TD
    Usuario["Usuario / Navegador"] -->|"HTTPS PaaS"| Core["core-web<br>Puerto 8000"]
    Core -->|"DNS interno"| OSINT["osint-worker<br>Puerto 8001"]
    Core -->|"DNS interno"| AI["ai-engine<br>Puerto 8002"]
    OSINT -->|"HTTPS pasivo"| CRT["crt.sh<br>Certificate Transparency"]
    OSINT -->|"HTTPS pasivo"| WB["Wayback Machine<br>CDX API"]
    AI --> Modelo["Modelo GGUF<br>Qwen2.5-0.5B"]
```

| Servicio | Rol principal | Puerto publicado | Fuente de datos |
|---|---|---|---|
| **core-web** | Orquestador, dashboard, sanitización y exportación JSON | 8000 | OSINT Worker + AI Engine (vía DNS interno) |
| **osint-worker** | Recolector pasivo y clasificación por expresiones regulares | 8001 (interno) | crt.sh + Wayback Machine CDX |
| **ai-engine** | Inferencia local con llama-cpp + modelo GGUF | 8002 (interno) | Modelo cuantizado Qwen2.5-0.5B-Instruct |

**Principios de diseño:**
- **Desacoplamiento estricto:** cada microservicio tiene una responsabilidad única y no comparte estado directo.
- **Red aislada:** solo `core-web` expone tráfico al exterior; `osint-worker` y `ai-engine` son inaccesibles desde Internet.
- **Comunicación interna:** se resuelve por nombres de servicio de Docker Compose, sin configuración manual de red.

## 3. Flujo de trabajo

Todo el proceso se ejecuta sin recargas de página mediante HTMX:

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuario (navegador)
    participant C as Core Web
    participant O as OSINT Worker
    participant A as AI Engine
    U->>+C: Ingresa dominio autorizado y pulsa "Escanear"
    C->>+O: POST /collect {domain}
    O->>CRT: GET crt.sh (Certificate Transparency)
    O->>WB: GET web.archive.org CDX API
    CRT-->>-O: Nombres de certificados
    WB-->>-O: URLs históricas
    O->>-C: JSON clasificado (4 categorías)
    C->>+A: POST /triage {domain, findings}
    A-->>-C: Informe de triage IA
    C-->>-U: Dashboard con métricas, listados y botón Exportar JSON
```

**Pasos del flujo:**
1. El usuario introduce un dominio autorizado en el dashboard.
2. Core valida y sanitiza la entrada (regex de allowlist, escape de HTML).
3. OSINT Worker consulta únicamente **crt.sh** y **Wayback Machine CDX API** (recursos pasivos, sin escaneo intrusivo).
4. Clasifica automáticamente los hallazgos en: subdominios activos, archivos de configuración sensibles, endpoints de API y URLs con parámetros GET.
5. Core envía los hallazgos al AI Engine para generar un informe de triage defensivo.
6. El navegador muestra los resultados, métricas en tiempo real y permite exportar todo en JSON.

## 4. Stack tecnológico

- **Imágenes base:** `python:3.11-alpine` (mínimo, sin herramientas de compilación en capa final).
- **APIs internas:** FastAPI (asíncrono) + Uvicorn.
- **Cliente HTTP:** `httpx` persistente y asíncrono con timeouts controlados.
- **Frontend:** HTMX + Tailwind CSS vía CDN, tipografía Inter, diseño oscuro responsivo (móvil, tablet, PC y laptop).
- **Validación de datos:** Pydantic v2 con tipado estático en todo el código Python.
- **Sanitización:** validación de dominio mediante allowlist y `html.escape` para prevenir XSS reflejado y almacenado.
- **Modelo IA:** `llama-cpp-python` compilado en una sola capa Docker; herramientas de compilación eliminadas tras la instalación; modelo GGUF cuantizado embebido.

## 5. Estructura del repositorio

```
ZeroTrace-Recon/
├── .gitignore
├── LICENSE
├── README.md
├── docker-compose.yml
├── core-web/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── security.py
│       ├── schemas.py
│       └── main.py
│   └── templates/
│       └── index.html
├── osint-worker/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── schemas.py
│       ├── classifiers.py
│       ├── collector.py
│       └── main.py
└── ai-engine/
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── __init__.py
        ├── config.py
        ├── schemas.py
        ├── prompt.py
        ├── inference.py
        └── main.py
```

Cada microservicio vive en su propia carpeta para subir los archivos directamente desde la interfaz web de GitHub.

## 6. Presupuesto de memoria y almacenamiento

| Servicio | Límite de memoria (aprox.) | Notas |
|---|---|---|
| core-web | 128 MB | FastAPI + HTMX + Jinja2, sin Node.js |
| osint-worker | 192 MB | httpx asíncrono, dos APIs externas únicamente |
| ai-engine | 512 MB | llama-cpp-python compilado + modelo GGUF (dominante) |

**Nota sobre los 300 MB:** los servicios de orquestación y recolección cumplen holgadamente el presupuesto. El motor de IA es una excepción deliberada porque requiere un modelo GGUF embebido (Qwen2.5-0.5B Q2_K, ≈180-220 MB). El agregado total supera los 300 MB únicamente por ese componente obligatorio para el informe de triage neuronal. Se puede reemplazar `MODEL_URL` por un modelo más pequeño o apagar el servicio si solo se necesita OSINT pasivo.


## 7. Seguridad y Zero Trust

- **Zero Trust por red:** `osint-worker` y `ai-engine` no publican puertos al exterior; solo son alcanzables desde `core-web` a través de la red interna de Docker Compose.
- **HTTPS obligatorio:** TLS se termina en el PaaS (Railway/Koyeb/Render). El contenedor `core-web` respeta `X-Forwarded-Proto` y redirige a HTTPS si `FORCE_HTTPS=1`.
- **Sin credenciales hardcodeadas:** no hay claves privadas, tokens ni secretos en ninguno de los archivos del repositorio.
- **Entrada validada:** el dominio se valida contra una regex de allowlist; se rechazan esquemas, rutas, puertos, credenciales y localhost.
- **Salida escapada:** todo dato externo renderizado se escapa con `html.escape`, previniendo XSS reflejado y almacenado.
- **Cabeceras de seguridad:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, `Content-Security-Policy`.
- **Ejecución no-root:** todos los contenedores corren como usuario `1000:1000`.
- **Límites de recursos:** `mem_limit` y `cpus` explícitos por contenedor en `docker-compose.yml`.
- **Tiempos de espera:** `httpx` con timeouts controlados (15 s OSINT, 60 s IA) y respuestas de respaldo elegantes si una API externa falla.
- **Egress restringido:** el OSINT worker solo consulta `crt.sh` y `web.archive.org`.

## 8. Requisitos

- Docker y Docker Compose (despliegue local).
- Una cuenta en Railway, Koyeb o Render (despliegue PaaS con un clic).
- Un dominio **autorizado** para auditoría. Esta herramienta no debe usarse contra activos de terceros sin permiso explícito.

## 9. Despliegue con un clic

Los tres PaaS admiten conectar un repositorio de GitHub y desplegar contenedores automáticamente. El usuario final **no usa terminal ni CLI**.

### Opción A: Railway
1. Sube este repositorio a GitHub.
2. En Railway, crea un **New Project → Deploy from GitHub repo** y selecciona el repositorio.
3. Railway detecta `docker-compose.yml` y despliega los tres servicios.
4. Asigna un dominio público; Railway termina TLS automáticamente (HTTPS).
5. Configura variables de entorno si deseas sobrescribir `MODEL_URL`, `FORCE_HTTPS`, `N_THREADS`, etc.
6. Abre la URL del servicio `core-web` y usa el dashboard desde el navegador.

### Opción B: Koyeb
1. Conecta tu cuenta de GitHub en Koyeb.
2. Crea un **App → GitHub deployment** eligiendo el repositorio y la rama `main`.
3. Despliega cada servicio como servicio independiente usando las mismas variables de entorno y red interna.
4. Koyeb proporciona HTTPS por defecto en el dominio asignado.
5. Accede al dashboard web.

### Opción C: Render
1. Conecta el repositorio de GitHub en Render.
2. Crea un **Web Service** desde el repositorio, raíz del proyecto.
3. Render usa `docker-compose.yml` o el `Dockerfile` de `core-web`.
4. Render termina TLS y expone HTTPS automáticamente.
5. Define variables de entorno (`OSINT_WORKER_URL`, `AI_ENGINE_URL`, `FORCE_HTTPS=1`) según la red interna que Render asigne.
6. Abre el dashboard desde el navegador.

> Nota: en los PaaS, los puertos internos `8001` y `8002` **no se exponen al público**; solo `core-web` recibe tráfico público. La comunicación entre servicios usa los nombres DNS internos de Docker Compose.


## 10. Endpoints de la API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | Estado del servicio Core. |
| GET | `/` | Dashboard HTML (HTMX + Tailwind). |
| POST | `/api/scan` | Ejecuta recolección OSINT + triage IA y devuelve fragmento HTML con resultados. |

**Endpoints internos (solo red Docker):**
- `POST http://osint-worker:8001/collect` — recibe `{domain}` y devuelve hallazgos clasificados.
- `POST http://ai-engine:8002/triage` — recibe `{domain, findings}` y devuelve `{report}`.

## 11. Limitaciones técnicas

1. **Incompatibilidad con GitHub Pages:** GitHub Pages solo sirve sitios estáticos y no permite ejecutar contenedores backend, modelos GGUF ni APIs FastAPI. Este sistema requiere un PaaS o servidor con Docker.
2. **Presupuesto de 300 MB:** los servicios de orquestación y recolección caben en pocos decenas de MB, pero el motor de IA incluye un modelo GGUF (Qwen2.5-0.5B Q2_K ≈ 180-220 MB) que supera los 300 MB en el agregado.
3. **Modelo GGUF no incluido en Git:** el archivo `.gguf` no se sube al repositorio (está en `.gitignore`). Se descarga en el build de `ai-engine` mediante `MODEL_URL` o se monta mediante volumen.
4. **Solo reconocimiento pasivo:** no hay escaneo de puertos, fuerza bruta, inyecciones ni interacción directa contra la infraestructura objetivo.
5. **IA local en CPU:** sin GPU, la inferencia es lenta y sensible al contexto (`N_CTX=2048`, `N_THREADS=2`).

## 12. Aviso ético y legal (obligatorio)

**ZERO TRACE RECON está diseñado exclusivamente para:**

- Auditorías de seguridad empresariales **autorizadas por escrito**.
- Investigación defensiva en entornos controlados y de propiedad del auditor.
- Programas legítimos de **Bug Bounty** dentro del alcance (scope) definido por cada programa.

**QUEDA ESTRICTAMENTE PROHIBIDO:**

- Usar esta herramienta contra sistemas, redes o dominios sin autorización expresa del propietario.
- Realizar actividades intrusivas, exploits, inyecciones, fuerza bruta o denegación de servicio.
- Violar leyes locales, nacionales o internacionales, incluyendo acceso no autorizado a sistemas informáticos.

El uso indebido de esta herramienta es responsabilidad exclusiva del operador. Los mantenedores no se hacen responsables de daños, perjuicios o consecuencias legales derivados de un uso no autorizado. Al utilizar este software aceptas estos términos.

## 13. Hoja de ruta y escalado futuro

Sin romper la filosofía minimalista:

1. **Persistencia ligera:** añadir SQLite o un volumen JSON append-only para guardar reportes por dominio.
2. **Autenticación básica:** capa simple (API key en header o Basic Auth sobre HTTPS) delante de `core-web`, sin OAuth ni proveedores de identidad pesados.
3. **Más fuentes pasivas:** incorporar endpoints adicionales manteniendo la regla de solo fuentes pasivas.
4. **Modelo más pequeño o cuantizado extremo:** cambiar a modelos GGUF de <100 MB o usar inferencia remota ligera si el límite de 300 MB es estricto.
5. **Rate limiting:** límite de peticiones por IP o sesión en `core-web` para evitar abuso del dashboard.

## 14. Licencia

MIT License. Véase `LICENSE`.

---

Desarrollado como plataforma de referencia técnica para reclutadores, clientes y equipos de seguridad defensiva. Código modular, tipado y libre de dependencias innecesarias para auditoría rápida.

