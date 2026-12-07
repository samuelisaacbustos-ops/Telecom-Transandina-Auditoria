import os
import logging
import traceback
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException
)

# 1. Configuración de Auditoría y Logs de Eventos
logging.basicConfig(
    filename="auditoria_red.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

# 2. Carga Segura de Credenciales desde el Entorno
# NOTA: En producción, configure estas variables con: export SSH_USER="mi_usuario"
SSH_USER = os.getenv("SSH_USER", "adminTelecom")  # Cae a valor por defecto si no existe
SSH_PASS = os.getenv("SSH_PASS", "Telered35")    # Cae a valor por defecto si no existe

# 3. Inventario Dinámico de Dispositivos
dispositivos = [
    {
        "device_type": "cisco_ios",
        "host": "172.16.2.1",
        "username": SSH_USER,
        "password": SSH_PASS
    },
    {
        "device_type": "cisco_ios",
        "host": "172.16.2.2",
        "username": SSH_USER,
        "password": SSH_PASS
    }
]

def respaldar_dispositivo(dispositivo):
    """
    Realiza la conexión SSH a un dispositivo, extrae su configuración activa
    y la escribe en un archivo de texto plano.
    """
    host = dispositivo["host"]
    try:
        logging.info(f"Iniciando conexión SSH segura con el host: {host}")
        print(f"[*] Intentando conectar a {host}...")

        # Establecer canal seguro SSH
        with ConnectHandler(**dispositivo) as conexion:
            logging.info(f"Conexión exitosa con el host {host}. Extrayendo configuración.")
            
            # Ejecutar comando privilegido de respaldo
            configuracion = conexion.send_command("show running-config")
            
            # Formatear el nombre del respaldo con marca de tiempo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"backup_{host}_{timestamp}.txt"
            
            # Almacenamiento local del archivo de configuración
            with open(nombre_archivo, "w", encoding="utf-8") as archivo:
                archivo.write(configuracion)
                
            msg_exito = f"[+] Respaldo generado y guardado exitosamente: {nombre_archivo}"
            logging.info(msg_exito)
            print(msg_exito)
            
    except NetmikoTimeoutException as err_timeout:
        msg_timeout = f"[-] Error de Conexión (Timeout) en host {host}. El dispositivo no responde."
        logging.error(msg_timeout)
        logging.error(f"Detalles del error: {err_timeout}")
        print(msg_timeout)
        
    except NetmikoAuthenticationException as err_auth:
        msg_auth = f"[-] Error de Autenticación en host {host}. Credenciales inválidas o rechazadas."
        logging.error(msg_auth)
        logging.error(f"Detalles del error: {err_auth}")
        print(msg_auth)
        
    except Exception as err_inesperado:
        # Captura y análisis de trazas detalladas (Traceback) para depuración avanzada
        msg_fallo = f"[!] Error crítico inesperado al procesar {host}. Se requiere intervención."
        logging.error(msg_fallo)
        tb_info = traceback.format_exc()
        logging.error(f"Traceback:\n{tb_info}")
        print(msg_fallo)
        print(f"Detalles del error: {err_inesperado}")

# Ejecución principal del ciclo de auditoría
if __name__ == "__main__":
    print("=== INICIANDO AUDITORÍA Y RESPALDO DE TELECOM TRANSANDINA ===\n")
    for equipo in dispositivos:
        respaldar_dispositivo(equipo)
    print("\n=== PROCESO DE AUDITORÍA FINALIZADO ===")
