# LegalLens — Sistema de Auditoría Inteligente de Contratos

Sistema completo de análisis legal de contratos mediante Inteligencia Artificial.
Detecta automáticamente cláusulas abusivas e irregularidades legales en contratos
de alquiler y acuerdos de confidencialidad (NDA).

---

## Índice

1. [Qué es LegalLens](#qué-es-legallens)
2. [Arquitectura del sistema](#arquitectura-del-sistema)
3. [Tecnologías utilizadas](#tecnologías-utilizadas)
4. [Estructura del proyecto](#estructura-del-proyecto)
5. [Guía de inicio rápido](#guía-de-inicio-rápido)
6. [Variables de entorno](#variables-de-entorno)
7. [Esquema de clases POO](#esquema-de-clases-poo)
8. [Flujo de datos](#flujo-de-datos)
9. [Pantallas de la aplicación](#pantallas-de-la-aplicación)
10. [Dataset de pruebas](#dataset-de-pruebas)
11. [Comandos útiles](#comandos-útiles)

---

## Qué es LegalLens

LegalLens es una plataforma web para abogados que permite:

- Subir contratos en PDF y analizarlos automáticamente
- Detectar cláusulas abusivas usando un Agente de IA especializado
- Extraer datos clave como firmantes, DNI, fechas e importes
- Generar informes de auditoría con nivel de riesgo y alertas detalladas
- Gestionar el historial de contratos analizados desde un panel privado

Tipos de contrato soportados:

- Contrato de Alquiler — Valida contra la Ley de Arrendamientos Urbanos (LAU 29/1994)
- Acuerdo de Confidencialidad NDA — Valida contra el Código Civil y la Ley 1/2019

---

## Arquitectura del Sistema

LegalLens sigue una arquitectura de microservicios con 4 contenedores Docker:

 INTERNET
                    |
                    v
          [ nginx-proxy ]   Puerto 80 - único punto de entrada
                    |
      .-------------+-------------.
      |                           |
      v                           v
[ backend-django ] [ ai-engine ]
Django + Gunicorn <--> FastAPI + Uvicorn
Puerto 8080 Puerto 8000
|
v
[ db-legal ]
PostgreSQL 16
Puerto 5432

text


Responsabilidades:

- nginx-proxy: Proxy inverso y punto de entrada único
- backend-django: Panel web, autenticación y gestión de datos
- ai-engine: Extracción de texto, lógica POO y Agente de IA
- db-legal: Persistencia de usuarios, contratos y resultados

---

## Tecnologías Utilizadas

Backend:
- Django 5.1 con Gunicorn
- FastAPI con Uvicorn
- PostgreSQL 16

Inteligencia Artificial:
- Google Gemini (configurado en este proyecto)
- Compatible también con OpenAI y Ollama
- PyPDF2 para extracción de texto de PDFs
- Pydantic para validación de datos

Infraestructura:
- Docker y Docker Compose
- Nginx como proxy inverso

Frontend:
- Django Templates
- Bootstrap 5

---

## Estructura del Proyecto
legalLens/
├── docker-compose.yml
├── .env <- NO se sube a Git
├── .env.example <- Plantilla sin claves reales
├── .gitignore
├── README.md
│
├── backend/
│ ├── Dockerfile
│ ├── requirements.txt
│ ├── manage.py
│ ├── config/
│ │ ├── settings.py
│ │ ├── urls.py
│ │ ├── wsgi.py
│ │ └── asgi.py
│ ├── auditor/
│ │ ├── models.py
│ │ ├── views.py
│ │ ├── urls.py
│ │ ├── forms.py
│ │ ├── admin.py
│ │ ├── services.py
│ │ └── templates/
│ │ ├── base.html
│ │ ├── registration/
│ │ │ ├── login.html
│ │ │ └── register.html
│ │ └── auditor/
│ │ ├── dashboard.html
│ │ ├── upload.html
│ │ └── report.html
│ └── static/
│ └── css/
│ └── styles.css
│
├── ai_engine/
│ ├── Dockerfile
│ ├── requirements.txt
│ ├── main.py
│ ├── contracts/
│ │ ├── base.py
│ │ ├── alquiler.py
│ │ └── nda.py
│ ├── agents/
│ │ └── legal_agent.py
│ ├── services/
│ │ └── pdf_extractor.py
│ └── schemas/
│ └── models.py
│
├── nginx/
│ └── nginx.conf
│
└── dataset/
├── alquiler_legal.pdf
├── alquiler_trampa.pdf
├── nda_legal.pdf
└── nda_trampa.pdf

text


---

## Guía de Inicio Rápido

Prerrequisitos:
- Docker Desktop instalado y corriendo
- Una API Key de Google Gemini, OpenAI u Ollama instalado

Paso 1 - Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/legalLens.git
cd legalLens
Paso 2 - Configurar las variables de entorno

Bash

cp .env.example .env
Edita el archivo .env con tus valores. Como mínimo necesitas:

text

POSTGRES_PASSWORD=una_contraseña_segura
DJANGO_SECRET_KEY=una_clave_larga_y_aleatoria
LLM_PROVIDER=gemini
GEMINI_API_KEY=tu_clave_de_google
Paso 3 - Levantar el sistema

Bash

docker-compose up --build
La primera vez tarda unos minutos. Cuando veas estos mensajes, todo está listo:

text

backend-django  | Booting worker with pid...
ai-engine       | Uvicorn running on http://0.0.0.0:8000
nginx-proxy     | Configuration complete; ready for start up
Paso 4 - Crear el superusuario (solo la primera vez)

Bash

docker exec -it backend-django python manage.py createsuperuser
Paso 5 - Acceder a la aplicación

text

http://localhost          -> Aplicación principal
http://localhost/admin    -> Panel de administración
http://localhost/docs     -> Documentación API FastAPI
Paso 6 - Flujo de uso

Ve a http://localhost/registro y crea una cuenta
Inicia sesión con tus credenciales
Haz clic en Subir Nuevo Contrato
Selecciona un PDF, el cliente y el tipo de contrato
El sistema analiza automáticamente y muestra el informe
Variables de Entorno
El archivo .env.example contiene todas las variables necesarias sin valores reales:

env

# BASE DE DATOS
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=

# DJANGO
DJANGO_SECRET_KEY=
DEBUG=True

# FASTAPI
FASTAPI_URL=http://ai-engine:8000

# IA / LLM
# Opciones: openai | ollama | gemini
LLM_PROVIDER=

# Si usas OpenAI:
OPENAI_API_KEY=

# Si usas Gemini (recomendado):
GEMINI_API_KEY=
GEMINI_MODEL=

# Si usas Ollama:
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=
Importante: Nunca subas el archivo .env real a Git. Solo .env.example va al repositorio.

Esquema de Clases POO
Se implementa el Patrón Template Method para gestionar distintos tipos de contrato
sin duplicar código ni usar bloques if/elif.

text

Contrato (clase abstracta)
    |
    |-- ejecutar_auditoria()         <- Template Method, flujo común
    |-- construir_prompt_completo()  <- Método común a todos
    |-- _get_tipo()                  <- Abstracto, cada hijo lo implementa
    |-- obtener_prompt_especifico()  <- Abstracto, cada hijo lo implementa
    |-- obtener_leyes_aplicables()   <- Abstracto, cada hijo lo implementa
         |
         .-----------.
         |           |
ContratoAlquiler   ContratoNDA
Valida LAU:        Valida CC:
- Fianzas          - Duraciones perpetuas
- Reparaciones     - Penalizaciones excesivas
- Duración mínima  - Unilateralidad
La clase base define el esqueleto del algoritmo en ejecutar_auditoria().
Este método siempre sigue el mismo orden: construir el prompt, llamar a la IA
y devolver el resultado. Lo que cambia entre tipos de contrato son las reglas
legales, que cada subclase implementa en sus métodos abstractos.

También se aplica el patrón Factory Method para decidir qué clase instanciar:

Python

CONTRATO_CLASSES = {
    'alquiler': ContratoAlquiler,
    'nda': ContratoNDA,
}
Para añadir un nuevo tipo de contrato solo hay que añadir una línea al
diccionario y crear la clase. No hay que modificar el código existente.

Principios SOLID aplicados:

Single Responsibility: cada clase tiene una única responsabilidad
Open/Closed: abierto a extensión sin modificar lo existente
Liskov Substitution: ContratoAlquiler y ContratoNDA son intercambiables
Dependency Inversion: ejecutar_auditoria recibe el agente como parámetro
Flujo de Datos
text

1.  Usuario sube PDF en /subir/
2.  Django guarda el archivo y crea el registro (estado: pendiente)
3.  Django llama a FastAPI enviando el PDF por HTTP
4.  FastAPI extrae el texto del PDF con PyPDF2
5.  El Factory Method instancia la clase correcta (Alquiler o NDA)
6.  El Template Method construye el prompt con las reglas legales
7.  El Agente IA envía el prompt a Gemini/OpenAI/Ollama
8.  La IA devuelve un JSON con entidades, alertas y nivel de riesgo
9.  Django guarda el resultado en PostgreSQL
10. El usuario ve el informe con las banderas rojas detectadas
Pantallas de la Aplicación
/login/ -> Acceso al sistema
/registro/ -> Crear cuenta de abogado
/ -> Dashboard con listado y estadísticas
/subir/ -> Formulario de carga de PDF
/informe/id/ -> Resultado detallado del análisis
/admin/ -> Panel del Socio Senior con estadísticas globales
/docs -> Documentación interactiva de la API
Dataset de Pruebas
La carpeta dataset/ contiene contratos de ejemplo para probar el sistema:

alquiler_legal.pdf -> Contrato de alquiler correcto que cumple la LAU
alquiler_trampa.pdf -> Contrato con fianza ilegal y cláusulas abusivas
nda_legal.pdf -> Acuerdo de confidencialidad equilibrado y legal
nda_trampa.pdf -> NDA con duración perpetua y multas desproporcionadas
Comandos Útiles
Levantar el sistema:

Bash

docker-compose up --build
Levantar en segundo plano:

Bash

docker-compose up -d
Ver logs en tiempo real:

Bash

docker-compose logs -f
Ver logs de un servicio concreto:

Bash

docker-compose logs -f backend-django
docker-compose logs -f ai-engine
Parar el sistema:

Bash

docker-compose down
Crear superusuario:

Bash

docker exec -it backend-django python manage.py createsuperuser
Aplicar migraciones:

Bash

docker exec -it backend-django python manage.py migrate
Verificar que FastAPI responde:

Bash

curl http://localhost/api/health
Notas de Desarrollo
Sin API Key el sistema funciona en modo simulación con respuestas de ejemplo
El timeout máximo por análisis es de 120 segundos
El tamaño máximo de PDF es 15MB
Solo se analizan los primeros 8.000 caracteres del contrato
Desarrollado como proyecto final de especialización en Python






