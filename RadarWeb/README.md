# Radar TSR20 - Panel de Configuracion Web

## Descripcion

Esta aplicacion permite configurar y monitorear el radar TSR20 desde una interfaz web moderna, conectandose al radar mediante el puerto serial COM. Todo en una sola carpeta portable.

## Estructura de Archivos

```
RadarWeb/
├── radar_server.py      # Servidor Flask (principal)
├── requirements.txt     # Dependencias Python
├── iniciar.bat         # Script Windows (doble clic)
├── LEEME.txt           # Este archivo
├── templates/
│   └── radar_config.html  # Interfaz web
└── Drivers/            # Drivers USB-Serial (incluidos)
    └── win xp server2003.../
        └── CDM21216_Setup.exe
```

## Como Usar

### Opcion 1: Doble Clic (Windows) - RECOMENDADO
1. Copia la carpeta RadarWeb completa a tu USB
2. Instala los drivers si es necesario (ver abajo)
3. Conecta el radar al computador
4. Ejecuta iniciar.bat (doble clic)
5. Abre tu navegador en: http://localhost:5000

### Opcion 2: Desde Terminal
```bash
cd RadarWeb
pip install -r requirements.txt
python radar_server.py
```
Luego abre: http://localhost:5000

## Requisitos

- Python 3.8+ (descargar de https://python.org)
- Windows 7/8/10/11
- Puerto USB o Serial disponible

## Instalacion de Python

1. Descarga Python desde https://www.python.org/downloads/
2. Ejecuta el instalador
3. IMPORTANTE: Marca "Add Python to PATH"
4. Click en "Install Now"

## Instalacion de Drivers USB-Serial

Si el computador no reconoce el radar:

1. Conecta el convertidor USB-Serial al computador
2. Abre el Administrador de dispositivos (Windows + R -> devmgmt.msc)
3. Busca el dispositivo con icono amarillo
4. Click derecho -> "Actualizar controlador"
5. Selecciona: "Explorar mi equipo"
6. Navega a la carpeta:
   RadarWeb/Drivers/win xp server2003.../win xp server2003 2008 2012 Vista 7 8 8.1 10 32-64bit/
7. Ejecuta CDM21216_Setup.exe como administrador
8. Reinicia el computador

Drivers incluidos:
- CDM21216_Setup.exe - Instalador principal
- ftdiport.inf - Archivo de informacion del controlador
- ftdibus.inf - Controlador de bus USB

## Conexion del Radar

Puerto Serial:
- Puerto: COM1-COM256 (seleccionable en web)
- Baud Rate: 115200 bps (recomendado)
- Datos: 8 bits
- Paridad: Ninguna
- Stop: 1 bit

Protocolo:
- Cabecera: 0xAA 0xAA
- Trama de velocidad: 0x0C 0x07 (16 bytes)
- Formula: Velocidad = ((B5 >> 5) * 256 + B6) / 10 km/h

## Uso del Panel Web

### 1. Conexion
1. Selecciona el puerto COM del radar
2. Elige el baud rate (115200 recomendado)
3. Click en "Conectar"
4. El indicador debe volverse verde

### 2. Configuracion
- Sensibilidad (1-9) - Nivel de deteccion
- Angulo (0-30) - Instalacion en grados
- Direccion (0/1/2) - Bidireccional/Entrada/Salida
- Limite Superior (1-200 km/h) - Velocidad maxima
- Limite Inferior (1-200 km/h) - Velocidad minima

### 3. Lectura en Tiempo Real
- Velocidad actual en km/h
- Direccion del vehiculo
- Actualizacion cada 500ms

## Comandos Personalizados

Puedes enviar comandos hexadecimales al radar:

| Comando | Hexadecimal |
|---------|-------------|
| Leer version | AA AA 00 02 02 00 00 00 00 00 00 00 55 55 |
| Leer parametros | AA AA 00 02 71 00 00 00 00 00 00 00 55 55 |

## Transportar en USB

La carpeta RadarWeb es completamente portable:
1. Copia la carpeta completa al USB
2. En otro computador:
   - Instala Python si no esta
   - Instala los drivers si es necesario
   - Conecta el radar
   - Ejecuta iniciar.bat
   - Abre http://localhost:5000

## Solucion de Problemas

"Python no encontrado" -> Instala Python y marca "Add to PATH"
"No aparecen puertos COM" -> Verifica conexion del radar, instala drivers
"Error de conexion" -> Verifica que el puerto no este en uso
"Sin datos de velocidad" -> Apunta el radar hacia vehiculos, ajusta sensibilidad (4-6)

---

Desarrollado para Radar TSR20
