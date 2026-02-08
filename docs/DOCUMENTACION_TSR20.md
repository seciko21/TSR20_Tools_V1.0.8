# 🚦 Documentación del Radar TSR20 - Guía de Uso y Configuración Web

## 📁 Estructura del Proyecto TSR20_Tools_V1.0.8

```
TSR20_Tools_V1.0.8/
├── 📄 app.py                 # Aplicación principal Python
├── 📄 radarVmc.py           # Monitoreo de velocidad via TCP/IP (cámara)
├── 📄 radar_comunicacion.py # Comunicación serial RS232
├── 📄 read_radar.py         # Lectura de datos del radar
├── 📄 radar_web_server.py   # 🌐 Servidor Web para configuración
├── 📁 templates/
│   └── 📄 radar_config.html  # 🌐 Interfaz Web del radar
├── 📁 Config/
│   ├── Nananoradar.config   # Configuración principal del sistema
│   └── Logs.config          # Configuración de logs
├── 📁 Language/
│   ├── English.xml         # Interfaz en inglés
│   └── Spanish.xml         # Interfaz en español (traducido)
├── 📁 Tachometer_Help/
│   ├── 用户手册.pdf         # Manual en CHINO
│   └── TSR20测速雷达用户手册 V1.0.2.pdf  # Manual específico TSR20 (CHINO)
├── 📁 Driver/              # Drivers para dispositivos USB-Serial
├── 📁 HCNetSDKCom/          # SDK de cámaras Hikvision
└── 📁 sdk_log/              # Logs del SDK
```

---

## 🚀 NUEVO: Panel de Configuración Web

### Requisitos
```bash
pip install flask pyserial
```

### Inicio del Servidor Web
```bash
python radar_web_server.py
```

### Acceso
- **URL:** http://localhost:5000
- **Puerto Serial:** Seleccionable desde la interfaz
- **Baud Rate:** 9600 o 115200 bps

### Características del Panel Web
- ✅ Selección de puerto COM disponible
- ✅ Conexión/desconexión en tiempo real
- ✅ Visualización de velocidad en tiempo real
- ✅ Configuración de parámetros del radar
- ✅ Envío de comandos personalizados
- ✅ Lectura de versión del firmware
- ✅ Registro de comandos y respuestas

---

## 🔧 Modos de Conexión del Radar TSR20

### 1. **Conexión Web (NUEVO - Recomendado)**
- **Archivos**: [`radar_web_server.py`](radar_web_server.py), [`templates/radar_config.html`](templates/radar_config.html)
- **Protocolo**: HTTP via Flask
- **Puerto**: 5000
- **Puerto Serial**: Seleccionable (COM1-COM256)

**Comando para ejecutar**:
```bash
python radar_web_server.py
```

### 2. **Conexión TCP/IP (Radar -> Cámara -> Red)**
- **Archivo**: [`radarVmc.py`](radarVmc.py)
- **Protocolo**: TCP Socket
- **Puerto**: 3000 (configurado)
- **IP Cámaras**: 192.168.4.99
- **Dirección del paquete**:
  - `0xFC 0xFA` → Dirección ENTRADA (IN)
  - `0xFB 0xFD` → Dirección SALIDA (OUT)
- **Rango de velocidad**: 5-255 km/h
- **Formato de datos**: 4 bytes por paquete

**Comando para ejecutar**:
```bash
python radarVmc.py
```

### 2. **Conexión Serial RS232**
- **Archivos**: [`radar_comunicacion.py`](radar_comunicacion.py), [`read_radar.py`](read_radar.py)
- **Puerto**: COM4 (configurado en Nananoradar.config)
- **Baud Rate**: 9600 o 115200 bps
- **Datos**: 8 bits, sin paridad, 1 stop bit
- **Protocolo**:
  - Cabecera: `0xAA 0xAA`
  - Tipo de trama velocidad: `0x0C 0x07` (low byte first)
  - Trama de 16 bytes
- **Fórmula de velocidad**: `velocity = ((B5 >> 5) * 256 + B6) / 10`

**Comando para ejecutar**:
```bash
python radar_comunicacion.py
```

---

## ⚙️ Parámetros de Configuración

### Archivo [`Config/Nanoradar.config`](Config/Nanoradar.config)

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| CameraIP | 192.168.2.189 | IP de la cámara |
| CameraUser | admin | Usuario de la cámara |
| CameraPassWord | Abc9876# | Contraseña de la cámara |
| ComNum | COM4 | Puerto serial |
| ComBate | 115200 | Baud rate |
| Sensitive | 4 | Sensibilidad del radar |
| Angle | 0 | Ángulo de instalación |
| Directional | 0 | Dirección de detección |
| UpperVel | 200 | Límite superior de velocidad |
| LowerVel | 5 | Límite inferior de velocidad |
| FileRoute | D:\TSR20_Tools_V1.0.8\TSR_Data\ | Carpeta de almacenamiento |

---

## 📊 Interfaz del Sistema

### Idiomas Disponibles
- **English.xml**: Interfaz en inglés
- **Spanish.xml**: Interfaz en español (traducido)

### Controles Principales
| Control | Función |
|---------|---------|
| OPEN/CLOSE | Abrir/Cerrar cámara |
| Connection/Disconnect | Conectar/Desconectar radar |
| Reset | Restablecer valores |
| Calibration | Calibrar radar |
| ReadSet | Leer configuración |
| SaveSet | Guardar configuración |
| Upgrade | Actualizar firmware |

---

## 🔌 Conexión Física

### Pinout del Radar (RS232)
```
Pin 2: TXD (Transmitir)
Pin 3: RXD (Recibir)
Pin 5: GND (Tierra)
```

### Driver USB-Serial
Los drivers se encuentran en: `Driver/UT-885、890、2003A、880、8801等驱动/`

---

## 📋 Códigos de Mensajes

| Código | Mensaje | Significado |
|--------|---------|-------------|
| Msg1 | Select File Path | Seleccionar ruta de archivo |
| Msg2 | Angle Range[0-30] | Rango de ángulo válido |
| Msg3 | SpeedLimit Range[1-200] | Rango de límite de velocidad |
| Msg4 | Network Fail | Error de red |
| Msg7 | Camera Unsuccessful | Error en cámara |
| Msg10 | WIFI Connection Fail | Error de conexión WiFi |
| Msg13 | Radar Upgrading | Radar en actualización |
| Msg14 | Upgrade Success | Actualización exitosa |
| Msg15 | Upgrade Fail | Error en actualización |

---

## 🌐 API REST del Servidor Web

El servidor web [`radar_web_server.py`](radar_web_server.py) expone las siguientes APIs:

### Endpoints Disponibles

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/api/ports` | GET | Obtiene lista de puertos COM disponibles |
| `/api/connect` | POST | Conecta al radar en el puerto especificado |
| `/api/disconnect` | POST | Desconecta el radar |
| `/api/status` | GET | Obtiene estado actual del radar |
| `/api/config` | GET/POST | Lee o escribe configuración |
| `/api/command` | POST | Envía comando personalizado |
| `/api/read_version` | POST | Lee versión del firmware |

### Ejemplos de Uso

#### Obtener puertos disponibles
```bash
curl http://localhost:5000/api/ports
```
Respuesta:
```json
{
  "ports": [
    {"port": "COM1", "description": "Puerto Serie"},
    {"port": "COM3", "description": "USB Serial Port"}
  ],
  "current": "COM4"
}
```

#### Conectar al radar
```bash
curl -X POST http://localhost:5000/api/connect \
  -H "Content-Type: application/json" \
  -d '{"port": "COM4", "baudrate": 115200}'
```

#### Obtener estado
```bash
curl http://localhost:5000/api/status
```
Respuesta:
```json
{
  "connected": true,
  "speed": 45.2,
  "direction": "Entrada (IN)",
  "port": "COM4",
  "baudrate": 115200
}
```

#### Guardar configuración
```bash
curl -X POST http://localhost:5000/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "sensitivity": 4,
    "angle": 15,
    "directional": 0,
    "upper_velocity": 200,
    "lower_velocity": 5
  }'
```

---

## 📡 Protocolo Serial del Radar TSR20

### Estructura del Paquete de Datos

```
┌──────────┬────────────┬───────────┬──────────┬─────────────┬──────────┐
│ Cabecera │ Longitud   │ Tipo      │ Datos    │ Checksum    │ Fin      │
│ 2 bytes  │ 1 byte     │ 1 byte    │ N bytes  │ 1 byte      │ 2 bytes  │
│ 0xAA 0xAA│ L           │ TipoCmd   │ ...      │ CS          │ 0x55 0x55│
└──────────┴────────────┴───────────┴──────────┴─────────────┴──────────┘
```

### Tipos de Comando

| Código | Descripción |
|--------|-------------|
| 0x02 | Leer versión del firmware |
| 0x03 | Leer parámetros del sistema |
| 0x51 | Escribir parámetros |
| 0x71 | Leer parámetros de configuración |

### Paquete de Velocidad (Trama 0x0C 0x07)

| Byte | Descripción |
|------|-------------|
| 0-1 | Cabecera: 0xAA 0xAA |
| 2 | Longitud: 0x0C |
| 3-4 | Tipo: 0x07 0x0C (little-endian) |
| 5-9 | Reserved (0x00) |
| 10 (B5) | Byte alto de velocidad |
| 11 (B6) | Byte bajo de velocidad |
| 12-15 | Reserved |

### Cálculo de Velocidad

```python
# Fórmula oficial del radar TSR20
velocity = ((B5 >> 5) * 256 + B6) / 10.0  # km/h
```

### Comandos Comunes

| Comando | Hexadecimal | Descripción |
|---------|-------------|-------------|
| Leer versión | `AA AA 00 02 02 00 00 00 00 00 00 00 55 55` | Solicita versión del firmware |
| Leer parámetros | `AA AA 00 02 71 00 00 00 00 00 00 00 55 55` | Lee configuración actual |
| Velocidad | `AA AA 0C 07 ...` | Paquete de datos de velocidad |

---

## 🛠️ Solución de Problemas

### Problema: No hay datos del radar
1. Verificar conexión serial/Conexión de red
2. Confirmar puerto COM correcto
3. Revisar baud rate (9600 o 115200)
4. Verificar cables de conexión
5. Verificar que el puerto no esté en uso por otra aplicación

### Problema: Error de conexión en el panel web
1. Verificar que el servidor esté ejecutándose: `python radar_web_server.py`
2. Verificar que el puerto COM esté disponible
3. Reiniciar el servidor web
4. Verificar permisos de acceso al puerto serial

### Problema: Datos corruptos
1. Revisar protocolo de comunicación
2. Verificar configuración de parámetros
3. Comprobar interferencias electromagnéticas
4. Reducir baud rate a 9600 para pruebas

### Problema: Actualización fallida
1. Apagar y encender el radar
2. Verificar contraseña de firmware
3. Confirmar archivo de firmware correcto

---

## 📖 Documentación Adicional (En Chino)

Los manuales originales están en formato PDF y en chino. Esta documentación en español se ha elaborado basándose en la información extraída del código fuente y configuración del sistema.

- **Manual TSR20**: `Tachometer_Help/TSR20测速雷达用户手册 V1.0.2.pdf`
- **Manual General**: `Tachometer_Help/用户手册.pdf`

---

## 🚀 Inicio Rápido (Nuevo Panel Web)

1. **Instalar dependencias**:
   ```bash
   pip install flask pyserial
   ```

2. **Ejecutar el servidor**:
   ```bash
   python radar_web_server.py
   ```

3. **Abrir en navegador**:
   ```
   http://localhost:5000
   ```

4. **Conectar al radar**:
   - Seleccionar el puerto COM del dispositivo
   - Elegir baud rate (115200 recomendado)
   - Hacer clic en "Conectar"

5. **Configurar parámetros** (opcional):
   - Ajustar sensibilidad (típicamente 4-6)
   - Configurar ángulo de instalación
   - Definir límites de velocidad
   - Guardar configuración

---

## 🛠️ Solución de Problemas

### Problema: No hay datos del radar
1. Verificar conexión serial/Conexión de red
2. Confirmar puerto COM correcto
3. Revisar baud rate (9600 o 115200)
4. Verificar cables de conexión

### Problema: Datos corruptos
1. Revisar protocolo de comunicación
2. Verificar configuración de parámetros
3. Comprobar interferencias electromagnéticas

### Problema: Actualización fallida
1. Apagar y encender el radar
2. Verificar contraseña de firmware
3. Confirmar archivo de firmware correcto

---

## 📖 Documentación Adicional (En Chino)

Los manuales originales están en formato PDF y en chino. Esta documentación en español se ha elaborado basándose en la información extraída del código fuente y configuración del sistema.

- **Manual TSR20**: `Tachometer_Help/TSR20测速雷达用户手册 V1.0.2.pdf`
- **Manual General**: `Tachometer_Help/用户手册.pdf`

---

## 🚀 Inicio Rápido

1. **Conectar el radar** via RS232 o TCP/IP
2. **Ejecutar la aplicación**:
   ```bash
   python app.py
   ```
3. **Configurar parámetros** según necesidad
4. **Iniciar monitoreo** de velocidad
5. **Guardar datos** en la ruta especificada
