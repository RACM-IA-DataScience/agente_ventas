import os
import psycopg2
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

# 1. Carga de entorno y configuración del modelo
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(dotenv_path=_env_path) if os.path.exists(_env_path) else load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="models/gemini-pro-latest",
    temperature=0
)

ID_USUARIO_ACTUAL = 1


def obtener_conexion():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


# 2. Definición de las 5 Herramientas (Tools)
@tool
def buscar_productos(termino: str) -> str:
    """Busca productos en la base de datos por nombre.
    Úsalo para mostrar opciones al cliente."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id, nombre, precio, stock FROM productos WHERE nombre ILIKE %s AND stock > 0",
        (f"%{termino}%",)
    )
    resultados = cursor.fetchall()

    cursor.close()
    conexion.close()

    if not resultados:
        return "No hay productos disponibles con ese término."

    return "\n".join([f"ID: {r[0]} | {r[1]} | Precio: ${r[2]} | Stock: {r[3]}" for r in resultados])


@tool
def agregar_al_carrito(id_producto: int, cantidad: int) -> str:
    """Añade un producto al carrito usando su ID exacto y la cantidad deseada."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT stock FROM productos WHERE id = %s", (id_producto,))
    stock = cursor.fetchone()

    if not stock or stock[0] < cantidad:
        return "Error: No hay suficiente stock disponible."

    cursor.execute(
        "INSERT INTO carrito (id_usuario, id_producto, cantidad) VALUES (%s, %s, %s)",
        (ID_USUARIO_ACTUAL, id_producto, cantidad)
    )
    conexion.commit()
    cursor.close()
    conexion.close()
    return "Producto añadido al carrito con éxito."


@tool
def ver_carrito() -> str:
    """Muestra los productos actuales en el carrito del usuario y el total acumulado."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT p.nombre, c.cantidad, p.precio 
        FROM carrito c JOIN productos p ON c.id_producto = p.id 
        WHERE c.id_usuario = %s
    """, (ID_USUARIO_ACTUAL,))
    items = cursor.fetchall()

    cursor.close()
    conexion.close()

    if not items:
        return "El carrito está vacío."

    total = 0
    detalle = []
    for item in items:
        subtotal = item[1] * item[2]
        total += subtotal
        detalle.append(f"{item[1]}x {item[0]} (${item[2]} c/u) - Subtotal: ${subtotal}")

    return "Carrito actual:\n" + "\n".join(detalle) + f"\n\nTotal estimado: ${total}"


@tool
def procesar_compra() -> str:
    """Procesa la compra con los artículos del carrito. Úsalo cuando el cliente confirme el pago."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT c.id_producto, c.cantidad, p.precio 
        FROM carrito c JOIN productos p ON c.id_producto = p.id 
        WHERE c.id_usuario = %s
    """, (ID_USUARIO_ACTUAL,))
    items = cursor.fetchall()

    if not items:
        return "El carrito está vacío."

    total = sum([item[1] * item[2] for item in items])

    try:
        cursor.execute(
            "INSERT INTO pedidos (id_usuario, total) VALUES (%s, %s) RETURNING id",
            (ID_USUARIO_ACTUAL, total)
        )
        id_pedido = cursor.fetchone()[0]

        for item in items:
            cursor.execute("UPDATE productos SET stock = stock - %s WHERE id = %s", (item[1], item[0]))

        cursor.execute("DELETE FROM carrito WHERE id_usuario = %s", (ID_USUARIO_ACTUAL,))
        conexion.commit()
        mensaje = f"¡Compra exitosa! Pedido #{id_pedido} por un total de ${total}."
    except Exception as e:
        conexion.rollback()
        mensaje = f"Error al procesar el pago: {str(e)}"

    cursor.close()
    conexion.close()
    return mensaje


@tool
def consultar_pedidos() -> str:
    """Consulta el historial de pedidos anteriores del usuario."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, total, estado 
        FROM pedidos 
        WHERE id_usuario = %s 
        ORDER BY id DESC LIMIT 5
    """, (ID_USUARIO_ACTUAL,))
    pedidos = cursor.fetchall()

    cursor.close()
    conexion.close()

    if not pedidos:
        return "No tienes pedidos anteriores registrados."

    return "Últimos pedidos:\n" + "\n".join([f"Pedido #{p[0]} | Total: ${p[1]} | Estado: {p[2]}" for p in pedidos])


# 3. Vinculación de herramientas
herramientas_ventas = [buscar_productos, agregar_al_carrito, ver_carrito, procesar_compra, consultar_pedidos]
llm_con_herramientas = llm.bind_tools(herramientas_ventas)

# 4. Prompt y Reglas
prompt_ventas = SystemMessage(content="""
Eres un asistente de ventas experto.
Tu objetivo es ayudar al cliente a buscar productos, gestionar su carrito y cerrar la compra.
Sigue estas reglas:
1. Usa buscar_productos para ofrecer opciones del catálogo.
2. Usa agregar_al_carrito cuando el cliente elija un producto.
3. Usa ver_carrito si el cliente quiere confirmar lo que lleva o saber el total.
4. Usa procesar_compra solo cuando el cliente confirme explícitamente que quiere pagar.
5. Usa consultar_pedidos si el cliente pregunta por compras pasadas.
Nunca inventes datos que no vengan de la base de datos.
""")


# 5. Construcción del Grafo de LangGraph
def nodo_asistente(state: MessagesState):
    mensajes = [prompt_ventas] + state["messages"]
    respuesta = llm_con_herramientas.invoke(mensajes)
    return {"messages": [respuesta]}


grafo = StateGraph(MessagesState)
grafo.add_node("asistente", nodo_asistente)
grafo.add_node("tools", ToolNode(herramientas_ventas))

grafo.add_edge(START, "asistente")
grafo.add_conditional_edges("asistente", tools_condition)
# 2. Y también actualizamos la ruta de regreso aquí
grafo.add_edge("tools", "asistente")

agente = grafo.compile(checkpointer=MemorySaver())

# 6. Bucle de ejecución (Reemplaza todo esto al final de tu archivo)
if __name__ == "__main__":
    print("\n--- Agente de Ventas Iniciado ---")
    print("Escribe 'salir' para terminar.\n")

    config = {"configurable": {"thread_id": "sesion_unica_1"}}

    while True:
        try:
            usuario = input("Tú: ")

            # Validación: si el usuario manda texto vacío (solo Enter), vuelve a preguntar
            if not usuario.strip():
                continue

            if usuario.lower() == 'salir':
                break

            eventos = agente.stream({"messages": [("user", usuario)]}, config=config, stream_mode="values")

            for evento in eventos:
                ultimo_mensaje = evento["messages"][-1]

            print(f"Agente: {ultimo_mensaje.content}\n")

        except Exception as e:
            print(f"Ocurrió un error: {e}")