# Guía de Configuración y Uso

## 1. Instalación Inicial

### 1.1 Clonar el repositorio
```bash
git clone https://github.com/ggallardou/bot-consultas-powerbi.git
cd bot-consultas-powerbi
```

### 1.2 Crear entorno virtual
```bash
python -m venv venv

# En Windows:
venv\Scripts\activate

# En Linux/Mac:
source venv/bin/activate
```

### 1.3 Instalar dependencias
```bash
pip install -r requirements.txt
```

## 2. Configuración

### 2.1 Variables de Entorno

Copia el archivo de ejemplo y edítalo con tus credenciales:
```bash
cp .env.example .env
```

Edita `.env` con:
```
# OpenAI
OPENAI_API_KEY=sk-tu-api-key-aqui

# GCP
GCP_PROJECT_ID=tu-proyecto-gcp
GCP_CREDENTIALS_PATH=./credentials/gcp-key.json

# SQL Server
MSSQL_SERVER=tu-servidor.database.windows.net
MSSQL_DATABASE=tu_dwh
MSSQL_USER=tu_usuario
MSSQL_PASSWORD=tu_contraseña

# CSV
CSV_PATH=./data/beneficios.csv

# Power BI
POWERBI_TENANT_ID=tu-tenant-id
POWERBI_CLIENT_ID=tu-client-id
POWERBI_CLIENT_SECRET=tu-client-secret
POWERBI_WORKSPACE_ID=workspace-id
POWERBI_DATASET_ID=dataset-id

# Scheduler
SCHEDULER_TIME=06:00
SCHEDULER_TIMEZONE=America/Santiago
```

### 2.2 Configuración de Fuentes de Datos

Edita `config/datasources.yaml` con la información de tus tablas y esquema:

```yaml
datasources:
  gcp_bigquery:
    enabled: true
    project_id: tu-proyecto
    dataset: nombre_dataset
    tables:
      - afiliados  # tus tablas
      
  mssql_dwh:
    enabled: true
    server: tu-servidor
    database: tu_db
    tables:
      - creditos
      - seguros
      
  csv_beneficios:
    enabled: true
    path: ./data/beneficios.csv
```

### 2.3 Credenciales GCP

1. Ve a Google Cloud Console
2. Crea una Service Account
3. Descarga el JSON de credenciales
4. Guarda en `./credentials/gcp-key.json`
5. Configura `GCP_CREDENTIALS_PATH` en `.env`

## 3. Uso

### 3.1 Ejecutar Setup
```bash
python setup.py
```

Esto verifica:
- Variables de entorno ✓
- Archivos de configuración ✓
- Credenciales GCP ✓

### 3.2 Modo Interactivo (Pruebas)
```bash
python main.py
```

Ejecutará consultas de ejemplo y mostrará resultados.

### 3.3 Modo Scheduler (Producción)
```bash
python main.py --mode scheduler
```

Esto inicia:
- Actualización diaria automática a las 6:00 AM
- Refresh de datasets en Power BI
- Logging completo de todas las operaciones

## 4. Ejemplos de Uso en Python

### 4.1 Consulta Simple
```python
from src.bot import ConsultasBot

bot = ConsultasBot('config/datasources.yaml')

resultado = bot.consultar(
    "Dame todos los RUTs con crédito activo"
)

print(f"Status: {resultado['status']}")
print(f"Filas: {resultado['rows']}")
print(f"Datos: {resultado['data']}")
```

### 4.2 Con Exportación
```python
resultado = bot.consultar(
    "¿Cuánto se gastó en beneficios en mayo?",
    export_format="excel"
)

# Exporta automáticamente a Excel
```

### 4.3 Con Fuente Específica
```python
resultado = bot.consultar(
    "Afiliados nuevos en junio 2024",
    source="bigquery"
)
```

## 5. Logs y Auditoría

Todos los logs se guardan en `./logs/bot.log`:

```
2024-06-04 06:00:01 - INFO - Iniciando actualización diaria
2024-06-04 06:00:05 - INFO - Conectando a BigQuery...
2024-06-04 06:00:10 - INFO - Query ejecutada: SELECT * FROM afiliados
2024-06-04 06:00:15 - INFO - Cargando 5,432 registros en Power BI
```

## 6. Integración Power BI

### 6.1 Crear Service Principal
```powershell
# En Power BI Service:
1. Ir a Admin Portal
2. Tenant Settings → Service Principals enabled
3. Crear Service Principal en Azure AD
4. Agregar a workspace como Admin
```

### 6.2 Configurar Dataset Refresh
```
Power BI Service → Dataset → Settings → Refresh
- Habilitar actualización programada
- El bot puede invocar refresh vía API
```

## 7. Troubleshooting

### Error: "GCP credentials not found"
```bash
# Verifica la ruta
ls -la ./credentials/gcp-key.json

# Usa ruta absoluta si es necesario
GCP_CREDENTIALS_PATH=/ruta/completa/gcp-key.json
```

### Error: "SQL Server connection failed"
```bash
# Verifica driver ODBC instalado
odbcinst -j  # Linux/Mac
# Descarga ODBC Driver 17 if needed
```

### Error: "Power BI authentication failed"
```bash
# Verifica credenciales de Azure
# Confirma que Service Principal tiene acceso al workspace
```

## 8. Mantenimiento

### Actualizar CSV
```bash
# Reemplaza archivo
cp /ruta/nuevo/beneficios.csv ./data/beneficios.csv

# Será recargado automáticamente en siguiente refresh
```

### Ver Historial de Consultas
```python
bot = ConsultasBot()
history = bot.get_query_history()

for entry in history:
    print(entry)
```

### Limpiar Logs Antiguos
```bash
# Logs se rotan automáticamente (10MB por archivo)
# Máximo 5 archivos de backup
ls -lah ./logs/
```

## 9. Soporte

Para issues o preguntas:
1. Revisa `./logs/bot.log` para errores
2. Ejecuta `python setup.py` para diagnosticar
3. Abre issue en GitHub con logs relevantes

---

**¡Listo para usar!**
