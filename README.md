# AulaGest — Sistema de Gestión de Usuarios, Cursos y Matrículas

Aplicación Full-Stack desarrollada para prueba técnica (eTraining) con **FastAPI**, **SQLAlchemy 2.0**, **Alembic**, **MySQL 8.4**, **React + TypeScript** (sin Vite), **Docker Compose** y despliegue automatizado en **AWS EC2** mediante **GitHub Actions + GHCR**.

---

## Tabla de Contenido

1. [Demo en Producción y Credenciales](#1-demo-en-producción-y-credenciales)
2. [Arquitectura y Stack Tecnológico](#2-arquitectura-y-stack-tecnológico)
3. [Modelo Entidad-Relación y Migraciones](#3-modelo-entidad-relación-y-migraciones)
4. [Estructura del Proyecto](#4-estructura-del-proyecto)
5. [Control de Acceso por Roles (RBAC) y Endpoints](#5-control-de-acceso-por-roles-rbac-y-endpoints)
6. [Ejecución Local y Despliegue CI/CD en AWS EC2](#6-ejecución-local-y-despliegue-cicd-en-aws-ec2)
7. [Proceso de Desarrollo Fase por Fase y Tiempo Invertido](#7-proceso-de-desarrollo-fase-por-fase-y-tiempo-invertido)
8. [Declaración de Uso de Inteligencia Artificial](#8-declaración-de-uso-de-inteligencia-artificial)
9. [Decisiones Técnicas y Preguntas de Sustentación](#9-decisiones-técnicas-y-preguntas-de-sustentación)

---

## 1. Demo en Producción y Credenciales

### Links de acceso en producción (AWS EC2 — `18.222.222.181`)

| Servicio | URL en Producción | Descripción |
| :--- | :--- | :--- |
| **Aplicación Web (AulaGest)** | [http://18.222.222.181](http://18.222.222.181) | Interfaz principal React + TypeScript |
| **Inicio de Sesión** | [http://18.222.222.181/login](http://18.222.222.181/login) | Login JWT con accesos rápidos de prueba por rol |
| **Swagger UI (API Docs)** | [http://18.222.222.181/docs](http://18.222.222.181/docs) | Documentación interactiva de FastAPI (soporta `Authorize` Bearer) |
| **ReDoc (API Docs)** | [http://18.222.222.181/redoc](http://18.222.222.181/redoc) | Documentación de referencia de la API |
| **OpenAPI Schema (JSON)** | [http://18.222.222.181/openapi.json](http://18.222.222.181/openapi.json) | Especificación OpenAPI 3.1 generada automáticamente |
| **Base API REST** | `http://18.222.222.181/api/v1` | Endpoint base para Postman / Insomnia / cURL |

### Cuentas de prueba precargadas (seeders idempotentes)

| Rol | Correo | Contraseña | Vistas y permisos principales |
| :--- | :--- | :--- | :--- |
| **ADMIN** | `admin@sistema.com` | `Admin1234!` | Control total: CRUD de cursos (con asignación de profesor), usuarios (todos los roles + matrícula directa), inscripciones y vista **Reportes SQL** (`/reports`). |
| **COORDINADOR** | `coordinador@sistema.com` | `Coord1234!` | CRUD de cursos e inscripciones; gestión de usuarios sin crear/editar/eliminar cuentas `ADMIN`. |
| **PROFESOR** | `profesor@sistema.com` | `Profe1234!` | Vista *Mis cursos asignados* y *Estudiantes en mis cursos* para actualizar estados (`INSCRITO`, `APROBADO`, `RECHAZADO`, `CERTIFICADO`). |
| **ESTUDIANTE** | `estudiante@sistema.com` | `Estud1234!` | Vista *Catálogo de cursos* (botón *Inscribirme* en 1 clic) y *Mis inscripciones* (cancelación permitida solo mientras esté en `INSCRITO`). |

---

## 2. Arquitectura y Stack Tecnológico

| Capa | Tecnología | Decisiones clave |
| :--- | :--- | :--- |
| **Backend** | Python 3.14, FastAPI, Uvicorn | API REST versionada (`/api/v1`), manejadores globales de excepciones de dominio (`400`, `401`, `403`, `404`, `409`) y CORS configurable. |
| **Persistencia y ORM** | SQLAlchemy 2.0, Alembic, PyMySQL, MySQL 8.4 | Modelos declarativos tipados (`Mapped`, `mapped_column`), migraciones versionadas y seeders idempotentes (`INSERT IGNORE`). |
| **Seguridad** | PyJWT (`HS256`), `pwdlib[argon2]`, `HTTPBearer` | Contraseñas hasheadas con Argon2id, tokens JWT con expiración (`exp`) y control de permisos por rol (RBAC). |
| **Frontend** | React 18, TypeScript (`strict: true`), React Router v6, Axios (`react-scripts`) | Sin Vite; diseño basado en el sistema **AulaGest** con variables CSS puras, interceptores JWT y guardas `ProtectedRoute` + `RoleRoute`. |
| **Contenedores y CI/CD** | Docker, Docker Compose, Nginx, GitHub Actions, GHCR, AWS EC2 | Nginx sirve la SPA en puerto 80 y proxea `/api/`, `/docs` y `/openapi.json` hacia FastAPI; MySQL y FastAPI permanecen aislados en red privada Docker. |

---

## 3. Modelo Entidad-Relación y Migraciones

```mermaid
erDiagram
    roles ||--o{ users : "1:N"
    modalities ||--o{ courses : "1:N"
    users ||--o{ courses : "1:N (teacher_id)"
    users ||--o{ user_course : "1:N"
    courses ||--o{ user_course : "1:N"
    inscription_status ||--o{ user_course : "1:N"

    roles {
        int id PK
        varchar name UK
        datetime created_at
        datetime updated_at
    }
    users {
        int id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        varchar password_hash
        datetime verified_email_at
        int role_id FK
        datetime created_at
        datetime updated_at
    }
    modalities {
        int id PK
        varchar name UK
        datetime created_at
        datetime updated_at
    }
    courses {
        int id PK
        varchar name
        int modality_id FK
        int teacher_id FK
        int duration
        int quota
        datetime created_at
        datetime updated_at
    }
    inscription_status {
        int id PK
        varchar name UK
        datetime created_at
        datetime updated_at
    }
    user_course {
        int id PK
        int user_id FK
        int course_id FK
        int inscription_status_id FK
        datetime created_at
        datetime updated_at
    }
```

### Historial de Migraciones Alembic (`Backend/alembic/versions/`)
1. **`3f13e83864f5`** — Creación de las 6 tablas base del MER (`roles`, `users`, `modalities`, `courses`, `inscription_status`, `user_course`).
2. **`a76cec1d1a7c`** — Incorporación de `password_hash` (`VARCHAR(255) NOT NULL`) en `users` para autenticación JWT.
3. **`6c208c253805`** — Incorporación de `teacher_id` (`INTEGER NULL`, FK `fk_courses_teacher_id_users` → `users.id ON DELETE SET NULL`) en `courses` para asignar profesor titular y habilitar la vista docente sobre sus propios cursos.

### Consultas SQL de Reporte (MySQL 8.4)

#### Contar los cursos por modalidad
Se uso `LEFT JOIN` desde `modalities` para incluir también modalidades con `0` cursos:
```sql
SELECT
    m.id AS modality_id,
    m.name AS modality,
    COUNT(c.id) AS total_courses
FROM modalities m
LEFT JOIN courses c ON c.modality_id = m.id
GROUP BY m.id, m.name
ORDER BY total_courses DESC, m.name ASC;
```

#### Contar los inscritos en cursos agrupados por modalidad
```sql
SELECT
    m.id AS modality_id,
    m.name AS modality,
    COUNT(uc.id) AS total_enrollments
FROM modalities m
LEFT JOIN courses c ON c.modality_id = m.id
LEFT JOIN user_course uc ON uc.course_id = c.id
GROUP BY m.id, m.name
ORDER BY total_enrollments DESC, m.name ASC;
```

#### Contar los estudiantes por estado de matrícula en cada curso
Se uso `CROSS JOIN` entre `courses` e `inscription_status` + `LEFT JOIN` hacia `user_course` para que, si un curso no tiene matrículas, igualmente muestre los 4 estados con `total_students = 0`:
```sql
SELECT
    c.id AS course_id,
    c.name AS course_name,
    s.name AS inscription_status,
    COUNT(uc.user_id) AS total_students
FROM courses c
CROSS JOIN inscription_status s
LEFT JOIN user_course uc
    ON uc.course_id = c.id
   AND uc.inscription_status_id = s.id
GROUP BY c.id, c.name, s.id, s.name
ORDER BY c.id ASC, s.id ASC;
```

---

## 4. Estructura del Proyecto

```text
Prueba/
├── .github/workflows/ci-cd.yml        # Pipeline CI (Backend/Frontend) -> GHCR -> Deploy EC2
├── scripts_db/seeders.sql             # Seeders idempotentes (catálogos, 4 roles y 2 cursos)
├── scripts_deploy/setup_ec2.sh        # Inicialización única de EC2 (Docker, Compose y 2 GB swap)
├── compose.yml                        # Entorno local (MySQL :3306, FastAPI :8000, Nginx :3000)
├── compose.prod.yml                   # Producción EC2 (solo Nginx :80 público; BD y API internos)
├── .env.example                       # Plantilla de variables de entorno (sin secretos)
├── Backend/
│   ├── Dockerfile                     # Imagen python:3.14-slim con usuario no-root
│   ├── entrypoint.py                  # Secuencia: Alembic upgrade -> seeders.sql -> Uvicorn
│   ├── alembic.ini & alembic/         # Configuración y migraciones versionadas
│   ├── main.py                        # App FastAPI, CORS y manejadores globales de excepciones
│   ├── requirements.txt               # Dependencias directas del backend
│   └── src/
│       ├── config/                    # Settings (.env + override DB_HOST), sesión DB y seguridad JWT/Argon2
│       ├── models/                    # 6 entidades SQLAlchemy 2.0 + ModelBase
│       ├── dto/                       # DTOs Pydantic v2 agrupados en course_dto/ y user_dto/
│       ├── repositories/              # BaseRepository genérico + 6 repositorios específicos
│       ├── services/                  # Excepciones de dominio, interfaces/ (ABC) e impl/ (ServiceImpl)
│       └── routers/                   # Controladores REST + dependencies.py (DI, JWT y require_roles)
└── Frontend/
    ├── Dockerfile                     # Build multi-stage (node:20-alpine -> nginx:alpine)
    ├── nginx.conf                     # SPA fallback + reverse proxy (/api/, /docs, /openapi.json)
    ├── package.json & tsconfig.json   # React 18 + TypeScript estricto (sin Vite)
    └── src/
        ├── api/httpClient.ts          # Instancia Axios + interceptores Bearer y 401
        ├── context/ & hooks/          # AuthContext (validación con /auth/me) y useAuth
        ├── types/ & utils/            # Interfaces TS, tokenStorage, formatters y permisos por rol
        ├── services/                  # Servicios HTTP (auth, catalog, user, course, enrollment)
        ├── components/                # MainLayout, ProtectedRoute, RoleRoute, Badge, AlertBanner
        ├── routes/AppRouter.tsx       # Definición de rutas protegidas y por rol
        └── pages/                     # LoginPage, CoursesPage, UsersPage, EnrollmentsPage y ReportsPage (Admin)
```

---

## 5. Control de Acceso por Roles (RBAC) y Endpoints

Todas las rutas bajo `/api/v1` requieren token JWT (`Authorization: Bearer <token>`), excepto `POST /api/v1/auth/login` y `GET /`.

| Recurso / Endpoint | `ADMIN` | `COORDINADOR` | `PROFESOR` | `ESTUDIANTE` |
| :--- | :---: | :---: | :---: | :---: |
| `POST /api/v1/auth/login`, `GET /auth/me`, `POST /auth/logout` | Permitido | Permitido | Permitido | Permitido |
| `GET /api/v1/roles/`, `/modalities/`, `/inscription-statuses/` | Lectura | Lectura | Lectura | Lectura |
| `POST/PUT/DELETE /api/v1/roles/*` | Total | `403` | `403` | `403` |
| `POST/PUT/DELETE /api/v1/modalities/*`, `/inscription-statuses/*` | Total | Total | `403` | `403` |
| `GET /api/v1/users/` | Todos | Todos | `403` | `403` |
| `POST/PUT /api/v1/users/` | Cualquier rol | Sin crear/editar `ADMIN` | `403` | `403` |
| `DELETE /api/v1/users/{id}` | Sí (no a sí mismo) | `403` | `403` | `403` |
| `GET /api/v1/courses/` (`?modality_id=`, `?teacher_id=`, `?mine=true`) | Todos | Todos | Propios (`?mine=true`) / Todos | Catálogo |
| `POST/PUT/DELETE /api/v1/courses/*` | Total | Total | `403` | `403` |
| `GET /api/v1/enrollments/` | Todas | Todas | `403` | `403` |
| `GET /api/v1/enrollments/my` | Propias | Propias | Propias | Propias |
| `GET /api/v1/enrollments/course/{id}` | Cualquiera | Cualquiera | Solo cursos asignados | `403` |
| `POST /api/v1/enrollments/` | Cualquiera | Cualquiera | `403` | Auto-matrícula en `INSCRITO` |
| `PUT /api/v1/enrollments/{id}` | Total | Total | Solo estado en sus cursos | `403` |
| `DELETE /api/v1/enrollments/{id}` | Cualquiera | Cualquiera | `403` | Solo propia si está en `INSCRITO` |
| `GET /api/v1/reports/*` (cursos/inscritos por modalidad y estudiantes por estado) | Total | `403` | `403` | `403` |

---

## 6. Ejecución Local y Despliegue CI/CD en AWS EC2

### Opción A: Ejecutar todo con Docker Compose (recomendado)
1. Copia la plantilla de variables de entorno y completa tus claves:
   ```bash
   cp .env.example .env
   ```
2. Levanta los 3 servicios (MySQL 8.4 + FastAPI con migraciones/seeders automáticos + Frontend Nginx):
   ```bash
   docker compose up --build -d
   ```
3. Accede a:
   - Frontend: `http://localhost:3000`
   - Swagger API: `http://localhost:8000/docs` (o `http://localhost:3000/docs`)

### Opción B: Arquitectura CI/CD en Producción (AWS EC2)
```mermaid
flowchart LR
    Push["git push a main"] --> CI["GitHub Actions: ci-backend + ci-frontend"]
    CI --> Build["Build & Push Docker (linux/amd64)"]
    Build --> GHCR["GitHub Container Registry (ghcr.io)"]
    Build --> Deploy["Deploy SSH a AWS EC2"]
    Deploy --> EC2["EC2 Ubuntu (compose.prod.yml): Nginx :80 -> FastAPI -> MySQL"]
```

- **Preparación única en EC2:** ejecutar `scripts_deploy/setup_ec2.sh` (instala Docker, Compose plugin y swap de 2 GB).
- **Secrets en GitHub Actions:** `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`, `ENV_FILE` y permiso *Read and write* en Actions para publicar/descargar en `ghcr.io`.
- **Seguridad en producción:** en `compose.prod.yml` solo el puerto `80` queda expuesto en el Security Group; `3306` y `8000` operan exclusivamente dentro de la red puente interna de Docker.

---

## 7. Proceso de Desarrollo Fase por Fase y Tiempo Invertido

El proyecto se construyó de manera incremental en 8 fases verificadas paso a paso a lo largo de dos sesiones de trabajo (noche del 27 de noviembre y mañana/mediodía del 28 de noviembre). Los tiempos reflejan **trabajo efectivo realista** (omitiendo el descanso nocturno y pausas breves), respaldados por las marcas de tiempo del historial de commits en `main`:

| Fase | Descripción y entregables | Commits clave | Tiempo activo |
| :--- | :--- | :--- | :---: |
| **Fase 1** | Estructura de carpetas CRUD, Docker Compose con MySQL 8.4, configuración `.env` con Pydantic Settings y prueba de conexión `SELECT 1`. | `b5068fd`, `a99a94f`, `a9812f8` | `55 min` |
| **Fase 2** | Implementación de los 6 modelos SQLAlchemy 2.0 con relaciones 1:N, resolución de conflicto de dependencias en Alembic (`uliweb-alembic`) y migración inicial V1. | `0731e0b`, `c1267ee`, `cd4aa70` | `45 min` |
| **Fase 3** | Capa de repositorios (`BaseRepository` + paginación), DTOs Pydantic v2, servicios con Inversión de Dependencias (`ABC` + `ServiceImpl`), controladores REST y reorganización en `Backend/`. | `1b8c5fc`, `b40a4cf`, `acd0fab`, `59d956e`, `56f3826`, `840f771` | `1 h 30 min` |
| **Fase 4** | Dockerización del backend (`python:3.14-slim`), `entrypoint.py` con orden automático *migraciones → seeders idempotentes → Uvicorn* y preparación base de `Frontend/` en React + TS (eliminando Vite). | `babe0a9`, `a90e12e` | `1 h 35 min` |
| **Fase 5** | Módulo de autenticación JWT (`PyJWT`, `pwdlib[argon2]`), migración V2 (`password_hash` en `users`), `/auth/login`, `/auth/me`, `/auth/logout`, protección de rutas, CORS, seeder admin y reorganización de `dto/`. | `bc12819`, `f4d910c`, `fa35747`, `f80ad1e`, `4f515fc`, `fd19fde` | `1 h 55 min` |
| **Fase 6** | Auditoría de seguridad del backend (`role_router.py`), migración V3 (`teacher_id` en `courses`), RBAC completo (`403 Forbidden`), seeders de los 4 roles, Frontend completo **AulaGest** con vistas por rol y contenedor Nginx. | `32a3287`..`35f4421`, `32dcef7`..`5d20be4` | `1 h 10 min` |
| **Fase 7** | Aprovisionamiento de AWS EC2 (`t3.small`), `compose.prod.yml`, `setup_ec2.sh`, pipeline `.github/workflows/ci-cd.yml` (CI + GHCR + Deploy SSH), corrección SSH/CRLF y verificación en producción (`18.222.222.181`). | `90bf401`, `2fa3295` | `50 min` |
| **Fase 8** | Documentación integral en `README.md`, declaración de uso de IA, matriz RBAC y preparación de sustentación técnica. | Commit de documentación | `15 min` |
| **Total** | **Tiempo efectivo acumulado (8 fases, 2 sesiones)** | `b5068fd` → cierre | **`8 h 55 min` (≈ 9 h)** |

---

## 8. Declaración de Uso de Inteligencia Artificial

### Herramientas utilizadas y tareas asistidas
- **Google Antigravity (Gemini):** asistencia en generación de boilerplate estructurado (modelos, repositorios, DTOs, servicios con DIP, vistas React/TypeScript), diagnóstico de errores de entorno/Alembic/Docker, auditoría de rutas protegidas y redacción de configuraciones de infraestructura (`Dockerfile`, `nginx.conf`, `compose.prod.yml`, GitHub Actions).
- **Google Stitch:** generación de prototipos visuales y sistema de diseño inicial (**AulaGest**: paleta verde petróleo, tipografía y layouts de referencia para Login, Usuarios, Cursos e Inscripciones).

### Respuestas o salidas de IA que se corrigieron o descartaron (y por qué)
1. **Descarte de Vite en el scaffold inicial de Frontend:** la IA generó inicialmente la carpeta `Frontend/` con Vite (`vite.config.ts`, `main.tsx`, `VITE_API_URL`). Se descartó y eliminó por completo para cumplir la restricción de la prueba técnica de trabajar únicamente con **React y TypeScript** (`react-scripts` + `tsconfig.json` estándar).
2. **Adaptación de las plantillas generadas por Stitch al MER real:** el HTML generado por Stitch incluía campos inexistentes en la base de datos (`Código` en cursos y un solo campo `Nombre completo` en usuarios) y omitía `modality_id`, `duration`, `phone` e `inscription_status_id`. Se reescribieron los formularios y tablas en React + TypeScript para alinearlos 1:1 con el MER, se añadió la matrícula directa en el formulario de creación de usuarios y se diseñó la migración real `teacher_id` en `courses` para asignar profesores titulares.
3. **Corrección del flujo de seeders en Docker (`compose.yml` → `entrypoint.py`):** montar `seeders.sql` en `/docker-entrypoint-initdb.d/` de MySQL fallaba en volúmenes nuevos porque se ejecutaba antes de que Alembic creara las tablas (y no era idempotente al reiniciar). Se movió la carga a `Backend/entrypoint.py` inmediatamente después de `alembic upgrade head`, usando `INSERT IGNORE INTO` y sentencias `NOT EXISTS`.
4. **Cierre de brecha JWT en `role_router.py` y aplicación de RBAC:** al auditar el esquema OpenAPI se detectó que `Depends(get_current_user)` había quedado solo en `GET /roles/`, dejando `POST`, `PUT` y `DELETE` sin autenticación. Se movió la dependencia al `APIRouter` y se implementó RBAC granular (`require_roles` + `403 Forbidden`) en todos los controladores.
5. **Correcciones en el pipeline CI/CD (`.github/workflows/ci-cd.yml`):** se corrigió el nombrado de etiquetas Docker en GHCR forzando minúsculas (`tr '[:upper:]' '[:lower:]'`, ya que el usuario de GitHub contiene mayúsculas y Docker las rechaza), se añadieron permisos explícitos `packages: read` en el job de deploy y se limpió el formato Windows CRLF (`tr -d '\r'`) sobre `EC2_SSH_KEY` y `ENV_FILE` para evitar el error `error in libcrypto` de OpenSSH en Ubuntu.

### Verificación y control del código entregado
Cada módulo generado o asistido por IA fue revisado línea por línea y verificado mediante pruebas reales: smoke tests en memoria (SQLite) para repositorios, DTOs y reglas de negocio, compilación estricta de TypeScript (`CI=true npm run build`), pruebas de autorización por rol (`200`/`201`/`204`/`401`/`403`) contra los contenedores locales y verificación end-to-end sobre la IP pública de AWS EC2.

---

## 9. Decisiones Técnicas y Preguntas de Sustentación

### 1. ¿Qué patrón usaste para el servicio de matrículas y qué alternativa descartaste?
Se utilizó **Arquitectura en Capas** con **Repository Pattern** y **Service Layer aplicando Inversión de Dependencias (DIP)**: el router (`course_user_router.py`) depende exclusivamente de la interfaz abstracta `CourseUserService` (`ABC`), mientras `CourseUserServiceImpl` recibe sus 4 repositorios por constructor e implementa las reglas de negocio (existencia de usuario/curso/estado, prevención de matrícula duplicada y validación de cupo `quota`), lanzando excepciones de dominio desacopladas de HTTP.
Se descartó el enfoque **Transaction Script / lógica directa en los routers** (que acopla reglas de negocio a FastAPI y dificulta pruebas unitarias y reutilización) y arquitecturas pesadas como **CQRS / Hexagonal estricta**, que resultarían en sobre-ingeniería para este alcance.

### 2. ¿Cómo se valida el JWT en una ruta protegida, en backend y en frontend?
- **Backend:** la dependencia `get_current_user` (inyectada vía `Depends` en cada `APIRouter`) extrae el token del header `Authorization: Bearer <token>` con `HTTPBearer()`, verifica firma, algoritmo `HS256` y expiración `exp` con `PyJWT` (`decode_jwt`), y consulta el usuario en MySQL por `sub` (`user_id`). Si falla o no existe el usuario, responde `401 Unauthorized`; luego `require_roles` y las reglas de propiedad validan el rol y responden `403 Forbidden` si no tiene permisos.
- **Frontend:** `httpClient.ts` (Axios) adjunta automáticamente `Authorization: Bearer <token>` desde `localStorage`/`sessionStorage` en cada request. `AuthContext.tsx` valida la sesión al iniciar contra `GET /api/v1/auth/me`, `ProtectedRoute` y `RoleRoute` restringen las vistas, y el interceptor de respuesta limpia el token y redirige a `/login` ante cualquier `401`.

### 3. ¿Qué devuelve la consulta de estudiantes por estado si un curso no tiene matrículas?
- **En la consulta SQL (Sección 3):** al usar `courses CROSS JOIN inscription_status LEFT JOIN user_course`, un curso sin matrículas **no desaparece del reporte**, sino que devuelve **4 filas** (una por cada estado: `INSCRITO`, `APROBADO`, `RECHAZADO`, `CERTIFICADO`) con `total_students = 0` *(a diferencia de un `INNER JOIN`, que devolvería 0 filas para ese curso)*.
- **En la API REST:** si el curso existe pero no tiene matrículas, `GET /api/v1/enrollments/course/{course_id}` devuelve **`200 OK` con `[]`** (colección vacía válida); si el `course_id` no existe, devuelve **`404 Not Found`**.

### 4. ¿Qué parte generada por IA modificaste y qué corregiste?
Documentado en detalle en la [Sección 8 (Declaración de Uso de IA)](#8-declaración-de-uso-de-inteligencia-artificial): eliminación de Vite para usar React + TS puro, adaptación de las plantillas de Stitch al MER real (y creación de la migración `teacher_id`), reubicación de seeders a `entrypoint.py` con `INSERT IGNORE`, corrección del agujero JWT en `role_router.py` + RBAC en todos los routers, y corrección de minúsculas GHCR y limpieza CRLF en el pipeline de GitHub Actions.

### 5. ¿Qué revisarías primero si el servicio de cursos cae en producción?
Seguiría un diagnóstico ordenado de afuera hacia adentro en la instancia EC2:
1. **Estado de contenedores:** `docker compose -f compose.prod.yml ps` para detectar si `backend_crud`, `db_crud` o `frontend_crud` están caídos, reiniciándose o terminados por memoria (`OOMKilled` / Exit 137).
2. **Logs de aplicación y proxy:** `docker logs backend_crud --tail 100` (trazas de FastAPI/SQLAlchemy, fallos en migraciones o errores `500`) y `docker logs frontend_crud --tail 50` (errores `502`/`504` en Nginx).
3. **Salud de MySQL y esquema:** `docker logs db_crud --tail 50`, verificar estado `healthy`, migración activa (`alembic current`) y validez de `~/aulagest/.env`.
4. **Recursos del servidor:** `df -h` (espacio en disco), `free -h` (RAM y swap) y `docker stats --no-stream`.
5. **Aislamiento y mitigación:** probar `curl -i http://localhost/openapi.json` y `/api/v1/courses/` dentro de la EC2 para separar problemas de red/Security Group vs fallo de código; si se originó tras un deploy reciente, ejecutar rollback inmediato a la imagen etiquetada con el `SHA` anterior en `ghcr.io`.
