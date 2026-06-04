# Bot de Consultas Python + Power BI

Sistema híbrido que integra múltiples fuentes de datos (GCP BigQuery, SQL Server, CSV) con actualización automática diaria en Power BI usando Python y LLM.

## 🎯 Características

- ✅ **Multi-fuente**: GCP BigQuery, SQL Server, CSV
- ✅ **Consultas en Lenguaje Natural**: Usa OpenAI/Claude para generar queries automáticamente
- ✅ **Actualización Automática**: Refresh diario programado de Power BI
- ✅ **Auditoría Completa**: Logging de todas las consultas realizadas
- ✅ **Caché Inteligente**: Optimiza consultas frecuentes
- ✅ **Error Handling**: Reintentos automáticos y notificaciones
- ✅ **Producción-Ready**: Seguridad, validación y robustez

## 📋 Requisitos Previos

- Python 3.10+
- Credenciales GCP (BigQuery)
- Credenciales SQL Server
- API Key OpenAI o Anthropic
- Power BI Premium (para refresh automático) o Power BI Service
- Archivo CSV con datos de beneficios

## 🚀 Setup Rápido

### 1. Clonar el repositorio
```bash
git clone https://github.com/ggallardou/bot-consultas-powerbi.git
cd bot-consultas-powerbi
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus credenciales
```

### 5. Configurar fuentes de datos
```bash
# Editar config/datasources.yaml con tus conexiones
```

### 6. Ejecutar setup inicial
```bash
python setup.py
```

### 7. Iniciar el bot
```bash
python main.py
```

## 📁 Estructura del Proyecto

```
bot-consultas-powerbi/
├── config/
│   ├── datasources.yaml          # Configuración de conexiones
│   └── powerbi_config.yaml       # Config Power BI
├── src/
│   ├── data_manager/
│   │   ├── __init__.py
│   │   ├── gcp_connector.py      # Conecta con BigQuery
│   │   ├── mssql_connector.py    # Conecta con SQL Server
│   │   ├── csv_connector.py      # Carga datos CSV
│   │   └── data_source.py        # Manager centralizado
│   ├── llm_engine/
│   │   ├── __init__.py
│   │   ├── query_builder.py      # Genera SQL automáticamente
│   │   └── prompt_templates.py   # Templates de prompts
│   ├── powerbi_client/
│   │   ├── __init__.py
│   │   └── refresher.py          # Maneja refresh API
│   ├── bot/
│   │   ├── __init__.py
│   │   └── consultas_bot.py      # Bot principal
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── daily_refresh.py      # Actualización automática
│   └── utils/
│       ├── __init__.py
│       ├── logger.py             # Sistema de logging
│       └── helpers.py            # Funciones auxiliares
├── tests/
│   └── test_connectors.py
├── examples/
│   ├── consultas_ejemplo.json    # Ejemplos de solicitudes
│   └── setup_guide.md            # Guía detallada
├── logs/                          # Logs de ejecución
├── .env.example
├── requirements.txt
├── setup.py
├── main.py                        # Entry point
└── README.md
```

## 🔧 Configuración Detallada

### Variables de Entorno (.env)

```
# OpenAI
OPENAI_API_KEY=sk-...

# GCP BigQuery
GCP_PROJECT_ID=tu-proyecto-gcp
GCP_CREDENTIALS_PATH=./credentials/gcp-key.json

# SQL Server
MSSQL_SERVER=servidor.database.windows.net
MSSQL_DATABASE=tu_dwh
MSSQL_USER=tu_usuario
MSSQL_PASSWORD=tu_contraseña

# CSV
CSV_PATH=./data/beneficios.csv
CSV_REFRESH_INTERVAL=86400  # 24 horas en segundos

# Power BI
POWERBI_TENANT_ID=tu-tenant-id
POWERBI_CLIENT_ID=tu-client-id
POWERBI_CLIENT_SECRET=tu-client-secret
POWERBI_WORKSPACE_ID=workspace-id
POWERBI_DATASET_ID=dataset-id

# Scheduler
SCHEDULER_TIME=06:00  # Hora de actualización diaria (formato 24h)
SCHEDULER_TIMEZONE=America/Santiago

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/bot.log
```

### Configuración de Fuentes (datasources.yaml)

```yaml
datasources:
  gcp_bigquery:
    type: bigquery
    project_id: ${GCP_PROJECT_ID}
    credentials_path: ${GCP_CREDENTIALS_PATH}
    dataset: afiliados_dataset
    tables:
      - afiliados

  mssql_dwh:
    type: mssql
    server: ${MSSQL_SERVER}
    database: ${MSSQL_DATABASE}
    user: ${MSSQL_USER}
    password: ${MSSQL_PASSWORD}
    tables:
      - creditos
      - seguros

  csv_beneficios:
    type: csv
    path: ${CSV_PATH}
    encoding: utf-8
    table_name: beneficios
```

## 💬 Ejemplos de Uso

### Consulta Simple
```python
from src.bot.consultas_bot import ConsultasBot

bot = ConsultasBot()

# Solicitud en lenguaje natural
resultado = bot.consultar("Dame todos los RUTs que usaron beneficio salud en mayo 2024")
print(resultado)
```

### Consulta Compleja con Exportación
```python
resultado = bot.consultar(
    "¿Cuánto dinero se gastó en créditos activos por tipo de seguro?",
    export_format="excel",
    export_path="./reportes/"
)
```

### Actualización Manual de Power BI
```python
from src.powerbi_client.refresher import PowerBIRefresher

refresher = PowerBIRefresher()
refresher.refresh_dataset()
```

## 🔄 Automatización Diaria

El sistema está configurado para ejecutarse automáticamente cada día a las 6:00 AM:

1. Ejecuta suite de consultas pre-configuradas
2. Carga datos en Power BI
3. Genera logs de auditoría
4. Notifica en caso de errores

Para iniciar el scheduler:
```bash
python -c "from src.scheduler.daily_refresh import start_scheduler; start_scheduler()"
```

O agregar a cron (Linux/Mac):
```bash
0 6 * * * cd /ruta/bot-consultas-powerbi && /ruta/venv/bin/python -c "from src.scheduler.daily_refresh import start_scheduler; start_scheduler()"
```

## 📊 Integración con Power BI

### Opción 1: Power BI Service (Automático)
1. Ir a Power BI Service
2. Dataset Settings → Refresh schedule
3. Habilitar actualización programada
4. El bot actualizará los datos diariamente

### Opción 2: Power BI Premium (Recomendado)
1. Usar Power BI REST API (incluido en el bot)
2. Refresh automático cada 6 horas
3. Mayor control y fiabilidad

## 🛡️ Seguridad

- ✅ Todas las credenciales en variables de entorno
- ✅ Sanitización de queries para prevenir SQL injection
- ✅ Logging de auditoría de todas las operaciones
- ✅ Validación de resultados antes de enviar a Power BI
- ✅ Reintentos con exponential backoff

## 📝 Logging y Auditoría

Todos los logs se guardan en `./logs/bot.log`:

```
2024-06-04 06:00:01 - INFO - Iniciando actualización diaria
2024-06-04 06:00:05 - INFO - Conectando a BigQuery...
2024-06-04 06:00:10 - INFO - Query ejecutada: SELECT * FROM afiliados WHERE fecha > '2024-05-01'
2024-06-04 06:00:15 - INFO - Cargando 5,432 registros en Power BI
2024-06-04 06:00:20 - INFO - Actualización completada exitosamente
```

## 🐛 Troubleshooting

### Error: "GCP credentials not found"
- Verificar ruta en `GCP_CREDENTIALS_PATH`
- Descargar key desde GCP Console

### Error: "SQL Server connection failed"
- Verificar credenciales MSSQL
- Probar conexión con SQL Server Management Studio

### Error: "Power BI refresh failed"
- Verificar que el workspace tenga Premium capacity
- Validar token de acceso (se refresca automáticamente)

## 📞 Soporte

Para preguntas o issues:
1. Crear issue en GitHub
2. Incluir logs relevantes
3. Describir pasos para reproducir

## 📄 Licencia

MIT

## 👤 Autor

ggallardou

---

**¡Listo para usar! Solo configura .env y ejecuta `python main.py`**
