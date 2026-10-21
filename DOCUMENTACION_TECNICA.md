# Documentación Técnica: Agente de Ventas Autónomo con LangGraph y PostgreSQL
**Autor:** Roberto Alejandro Chagra Martínez  
**Tecnologías:** LangGraph, LangChain, Google Gemini Pro (`langchain-google-genai`), PostgreSQL (`psycopg2`), Python-dotenv  
**Tipo:** Sistema Agéntico con Tool Calling y Persistencia Relacional  

---

## 1. Descripción del Proyecto
Agente inteligente de comercio electrónico basado en grafos de estado (**LangGraph**). Interactúa en lenguaje natural con el cliente, consulta el catálogo de productos disponible en una base de datos **PostgreSQL**, valida existencias en tiempo real y gestiona transaccionalmente el carrito de compras y el cierre de pedidos.

```mermaid
flowchart TD
    User["Usuario / Comprador"] --> Agent["Nodo Asistente (Gemini Pro)"]
    Agent --> Decision{"¿Requiere Tool Calling?"}
    Decision -- Sí --> ToolNode["ToolNode (LangGraph: 5 Herramientas)"]
    ToolNode --> DB[("PostgreSQL: Tablas productos, carrito, pedidos")]
    DB --> ToolNode
    ToolNode --> Agent
    Decision -- No --> Answer["Respuesta Final al Usuario"]
```

---

## 2. Arquitectura de Herramientas (`@tool` en `main.py`)
1. `buscar_productos(termino: str)`: Consulta `SELECT id, nombre, precio, stock FROM productos WHERE nombre ILIKE %s AND stock > 0` para ofrecer opciones del catálogo con existencias reales.
2. `agregar_al_carrito(id_producto: int, cantidad: int)`: Valida el stock disponible en `productos` antes de insertar el registro en la tabla `carrito`.
3. `ver_carrito()`: Ejecuta un `JOIN` entre `carrito` y `productos` para desglosar cantidades, subtotales y el total estimado del usuario actual.
4. `procesar_compra()`: Ejecuta una transacción atómica que inserta la orden en `pedidos`, descuenta el inventario en `productos`, vacía el `carrito` del usuario y realiza `commit()` (o `rollback()` en caso de fallo).
5. `consultar_pedidos()`: Recupera los últimos 5 pedidos del usuario (`ORDER BY id DESC LIMIT 5`) con su total y estado.
6. **Persistencia de Sesión:** Emplea `MemorySaver` como checkpointer de `StateGraph(MessagesState)` bajo un `thread_id` configurable.

---

## 3. Guía de Ejecución
1. Configurar variables de entorno en `.env`:
   ```env
   GOOGLE_API_KEY="tu_api_key"
   DB_HOST="localhost"
   DB_NAME="tienda"
   DB_USER="postgres"
   DB_PASSWORD="tu_password"
   ```
2. Verificar modelos disponibles (opcional):
   ```bash
   python test/test.py
   ```
3. Ejecutar el agente conversacional:
   ```bash
   python src/main.py
   ```

