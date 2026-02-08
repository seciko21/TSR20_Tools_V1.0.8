# 🚦 Radar TSR20 - Servidor Web para Configuración
# ==============================================
# Este módulo proporciona una interfaz web para configurar y monitorear
# el radar TSR20 usando comunicación serial RS232.
#
# Uso:
#   python radar_web_server.py
#   Luego abrir: http://localhost:5000
#
# Dependencias:
#   pip install flask pyserial

from flask import Flask, render_template, request, jsonify
import serial
import serial.tools.list_ports
import time
import threading
from datetime import datetime

app = Flask(__name__)

# --- Variables globales para la conexión serial ---
serial_connection = None
serial_thread = None
stop_thread = False
current_speed = 0
current_direction = "N/A"
radar_config = {
    "port": "COM4",
    "baudrate": 115200,
    "sensitivity": 4,
    "angle": 0,
    "directional": 0,
    "upper_velocity": 200,
    "lower_velocity": 5
}

# --- Protocolo del Radar TSR20 ---
# Cabecera y tipo de trama del paquete de datos de velocidad
FRAME_HEADER = b'\xAA\xAA'
FRAME_TYPE_SPEED = b'\x0C\x07'

# Comandos del protocolo (básicos)
# READ_VERSION_COMMAND = FRAME_HEADER + b'\x00\x02\x02\x00\x00\x00\x00\x00\x00\x00' + b'\x55\x55'
# READ_PARAMS_COMMAND = FRAME_HEADER + b'\x00\x02\x71\x00\x00\x00\x00\x00\x00\x00' + b'\x55\x55'


# ======================
# FUNCIONES DEL RADAR
# ======================

def get_available_ports():
    """Obtiene lista de puertos COM disponibles."""
    ports = serial.tools.list_ports.comports()
    return [{"port": p.device, "description": p.description} for p in ports]


def calculate_checksum(data):
    """Calcula el checksum para los comandos del radar."""
    checksum = 0
    for byte in data:
        checksum = (checksum + byte) & 0xFF
    return checksum


def create_radar_command(command_type, params=None):
    """
    Crea un comando para el radar TSR20.
    
    Tipos de comando:
    - 0x02: Leer versión
    - 0x71: Leer parámetros
    - 0x51: Escribir parámetros
    """
    if params is None:
        params = []
    
    # Construir el comando base
    length = 2 + len(params)  # Tipo + Datos
    header = bytes([0xAA, 0xAA])
    cmd_type = bytes([command_type])
    data = bytes(params)
    footer = bytes([0x55, 0x55])
    
    command = header + bytes([length]) + cmd_type + data + footer
    return command


def read_radar_data():
    """Hilo para leer datos continuamente del radar."""
    global serial_connection, stop_thread, current_speed, current_direction
    
    while not stop_thread:
        if serial_connection and serial_connection.is_open:
            try:
                if serial_connection.in_waiting > 0:
                    data = serial_connection.read(serial_connection.in_waiting)
                    process_radar_data(data)
            except Exception as e:
                print(f"Error leyendo datos: {e}")
                current_speed = 0
        time.sleep(0.1)


def process_radar_data(data):
    """Procesa los datos recibidos del radar."""
    global current_speed, current_direction
    
    # Buscar paquete de velocidad
    start_index = data.find(FRAME_HEADER + FRAME_TYPE_SPEED)
    
    if start_index != -1:
        packet_end_index = start_index + 16
        if len(data) >= packet_end_index:
            speed_packet = data[start_index:packet_end_index]
            
            # Extraer bytes B5 y B6
            b5 = speed_packet[10]
            b6 = speed_packet[11]
            
            # Calcular velocidad
            velocity = ((b5 >> 5) * 256 + b6) / 10.0
            
            # Determinar dirección (si está disponible)
            direction_byte = speed_packet[7] if len(speed_packet) > 7 else 0
            if direction_byte == 0:
                current_direction = "Bidireccional"
            elif direction_byte == 1:
                current_direction = "Entrada (IN)"
            elif direction_byte == 2:
                current_direction = "Salida (OUT)"
            else:
                current_direction = "N/A"
            
            current_speed = round(velocity, 1)
            print(f"Velocidad: {current_speed} km/h - Dirección: {current_direction}")


# ======================
# RUTAS WEB
# ======================

@app.route('/')
def index():
    """Página principal de configuración del radar."""
    return render_template('radar_config.html', config=radar_config)


@app.route('/api/ports')
def get_ports():
    """API: Obtiene puertos COM disponibles."""
    ports = get_available_ports()
    return jsonify({"ports": ports, "current": radar_config["port"]})


@app.route('/api/connect', methods=['POST'])
def connect_radar():
    """API: Conecta al radar en el puerto especificado."""
    global serial_connection, stop_thread, serial_thread
    
    data = request.json
    port = data.get('port', radar_config["port"])
    baudrate = int(data.get('baudrate', radar_config["baudrate"]))
    
    try:
        # Cerrar conexión anterior si existe
        if serial_connection and serial_connection.is_open:
            serial_connection.close()
        
        # Detener hilo anterior
        stop_thread = True
        if serial_thread and serial_thread.is_alive():
            serial_thread.join(timeout=1)
        
        # Abrir nueva conexión
        serial_connection = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
        
        radar_config["port"] = port
        radar_config["baudrate"] = baudrate
        
        # Iniciar hilo de lectura
        stop_thread = False
        serial_thread = threading.Thread(target=read_radar_data)
        serial_thread.daemon = True
        serial_thread.start()
        
        return jsonify({
            "success": True, 
            "message": f"Conectado a {port} a {baudrate} bps",
            "port": port,
            "baudrate": baudrate
        })
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400


@app.route('/api/disconnect', methods=['POST'])
def disconnect_radar():
    """API: Desconecta el radar."""
    global serial_connection, stop_thread
    
    try:
        stop_thread = True
        if serial_connection and serial_connection.is_open:
            serial_connection.close()
        
        return jsonify({"success": True, "message": "Desconectado correctamente"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400


@app.route('/api/status')
def get_status():
    """API: Obtiene estado actual del radar."""
    global serial_connection, current_speed, current_direction
    
    connected = serial_connection and serial_connection.is_open
    return jsonify({
        "connected": connected,
        "speed": current_speed,
        "direction": current_direction,
        "port": radar_config["port"],
        "baudrate": radar_config["baudrate"]
    })


@app.route('/api/config', methods=['GET', 'POST'])
def config_radar():
    """API: Lee o escribe configuración del radar."""
    global radar_config
    
    if request.method == 'POST':
        # Escribir configuración
        data = request.json
        radar_config.update({
            "sensitivity": int(data.get('sensitivity', radar_config["sensitivity"])),
            "angle": int(data.get('angle', radar_config["angle"])),
            "directional": int(data.get('directional', radar_config["directional"])),
            "upper_velocity": int(data.get('upper_velocity', radar_config["upper_velocity"])),
            "lower_velocity": int(data.get('lower_velocity', radar_config["lower_velocity"]))
        })
        return jsonify({"success": True, "config": radar_config})
    
    # GET: retornar configuración actual
    return jsonify({"success": True, "config": radar_config})


@app.route('/api/command', methods=['POST'])
def send_command():
    """API: Envía un comando personalizado al radar."""
    global serial_connection
    
    if not serial_connection or not serial_connection.is_open:
        return jsonify({"success": False, "message": "No hay conexión activa"}), 400
    
    data = request.json
    hex_command = data.get('command', '')
    
    try:
        # Convertir comando hex a bytes
        command_bytes = bytes.fromhex(hex_command.replace(' ', ''))
        serial_connection.write(command_bytes)
        time.sleep(0.5)
        
        # Leer respuesta si existe
        response = b''
        if serial_connection.in_waiting > 0:
            response = serial_connection.read(serial_connection.in_waiting)
        
        return jsonify({
            "success": True,
            "sent": hex_command,
            "response": response.hex() if response else "Sin respuesta"
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400


@app.route('/api/read_version', methods=['POST'])
def read_version():
    """API: Lee la versión del firmware del radar."""
    global serial_connection
    
    if not serial_connection or not serial_connection.is_open:
        return jsonify({"success": False, "message": "No hay conexión activa"}), 400
    
    try:
        # Comando para leer versión
        command = FRAME_HEADER + b'\x00\x02\x02\x00\x00\x00\x00\x00\x00\x00' + b'\x55\x55'
        serial_connection.write(command)
        time.sleep(0.5)
        
        response = b''
        if serial_connection.in_waiting > 0:
            response = serial_connection.read(serial_connection.in_waiting)
        
        return jsonify({
            "success": True,
            "command": command.hex(),
            "response": response.hex() if response else "Sin respuesta"
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400


# ======================
# INICIO
# ======================

if __name__ == '__main__':
    print("=" * 50)
    print("🚦 Servidor de Configuración Radar TSR20")
    print("=" * 50)
    print("Accede a: http://localhost:5000")
    print("-" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
