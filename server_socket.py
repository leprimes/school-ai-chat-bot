from pyswip import Prolog
import difflib
import socket

#asegurar que el archivo de conocimiento Prolog se carga correctamente
prolog = Prolog()
try:
    prolog.consult("conocimiento.pl")
    print("conocimiento.pl cargado correctamente.")
except Exception as e:
    print(f"Error al cargar conocimiento.pl: {e}")
    exit(1)

def buscar_respuesta_exacta(pregunta):
    try:
        consulta = f'respuesta("{pregunta}", R).'
        print(f"Consulta Prolog: {consulta}")
        result = list(prolog.query(consulta))
        if result:
            return result[0]["R"]
        return None
    except Exception as e:
        print(f"[ERROR al consultar Prolog]: {e}")
        return None

def buscar_respuesta(pregunta):
    pregunta = pregunta.strip().lower()

    # intento directo
    respuesta = buscar_respuesta_exacta(pregunta)
    if respuesta:
        return respuesta

    # busqueda aproximada
    preguntas_posibles = [str(row["P"]) for row in prolog.query('respuesta(P, _).')]
    print("Preguntas disponibles:", preguntas_posibles)

    match = difflib.get_close_matches(pregunta, preguntas_posibles, n=1, cutoff=0.6)
    if match:
        print(f"Coincidencia aproximada: {match[0]}")
        return buscar_respuesta_exacta(match[0])

    return "No tengo una respuesta para eso."

# Configurar socket
serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # evita errores de puerto ocupado
serv.bind(('127.0.0.1', 9090))
serv.listen(5)
print("Servidor escuchando en el puerto 9090...")

while True:
    conn, addr = serv.accept()
    print(f"Conexión recibida desde: {addr}")

    try:
        data = conn.recv(4096)

        if not data:
            print("No se recibió ningún dato. Cerrando conexión.")
            continue

        # Asegurar que los datos estén en texto (no en bytes)
        if isinstance(data, bytes):
            pregunta = data.decode('utf-8').strip().lower()
        else:
            pregunta = data.strip().lower()

        print(f"Pregunta recibida: {pregunta}")

        # Buscar respuesta usando Prolog + fuzzy match
        respuesta = buscar_respuesta(pregunta)
        print(f"Respuesta enviada: {respuesta}")

        # Enviar respuesta solo si es string
        if isinstance(respuesta, str):
            conn.sendall(respuesta.encode('utf-8'))
        else:
            conn.sendall(str(respuesta).encode('utf-8'))

    except Exception as e:
        print(f"[ERROR de socket]: {e}")
        try:
            conn.sendall("Ocurrió un error procesando tu pregunta.".encode('utf-8'))
        except:
            print("No se pudo enviar mensaje de error al cliente.")
    finally:
        conn.close()
