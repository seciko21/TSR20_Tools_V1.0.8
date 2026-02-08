import serial
import time

# --- Configuración del puerto serial RS232 del radar ---
# Parámetros del protocolo según el documento
PORT_NAME = '/dev/ttyUSB0'  # <<< CAMBIA ESTO por el puerto de tu sistema
BAUD_RATE = 9600 #115200 #9600 bps
BYTESIZE = serial.EIGHTBITS
PARITY = serial.PARITY_NONE
STOPBITS = serial.STOPBITS_ONE

# --- Protocolo de comandos y datos ---
# Cabecera y tipo de trama del paquete de datos de velocidad del radar
FRAME_HEADER = b'\xAA\xAA'
FRAME_TYPE_SPEED = b'\x0C\x07'  # El protocolo es "low byte first"

# Comando para leer los parámetros del radar
READ_PARAMS_COMMAND = FRAME_HEADER + b'\x00\x02\x71\x00\x00\x00\x00\x00\x00\x00' + b'\x55\x55'

# Comando para leer la versión del firmware
READ_VERSION_COMMAND = FRAME_HEADER + b'\x00\x02\x02\x00\x00\x00\x00\x00\x00\x00' + b'\x55\x55'

def main():
    try:
        # Abrir la conexión serial
        with serial.Serial(
            port=PORT_NAME,
            baudrate=BAUD_RATE,
            bytesize=BYTESIZE,
            parity=PARITY,
            stopbits=STOPBITS,
            timeout=1  # Tiempo de espera para leer datos
        ) as ser:
            print(f"Conexión serial abierta en {ser.name}")

            # Ejemplo de envío de comando para leer la versión
            # El radar debería responder con un paquete de datos de versión
            print("Enviando comando para leer la versión...")
            ser.write(READ_VERSION_COMMAND)
            time.sleep(0.5)

            # Bucle principal para leer datos de velocidad
            while True:
                # El protocolo indica que se puede recibir el paquete de velocidad en cualquier momento
                if ser.in_waiting > 0:
                    data = ser.read(ser.in_waiting)
                    process_data(data)
                
                time.sleep(0.1)

    except serial.SerialException as e:
        print(f"Error de conexión serial: {e}")
        print("Asegúrate de que el puerto COM es correcto y el dispositivo está conectado.")
    except KeyboardInterrupt:
        print("Proceso terminado por el usuario.")

def process_data(data):
    """
    Procesa los datos recibidos del radar para buscar el paquete de velocidad.
    """
    # Buscar el paquete de datos de velocidad: Encabezado 0xAAAA y tipo de trama 0x70C
    start_index = data.find(FRAME_HEADER + FRAME_TYPE_SPEED)
    
    if start_index != -1:
        # El paquete de datos tiene 16 bytes de longitud
        packet_end_index = start_index + 16
        if len(data) >= packet_end_index:
            speed_packet = data[start_index:packet_end_index]
            
            # Extraer los bytes B5 y B6 para calcular la velocidad
            b5 = speed_packet[10]
            b6 = speed_packet[11]

            # Calcular la velocidad según la fórmula del documento
            # velocity = ((B5 >> 5) * 256 + B6) / 10
            velocity = ((b5 >> 5) * 256 + b6) / 10.0
            
            # Extraer la dirección, que es el bit más bajo de B5.
            # Según el documento, la dirección de detección es el byte B7
            # El documento también indica que B7 tiene valores como 0 (bidireccional), 1 (entrante), 2 (saliente).
            # Sin embargo, el paquete de datos de velocidad no tiene un campo B7, por lo tanto, no se puede deducir la dirección del tráfico en el ejemplo.
            
            print(f"Paquete de datos de velocidad recibido.")
            print(f"Velocidad: {velocity:.2f} km/h")

if __name__ == "__main__":
    main()
