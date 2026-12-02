<p align="center">
  <img src="assets/banner.png" alt="RACM — Agente Inteligente de Ventas" width="100%" />
</p>

# Agente Inteligente de Ventas

![Stack](https://img.shields.io/badge/Stack-Python%20%7C%20LangGraph%20%7C%20Gemini-blue)
![Database](https://img.shields.io/badge/Database-PostgreSQL-blue)

Este proyecto implementa un agente conversacional avanzado para ventas utilizando Inteligencia Artificial Generativa. Está orquestado con **LangGraph** y utiliza el LLM de **Google Gemini**, conectado a una base de datos relacional PostgreSQL para el manejo de contexto y persistencia de memoria.

## 🌟 Características

*   **Razonamiento Agentic:** Uso de `LangGraph` para definir flujos de estado y toma de decisiones autónomas del agente.
*   **Integración LLM:** Utiliza `ChatGoogleGenerativeAI` (Gemini Pro) para procesamiento de lenguaje natural y generación de respuestas.
*   **Uso de Herramientas (Tool Calling):** Capacidad de ejecutar herramientas externas e interactuar con sistemas directamente desde el LLM.
*   **Memoria a Largo Plazo:** Sistema de checkpointing y memoria persistente utilizando PostgreSQL y `MemorySaver`.

## 🛠️ Requisitos Previos

*   Python 3.10+
*   PostgreSQL
*   Clave de API de Google Gemini (Google AI Studio)

## 🚀 Instalación y Uso

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/TU_USUARIO/agente_ventas.git
    cd agente_ventas
    ```

2.  **Crear y activar un entorno virtual:**
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

3.  **Instalar dependencias:**
    *(Si cuentas con un archivo `requirements.txt`)*
    ```bash
    pip install -r requirements.txt
    ```
    *(Dependencias base: `langchain-core`, `langchain-google-genai`, `langgraph`, `psycopg2`, `python-dotenv`)*

4.  **Configurar Variables de Entorno:**
    Crea un archivo `.env` en la raíz del proyecto y añade tus credenciales:
    ```env
    GOOGLE_API_KEY="tu_clave_gemini"
    DB_USER="tu_usuario_postgres"
    DB_PASSWORD="tu_password"
    DB_HOST="localhost"
    DB_NAME="nombre_db"
    ```

5.  **Ejecutar el agente:**
    ```bash
    python src/main.py
    ```

## 📂 Estructura Principal
*   `src/main.py`: Contiene la declaración del grafo de estados (StateGraph), la inicialización del modelo Gemini y la lógica del flujo conversacional.
*   `test/test.py`: Pruebas de integración de herramientas o flujos de usuario.

