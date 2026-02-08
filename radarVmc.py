import socket
import struct # Although not used, keeping it in case future protocol changes require it
import time
from collections import deque
from datetime import datetime
import sys

# --- Network Configuration ---
CAMERA_IP = '192.168.4.99'
CAMERA_PORT = 3000

# El tiempo de espera (sleep) ha sido eliminado para permitir que el socket
# sea más receptivo. El socket ya está configurado con un timeout de 5.0 segundos.
# Si el dispositivo envía datos por eventos, esto reduce drásticamente la latencia.

log_file = "/mnt/md0/radar/darad1.txt"
LOG_BUFFER_SIZE = 10 # Escribir al disco cada 10 registros para optimizar I/O

# --- Protocol Constants (Mejora de legibilidad) ---
PACKET_SIZE = 4
# Encabezados de paquetes RS485
HEADER_IN = (0xFC, 0xFA) # Dirección "IN" (Entrada)
HEADER_OUT = (0xFB, 0xFD) # Dirección "OUT" (Salida)
# Rango de valores válidos de velocidad (km/h)
MIN_SPEED = 5
MAX_SPEED = 255

# --- Helper Functions ---

def connect_to_camera(ip, port, timeout=5.0):
    """Intenta establecer y devolver una conexión de socket."""
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.settimeout(timeout)
    
    try:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Conectando a {ip}:{port}...")
        client_socket.connect((ip, port))
        print("¡Conexión exitosa!")
        return client_socket
    except socket.error as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ERROR al conectar: {e}")
        client_socket.close()
        return None

def write_log_buffer(buffer, filepath):
    """Escribe todo el contenido del buffer al archivo de log en una sola operación."""
    if buffer:
        try:
            with open(filepath, "a") as f:
                f.writelines(buffer)
            # Limpiar el buffer solo si la escritura fue exitosa
            buffer.clear()
            # print(f"Buffer de log ({len(buffer)} líneas) escrito.") # Útil para depuración
        except IOError as e:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ERROR al escribir el log en {filepath}: {e}")

# --- Main Monitoring Function ---

def monitor_speed_optimized():
    log_buffer = deque(maxlen=LOG_BUFFER_SIZE)
    client_socket = None
    # NUEVA VARIABLE DE ESTADO: Rastrea si la última velocidad procesada fue válida.
    # Se usa para suprimir mensajes repetidos de "Out of range".
    last_speed_was_valid = True 
    
    while True:
        # 1. Conexión/Reconexión
        if client_socket is None:
            write_log_buffer(log_buffer, log_file) # Vaciar buffer antes de intentar reconectar
            client_socket = connect_to_camera(CAMERA_IP, CAMERA_PORT)
            if client_socket is None:
                # Esperar antes de intentar de nuevo
                time.sleep(5)
                continue

        # 2. Recepción de datos
        try:
            # Eliminar time.sleep(). El socket.recv(4) bloqueará (hasta 5s) 
            # hasta que se reciban datos, haciendo el monitoreo más receptivo.
            data_raw = client_socket.recv(PACKET_SIZE)
            
            if not data_raw:
                # El socket se cerró limpiamente (el dispositivo se desconectó)
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Conexión cerrada por el dispositivo remoto.")
                raise socket.error("Conexión remota cerrada")

            if len(data_raw) == PACKET_SIZE:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S:%f')[:-3] # Reducir microsegundos a milisegundos para concisión
                log_line = ""
                speed_value = data_raw[2]
                
                # Desempaquetado del protocolo y validación de velocidad
                
                # Patrón de coincidencia (match) para hacer el código más limpio (Python >= 3.10)
                # Usando if/elif para compatibilidad total con versiones anteriores.
                
                if data_raw[0:2] == bytes(HEADER_IN):
                    direction = "Velocity (IN)"
                elif data_raw[0:2] == bytes(HEADER_OUT):
                    direction = "Velocity (OUT)"
                else:
                    direction = None
                    log_line = f"[{timestamp}], Paquete no válido: {data_raw.hex()}\n"
                
                if direction:
                    if MIN_SPEED <= speed_value <= MAX_SPEED:
                        # CASO A: Velocidad VÁLIDA (5 a 255 km/h)
                        log_line = f"[{timestamp}], {direction}, {speed_value} km/h\n"
                        # Al recibir una velocidad válida, permitimos que el siguiente valor fuera de rango se loguee
                        last_speed_was_valid = True
                    else:
                        # CASO B: Velocidad FUERA DE RANGO (incluyendo 0)
                        # Solo logueamos el mensaje de descarte una vez por serie de valores fuera de rango
                        if last_speed_was_valid:
                            log_line = f"[{timestamp}], Out of range, Discarting (Value: {speed_value})\n"
                            # Establecemos el estado en False para suprimir logs subsecuentes de valores fuera de rango
                            last_speed_was_valid = False
                        # Si last_speed_was_valid es False, 'log_line' permanece vacío y el mensaje se suprime.
                
                # 3. Logueo y Buffer
                if log_line:
                    # Imprimir en consola (strip para eliminar el \n)
                    sys.stdout.write(log_line)
                    sys.stdout.flush()
                    
                    # Añadir al buffer para escritura en lote
                    log_buffer.append(log_line)
                    
                    # Escribir al archivo si el buffer está lleno
                    if len(log_buffer) >= LOG_BUFFER_SIZE:
                        write_log_buffer(log_buffer, log_file)
                        
            else:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Paquete de datos incompleto o vacío recibido: {len(data_raw)} bytes.")

        except (socket.timeout, socket.error) as e:
            # Error de red o conexión perdida
            error_msg = f"Error de conexión: {e}. Intentando reconectar..."
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {error_msg}")
            
            # Cerrar el socket actual y forzar la reconexión en el siguiente ciclo
            if client_socket:
                client_socket.close()
                client_socket = None
            
            # Escribir el buffer restante antes de pausar
            write_log_buffer(log_buffer, log_file) 
            
            # Pequeña espera para evitar un bucle de conexión instantáneo y fallido
            time.sleep(1)

        except Exception as e:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Ocurrió un error inesperado: {e}")
            break

# --- Script Entry Point ---
if __name__ == '__main__':
    try:
        monitor_speed_optimized()
    except KeyboardInterrupt:
        print("\nScript detenido por el usuario (Ctrl+C).")
    finally:
        # Asegurarse de que el script se cierra
        print("El script se ha cerrado.")