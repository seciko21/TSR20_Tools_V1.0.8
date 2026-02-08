# 🚦 Radar TSR20 - Panel de Configuración Web

## 📋 Instrucciones de Uso

### 1. Instalación de Dependencias

Primero, necesitas instalar las dependencias necesarias:

```bash
pip install flask pyserial
```

### 2. Ejecutar el Servidor

Abre una terminal y ejecuta:

```bash
python radar_web_server.py
```

Deberás ver un mensaje como este:

```
==================================================
🚦 Servidor de Configuración Radar TSR20
==================================================
Accede a: http://localhost:5000
--------------------------------------------------
```

### 3. Acceder al Panel Web

Abre tu navegador web y escribe:

```
http://localhost:5000
```

### 4. Conectar al Radar

1. **Seleccionar Puerto COM**:
   - En el panel "Conexión Serial", selecciona el puerto donde está conectado el radar
   - Los puertos disponibles se cargan automáticamente al abrir la página

2. **Seleccionar Velocidad (Baud Rate)**:
   - 115200 bps (recomendado)
   - 9600 bps (alternativo)

3. **Conectar**:
   - Haz clic en el botón verde "Conectar"
   - El indicador de estado cambiará a color verde cuando esté conectado

### 5. Configurar Parámetros

En la sección "Configuración del Radar":

| Parámetro | Descripción | Rango |
|-----------|-------------|-------|
| Sensibilidad | Nivel de detección del radar | 1-9 |
| Ángulo | Ángulo de instalación | 0-30° |
| Dirección | Bidireccional, Entrada o Salida | 0, 1, 2 |
| Límite Superior | Velocidad máxima a registrar | 1-200 km/h |
| Límite Inferior | Velocidad mínima a registrar | 1-200 km/h |

### 6. Visualizar Velocidad

Una vez conectado, verás:
- **Velocidad actual** en km/h (actualización cada 500ms)
- **Dirección** del vehículo (Entrada/Salida)

---

## 🔧 Solución de Problemas

### "No se encontraron puertos"
- Verifica que el radar esté conectado físicamente
- Verifica que los drivers USB-Serial estén instalados
- Reinicia el servidor web

### "Error de conexión"
- Verifica que el puerto COM no esté en uso por otra aplicación
- Prueba con otro puerto COM disponible
- Verifica los cables de conexión

### No hay datos de velocidad
- Verifica la configuración de baud rate
- Apunta el radar hacia vehículos en movimiento
- Verifica la sensibilidad (valor típico: 4-6)

---

## 📁 Archivos Creados

```
TSR20_Tools_V1.0.8/
├── radar_web_server.py        # Servidor Flask (API)
├── templates/
│   └── radar_config.html     # Interfaz Web
└── docs/
    └── DOCUMENTACION_TSR20.md # Documentación actualizada
```

---

## 🌐 API REST Disponible

Si deseas integrar con otros sistemas:

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/api/ports` | GET | Lista de puertos COM |
| `/api/connect` | POST | Conectar al radar |
| `/api/disconnect` | POST | Desconectar |
| `/api/status` | GET | Estado actual |
| `/api/config` | GET/POST | Configuración |
| `/api/command` | POST | Enviar comando |

---

## 📞 Soporte

Para más información, consulta:
- `docs/DOCUMENTACION_TSR20.md` - Documentación completa
- Manual PDF: `Tachometer_Help/TSR20测速雷达用户手册 V1.0.2.pdf`
