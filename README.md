# LegalLens — Sistema de Auditoría Inteligente de Contratos

Sistema de análisis legal de contratos mediante Inteligencia Artificial.
Detecta automáticamente cláusulas abusivas e irregularidades en contratos
de alquiler y acuerdos de confidencialidad (NDA).

---

## Qué es LegalLens

Plataforma web diseñada para abogados que permite subir contratos en PDF
y obtener una auditoría automática con Inteligencia Artificial.

Funcionalidades principales:
- Subir contratos en PDF y analizarlos automáticamente
- Detectar cláusulas abusivas con un Agente de IA especializado
- Extraer datos clave: firmantes, DNI, fechas e importes
- Generar informes con nivel de riesgo y alertas detalladas
- Panel privado para gestionar el historial de contratos

Tipos de contrato soportados:
- Contrato de Alquiler: valida contra la Ley de Arrendamientos Urbanos (LAU 29/1994)
- Acuerdo de Confidencialidad (NDA): valida contra el Código Civil y la Ley 1/2019

---

## Arquitectura del Sistema

El proyecto utiliza una arquitectura de microservicios con 4 contenedores Docker:

- nginx-proxy: Punto de entrada único en el puerto 80. Redirige el tráfico a Django o FastAPI.
- backend-django: Panel web, autenticación y gestión de datos. Corre en el puerto 8080.
- ai-engine: Motor de procesamiento con FastAPI. Extrae texto y ejecuta la IA. Puerto 8000.
- db-legal: Base de datos PostgreSQL para la persistencia de toda la información.

---

## Tecnologías Utilizadas

- Django 5.1 y FastAPI como frameworks principales
- PostgreSQL 16 como base de datos
- Google Gemini como proveedor de IA (compatible también con OpenAI y Ollama)
- Docker y Docker Compose para la infraestructura
- Nginx como proxy inverso
- Bootstrap 5 para el frontend

---

## Guía de Inicio Rápido

Requisitos previos:
- Docker Desktop instalado y corriendo
- Una API Key de Google Gemini (gratuita en aistudio.google.com)

Paso 1: Clonar el repositorio

```bash
git clone https://github.com/Antsgon/legalLens.git
cd legalLens
Paso 2: Configurar las variables de entorno

Bash

cp .env.example .env
Edita el archivo .env con tus valores reales.

Paso 3: Levantar el sistema

Bash

docker-compose up --build
La primera vez tarda unos minutos. Cuando aparezca este mensaje, todo está listo:

text

backend-django  | Booting worker with pid...
ai-engine       | Uvicorn running on http://0.0.0.0:8000
nginx-proxy     | Configuration complete; ready for start up
Paso 4: Crear el usuario administrador (solo la primera vez)

Bash

docker exec -it backend-django python manage.py createsuperuser
Paso 5: Acceder a la aplicación

text

http://localhost           Aplicación principal
http://localhost/admin     Panel de administración
http://localhost/docs      Documentación de la API
Variables de Entorno
Copia el archivo .env.example y rellena tus valores:

env

# Base de datos
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=

# Django
DJANGO_SECRET_KEY=
DEBUG=True

# FastAPI
FASTAPI_URL=http://ai-engine:8000

# Proveedor de IA: openai | gemini | ollama
LLM_PROVIDER=

# Si usas Gemini (recomendado):
GEMINI_API_KEY=
GEMINI_MODEL=

# Si usas OpenAI:
OPENAI_API_KEY=

# Si usas Ollama:
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=
El archivo .env nunca se sube a Git. Solo .env.example va al repositorio.

Arquitectura de Clases (POO)
Se ha implementado el Patrón Template Method para gestionar los distintos
tipos de contrato sin duplicar código.

La clase base Contrato es abstracta y define el flujo común de la auditoría:
construir el prompt, llamar a la IA y devolver el resultado.
Cada subclase implementa sus propias reglas legales:

ContratoAlquiler: aplica las reglas de la LAU (fianzas, reparaciones, duración mínima)
ContratoNDA: aplica las reglas del Código Civil (duraciones, penalizaciones, unilateralidad)
Para instanciar la clase correcta se usa un Factory Method:

Python

CONTRATO_CLASSES = {
    'alquiler': ContratoAlquiler,
    'nda': ContratoNDA,
}
Añadir un nuevo tipo de contrato solo requiere crear una nueva clase
y añadir una línea al diccionario, sin modificar el código existente.

Principios SOLID aplicados:

Single Responsibility: cada clase tiene una única responsabilidad
Open/Closed: abierto a extensión sin modificar lo existente
Liskov Substitution: las subclases son intercambiables entre sí
Dependency Inversion: el agente de IA se inyecta como parámetro
Dataset de Pruebas
La carpeta dataset contiene cuatro contratos para probar el sistema:

alquiler_legal.pdf: contrato de alquiler correcto que cumple la LAU
alquiler_trampa.pdf: contrato con fianza ilegal y cláusulas abusivas
nda_legal.pdf: acuerdo de confidencialidad equilibrado y legal
nda_trampa.pdf: NDA con duración perpetua y penalizaciones excesivas
Comandos Útiles
Bash

# Levantar el sistema
docker-compose up --build

# Levantar en segundo plano
docker-compose up -d

# Ver logs en tiempo real
docker-compose logs -f

# Ver logs de un servicio concreto
docker-compose logs -f backend-django
docker-compose logs -f ai-engine

# Parar el sistema
docker-compose down

# Crear superusuario
docker exec -it backend-django python manage.py createsuperuser

# Aplicar migraciones
docker exec -it backend-django python manage.py migrate

# Verificar que FastAPI responde
curl http://localhost/api/health
