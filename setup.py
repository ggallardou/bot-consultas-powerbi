"""
Setup script for initial configuration
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def check_environment():
    """
    Check if all required environment variables are set
    """
    print("\n" + "="*60)
    print("Verificando Configuración del Ambiente")
    print("="*60)
    
    required_vars = [
        'OPENAI_API_KEY',
        'GCP_PROJECT_ID',
        'GCP_CREDENTIALS_PATH',
        'MSSQL_SERVER',
        'MSSQL_DATABASE',
        'MSSQL_USER',
        'MSSQL_PASSWORD',
        'CSV_PATH',
        'POWERBI_TENANT_ID',
        'POWERBI_CLIENT_ID',
        'POWERBI_CLIENT_SECRET',
        'POWERBI_WORKSPACE_ID',
        'POWERBI_DATASET_ID'
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith('your-'):
            print(f"  ✗ {var}: NO CONFIGURADO")
            missing_vars.append(var)
        else:
            # Show masked value
            masked = value[:10] + '***' if len(value) > 10 else '***'
            print(f"  ✓ {var}: {masked}")
    
    if missing_vars:
        print(f"\n⚠ Faltan {len(missing_vars)} variables. Edita .env file.")
        return False
    
    print("\n✓ Todas las variables están configuradas")
    return True


def check_directories():
    """
    Create necessary directories
    """
    print("\n" + "="*60)
    print("Creando Directorios Necesarios")
    print("="*60)
    
    directories = [
        './logs',
        './data',
        './config',
        './credentials'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {directory}")


def check_config_files():
    """
    Check if configuration files exist
    """
    print("\n" + "="*60)
    print("Verificando Archivos de Configuración")
    print("="*60)
    
    config_files = [
        'config/datasources.yaml',
        '.env'
    ]
    
    for file in config_files:
        if os.path.exists(file):
            print(f"  ✓ {file} existe")
        else:
            print(f"  ✗ {file} NO EXISTE")


def check_gcp_credentials():
    """
    Check GCP credentials file
    """
    print("\n" + "="*60)
    print("Verificando Credenciales GCP")
    print("="*60)
    
    gcp_path = os.getenv('GCP_CREDENTIALS_PATH')
    
    if not gcp_path:
        print("  ✗ GCP_CREDENTIALS_PATH no configurada")
        return False
    
    if os.path.exists(gcp_path):
        print(f"  ✓ Archivo de credenciales encontrado: {gcp_path}")
        return True
    else:
        print(f"  ✗ Archivo de credenciales NO ENCONTRADO: {gcp_path}")
        print("  Descarga el archivo JSON desde Google Cloud Console")
        return False


def main():
    """
    Run setup checks
    """
    print("\n" + "#"*60)
    print("# Bot de Consultas Power BI - Setup")
    print("#"*60)
    
    try:
        check_directories()
        check_config_files()
        env_ok = check_environment()
        gcp_ok = check_gcp_credentials()
        
        print("\n" + "="*60)
        print("Resumen")
        print("="*60)
        
        if env_ok and gcp_ok:
            print("✓ Setup completado exitosamente!")
            print("\nPróximos pasos:")
            print("  1. Verifica que todas las conexiones estén funcionales")
            print("  2. Ejecuta: python main.py (modo interactivo)")
            print("  3. Para scheduler: python main.py --mode scheduler")
            return 0
        else:
            print("✗ Hay problemas de configuración a resolver")
            print("\nPor favor, revisa:")
            print("  1. El archivo .env con todas las credenciales")
            print("  2. El archivo config/datasources.yaml")
            print("  3. Las credenciales GCP en credentials/")
            return 1
            
    except Exception as e:
        print(f"\n✗ Error durante setup: {str(e)}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
