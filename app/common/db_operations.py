import calendar, os
from datetime import datetime, date, timedelta
from google.cloud import bigquery
from dotenv import load_dotenv # type: ignore
from google.oauth2 import service_account # type: ignore
from typing import Optional, List, Dict
from datetime import date
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from fuzzywuzzy import process, fuzz

# Cargar variables de entorno desde el archivo .env
load_dotenv()

credentials = service_account.Credentials.from_service_account_file('./keen-defender-438815-v9-4f0d3951e180.json')
client = bigquery.Client(credentials=credentials)

def obtener_anestesistas():
    """
    Obtiene la lista de anestesistas disponibles utilizando BigQuery,
    formateando las fechas en el formato día/mes/año hora:minuto.
    """
    resultado = []
    try:
        # Consulta SQL
        query = f"""
            SELECT *
            FROM keen-defender-438815-v9.gestionanestesistas.Anestesistas
            WHERE Activo = True;
        """
        # Ejecutar la consulta
        query_job = client.query(query)
        results = query_job.result()  # Espera a que la consulta termine

        # Procesar los resultados y formatear fechas
        for row in results:
            row_dict = dict(row.items())
            if 'FechaRegistro' in row_dict and isinstance(row_dict['FechaRegistro'], datetime):
                row_dict['FechaRegistro'] = row_dict['FechaRegistro'].strftime("%d/%m/%Y %H:%M")
            resultado.append(row_dict)
    except Exception as e:
        print(f"Error al obtener anestesistas: {e}")

    return resultado


def obtener_anestesistas_desactivados():
    """
    Obtiene la lista de anestesistas disponibles utilizando BigQuery,
    formateando las fechas en el formato día/mes/año hora:minuto.
    """
    resultado = []
    try:
        # Consulta SQL
        query = f"""
            SELECT *
            FROM keen-defender-438815-v9.gestionanestesistas.Anestesistas
            WHERE Activo = False;
        """
        # Ejecutar la consulta
        query_job = client.query(query)
        results = query_job.result()  # Espera a que la consulta termine

        # Procesar los resultados y formatear fechas
        for row in results:
            row_dict = dict(row.items())
            if 'FechaRegistro' in row_dict and isinstance(row_dict['FechaRegistro'], datetime):
                row_dict['FechaRegistro'] = row_dict['FechaRegistro'].strftime("%d/%m/%Y %H:%M")
            resultado.append(row_dict)
    except Exception as e:
        print(f"Error al obtener anestesistas: {e}")

    return resultado


def obtener_anestesistas_completo():
    """
    Obtiene la lista de anestesistas disponibles utilizando BigQuery,
    formateando las fechas en el formato día/mes/año hora:minuto.
    """
    resultado = []
    try:
        # Consulta SQL
        query = f"""
            SELECT *
            FROM keen-defender-438815-v9.gestionanestesistas.Anestesistas;
        """
        # Ejecutar la consulta
        query_job = client.query(query)
        results = query_job.result()  # Espera a que la consulta termine

        # Procesar los resultados y formatear fechas
        for row in results:
            row_dict = dict(row.items())
            if 'FechaRegistro' in row_dict and isinstance(row_dict['FechaRegistro'], datetime):
                row_dict['FechaRegistro'] = row_dict['FechaRegistro'].strftime("%d/%m/%Y %H:%M")
            resultado.append(row_dict)
    except Exception as e:
        print(f"Error al obtener anestesistas: {e}")

    return resultado

def buscar_anestesistas_fuzzy(query: str, umbral: int = 80):
    """
    Busca anestesistas activos en la base de datos utilizando un filtro por nombre con fuzzy matching.

    Args:
        query (str): Término de búsqueda para filtrar anestesistas por nombre.
        umbral (int): Porcentaje mínimo de similitud para considerar una coincidencia (0-100).

    Returns:
        list: Lista de anestesistas que coinciden con el término de búsqueda según el umbral.
    """
    resultado = []
    try:
        # Consulta SQL para obtener anestesistas activos
        query_sql = """
            SELECT *
            FROM keen-defender-438815-v9.gestionanestesistas.Anestesistas
            WHERE Activo = True;
        """
        
        # Ejecutar la consulta
        query_job = client.query(query_sql)
        results = query_job.result()  # Espera a que la consulta termine

        # Procesar los resultados y normalizar los datos
        anestesistas = []
        for row in results:
            row_dict = dict(row.items())
            if 'FechaRegistro' in row_dict and isinstance(row_dict['FechaRegistro'], datetime):
                row_dict['FechaRegistro'] = row_dict['FechaRegistro'].strftime("%d/%m/%Y %H:%M")
            anestesistas.append(row_dict)

        # Obtener nombres de anestesistas para la comparación
        nombres_anestesistas = [anestesista["NombreCompleto"] for anestesista in anestesistas]

        # Usar fuzzy matching para encontrar coincidencias
        coincidencias = process.extract(query, nombres_anestesistas, scorer=fuzz.token_set_ratio, limit=len(nombres_anestesistas))

        # Filtrar coincidencias según el umbral
        coincidencias_filtradas = [nombre for nombre, similitud in coincidencias if similitud >= umbral]

        # Buscar los anestesistas correspondientes a las coincidencias
        for anestesista in anestesistas:
            if anestesista["NombreCompleto"] in coincidencias_filtradas:
                resultado.append(anestesista)

    except Exception as e:
        print(f"Error al buscar anestesistas: {e}")

    return resultado


def agregar_anestesista(nombre_completo: str, nick: str, numero_colegiado: str, email: str, numero_telefono: str, activo: bool = True):
    """
    Agrega un nuevo anestesista a la tabla Anestesistas en BigQuery con un id autoincremental.
    """
    try:
        # Obtener el valor máximo actual del id
        max_id_query = """
            SELECT IFNULL(MAX(id), 0) AS max_id
            FROM keen-defender-438815-v9.gestionanestesistas.Anestesistas;
        """
        max_id_job = client.query(max_id_query)
        max_id_result = max_id_job.result()
        max_id = [row["max_id"] for row in max_id_result][0]  # Obtén el valor máximo
        nuevo_id = max_id + 1  # Incrementa en 1 el id

        # Consulta de inserción
        insert_query = """
            INSERT INTO keen-defender-438815-v9.gestionanestesistas.Anestesistas
            (id, NombreCompleto, Nick, NumeroColegiado, Email, NumeroTelefono, Activo, FechaRegistro)
            VALUES (@id, @nombre_completo, @nick, @numero_colegiado, @email, @numero_telefono, @activo, CURRENT_TIMESTAMP());
        """

        # Configurar los parámetros
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("id", "INT64", nuevo_id),
                bigquery.ScalarQueryParameter("nombre_completo", "STRING", nombre_completo),
                bigquery.ScalarQueryParameter("nick", "STRING", nick),
                bigquery.ScalarQueryParameter("numero_colegiado", "STRING", numero_colegiado),
                bigquery.ScalarQueryParameter("email", "STRING", email),
                bigquery.ScalarQueryParameter("numero_telefono", "STRING", numero_telefono),
                bigquery.ScalarQueryParameter("activo", "BOOL", activo),
            ]
        )

        # Ejecutar la consulta
        query_job = client.query(insert_query, job_config=job_config)
        query_job.result()  # Espera a que termine la operación

        return {"mensaje": "Anestesista agregado exitosamente."}
    except Exception as e:
        print(f"Error al agregar anestesista: {e}")
        return {"error": f"No se pudo agregar el anestesista. Detalles: {e}"}

def desactivar_anestesista(id: int):
    """
    Cambia el estado de 'Activo' a 'False' para el anestesista con el id proporcionado.
    """
    try:
        # Consulta de actualización
        update_query = """
            UPDATE keen-defender-438815-v9.gestionanestesistas.Anestesistas
            SET Activo = FALSE
            WHERE id = @id;
        """

        # Configurar el parámetro
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("id", "INT64", id)
            ]
        )

        # Ejecutar la consulta
        query_job = client.query(update_query, job_config=job_config)
        query_job.result()  # Espera a que termine la operación

        return {"mensaje": "Anestesista desactivado exitosamente."}
    except Exception as e:
        print(f"Error al desactivar anestesista: {e}")
        return {"error": f"No se pudo desactivar el anestesista. Detalles: {e}"}

def activar_anestesista(id: int):
    """
    Cambia el estado de 'Activo' a 'True' para el anestesista con el id proporcionado.
    """
    try:
        # Consulta de actualización
        update_query = """
            UPDATE keen-defender-438815-v9.gestionanestesistas.Anestesistas
            SET Activo = TRUE
            WHERE id = @id;
        """

        # Configurar el parámetro
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("id", "INT64", id)
            ]
        )

        # Ejecutar la consulta
        query_job = client.query(update_query, job_config=job_config)
        query_job.result()  # Espera a que termine la operación

        return {"mensaje": "Anestesista activado exitosamente."}
    except Exception as e:
        print(f"Error al activar anestesista: {e}")
        return {"error": f"No se pudo activar el anestesista. Detalles: {e}"}
      


def obtener_turnos():
    """
    Obtiene la lista de los turnos utilizando BigQuery.
    """
    resultado = []
    try: 

        query = f"""
            SELECT *
            FROM `keen-defender-438815-v9.gestionanestesistas.Turnos`
            WHERE Activo = TRUE
        """
        query_job = client.query(query)
        results = query_job.result()  # Espera a que la consulta termine

        for row in results:
            resultado.append({'id': row['id'], 'NombreTurno': row['NombreTurno']})
    except Exception as e:
        print(f"Error al obtener los turnos: {e}")

    return resultado


def obtener_quirofanos():
    """
    Obtiene la lista de quirofanos disponibles.
    """
    resultado = []
    try:
        query = """
            SELECT *
            FROM `keen-defender-438815-v9.gestionanestesistas.Quirofanos`
        """
        query_job = client.query(query)
        results = query_job.result()  # Espera a que la consulta termine
        for row in results:
            resultado.append({'id': row['id'], 'NombreQuirofano': row['NombreQuirofano']})
    except Exception as e:
        print(f"Error al obtener los turnos: {e}")

    return resultado


def verificar_disponibilidad(anestesista_id, fecha, turno):
    try:
        # Asegurarse de que fecha esté en formato DATE (sin tiempo)
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Consulta SQL en BigQuery
        query = """
            SELECT Disponible
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
                AND Fecha = @fecha
                AND TurnoID = @turno
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),  # Pasar como datetime.date
                bigquery.ScalarQueryParameter("turno", "INT64", turno),
            ]
        )

        query_job = client.query(query, job_config=job_config)
        result = query_job.result()  # Espera a que la consulta termine

        rows = list(result)
        if rows:
            # Obtener el primer resultado
            row = rows[0]
            disponible = row['Disponible']

            if disponible:
                return "El anestesista está disponible"
            else:
                return "El anestesista NO está disponible"
        else:
            return "No se encontró disponibilidad para el anestesista en la fecha y turno especificados"

    except Exception as e:
        print(f"Error al verificar disponibilidad: {e}")
        

def registrar_disponibilidad(anestesista_id, fecha, turno_id, disponible=True):

    """
    Registra disponibilidad para un anestesista respetando los IDs existentes.
    """
    try:
        # Asegurarnos de que fecha sea de tipo datetime.date
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Fecha y hora actual para el campo FechaRegistro
        fecha_registro = datetime.now().date()  # Obtener solo la fecha actual

        # Verificar si ya existe un registro para el anestesista, fecha y turno
        query_existencia = """
            SELECT COUNT(*) as count
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
                AND Fecha = @fecha
                AND TurnoID = @turno_id
        """

        job_config_existencia = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),  # Asegurarse de que sea tipo DATE
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
            ]
        )

        # Ejecutar la consulta para verificar si el registro ya existe
        query_job_existencia = client.query(query_existencia, job_config=job_config_existencia)
        result_existencia = query_job_existencia.result()
        count_row = next(result_existencia, None)
        if count_row and count_row['count'] > 0:
            print("Ya existe esa disponibilidad ingresada.")
            return False

        # Generar un nuevo ID único (puedes usar UUID o incrementar manualmente)
        query_max_id = """
            SELECT MAX(ID) as max_id
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
        """
        query_job_max_id = client.query(query_max_id)
        max_id_row = next(query_job_max_id.result(), None)
        nuevo_id = (max_id_row['max_id'] + 1) if max_id_row and max_id_row['max_id'] is not None else 1

        # Construir la consulta de inserción
        query_insert = """
            INSERT INTO `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` 
            (ID, AnestesistaID, Fecha, TurnoID, Disponible, FechaRegistro)
            VALUES 
            (@nuevo_id, @anestesista_id, @fecha, @turno_id, @disponible, @fecha_registro)
        """
        job_config_insert = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("nuevo_id", "INT64", nuevo_id),  # Generar nuevo ID
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),  # Asegurarse de que sea tipo DATE
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
                bigquery.ScalarQueryParameter("disponible", "BOOL", disponible),
                bigquery.ScalarQueryParameter("fecha_registro", "DATE", fecha_registro)
            ]
        )

        # Ejecutar la consulta de inserción
        query_job_insert = client.query(query_insert, job_config=job_config_insert)
        query_job_insert.result()  # Espera a que termine la consulta
        print(f"Disponibilidad registrada exitosamente con ID {nuevo_id}.")
        return True

    except Exception as e:
        print(f"Error al registrar disponibilidad: {e}")
        return False
 
def actualizar_disponibilidad(anestesista_id, fecha, turno_id, nueva_fecha, nuevo_turno_id):
    """
    Actualiza la disponibilidad para un anestesista, basado en los parámetros de fecha y turno existentes.
    """
    try:
        # Asegurarnos de que las fechas sean de tipo datetime.date
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha
        nueva_fecha_date = nueva_fecha.date() if isinstance(nueva_fecha, datetime) else nueva_fecha

        # Verificar si existe la disponibilidad para el anestesista, fecha y turno
        query_existencia = """
            SELECT ID
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
                AND Fecha = @fecha
                AND TurnoID = @turno_id
        """

        job_config_existencia = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),  # Asegurarse de que sea tipo DATE
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
            ]
        )

        # Ejecutar la consulta para verificar si el registro existe
        query_job_existencia = client.query(query_existencia, job_config=job_config_existencia)
        result_existencia = query_job_existencia.result()
        row = next(result_existencia, None)
        
        if not row:
            print("No existe esa disponibilidad registrada para actualizar.")
            return False

        registro_id = row["ID"]

        # Construir la consulta de actualización
        query_update = """
            UPDATE `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            SET Fecha = @nueva_fecha, TurnoID = @nuevo_turno_id
            WHERE ID = @registro_id
        """
        
        job_config_update = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("registro_id", "INT64", registro_id),
                bigquery.ScalarQueryParameter("nueva_fecha", "DATE", nueva_fecha_date),  # Nueva fecha
                bigquery.ScalarQueryParameter("nuevo_turno_id", "INT64", nuevo_turno_id)  # Nuevo turno ID
            ]
        )

        # Ejecutar la consulta de actualización
        query_job_update = client.query(query_update, job_config=job_config_update)
        query_job_update.result()  # Espera a que termine la consulta
        print(f"Disponibilidad actualizada exitosamente.")
        return True

    except Exception as e:
        print(f"Error al actualizar disponibilidad: {e}")
        return False


def eliminar_disponibilidad(anestesista_id, fecha, turno_id):
    """
    Intenta eliminar un registro de disponibilidad para un anestesista, fecha y turno específicos.
    Si no se encuentra el registro, retorna un mensaje indicando que no existe.
    """
    try:
        # Asegurarnos de que la fecha esté en formato DATE
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Verificar si el registro existe
        query_existencia = """
            SELECT COUNT(*) as count
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
                AND Fecha = @fecha
                AND TurnoID = @turno_id
        """

        job_config_existencia = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
            ]
        )

        query_job_existencia = client.query(query_existencia, job_config=job_config_existencia)
        result_existencia = query_job_existencia.result()
        count_row = next(result_existencia, None)

        if count_row and count_row["count"] == 0:
            print("No se encontró el registro de disponibilidad para eliminar.")
            return "No se encontró el registro de disponibilidad para eliminar."

        # Si el registro existe, proceder con la eliminación
        query_delete = """
            DELETE FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
                AND Fecha = @fecha
                AND TurnoID = @turno_id
        """

        job_config_delete = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
            ]
        )

        query_job_delete = client.query(query_delete, job_config=job_config_delete)
        query_job_delete.result()  # Espera a que la eliminación termine

        print("Disponibilidad eliminada exitosamente.")
        return "Disponibilidad eliminada exitosamente."

    except Exception as e:
        print(f"Error al eliminar disponibilidad: {e}")
        return f"Error al eliminar disponibilidad: {e}"

def obtener_disponibilidad_fechaHora(fecha, turno_id):

    """
    Retorna los nombres completos de los anestesistas disponibles en una fecha y turno específicos.
    """
    try:
        # Asegurarnos de que fecha sea tipo DATE
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Consulta SQL para obtener los nombres completos de los anestesistas disponibles
        query = """
            SELECT A.NombreCompleto
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` D
            INNER JOIN `keen-defender-438815-v9.gestionanestesistas.Anestesistas` A
            ON D.AnestesistaID = A.id
            WHERE D.Fecha = @fecha
                AND D.TurnoID = @turno_id
                AND D.Disponible = TRUE
                AND A.Activo = TRUE  -- Filtrar solo anestesistas activos
        """

        # Configurar los parámetros de la consulta
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
            ]
        )

        # Ejecutar la consulta
        query_job = client.query(query, job_config=job_config)
        result = query_job.result()  # Esperar a que la consulta termine

        # Convertir los resultados a una lista de nombres completos
        nombres_anestesistas = [row["NombreCompleto"] for row in result]

        if not nombres_anestesistas:
            return "No hay anestesistas disponibles para la fecha y turno especificados."

        return nombres_anestesistas

    except Exception as e:
        print(f"Error al obtener nombres de anestesistas disponibles: {e}")
        return f"Error al obtener nombres de anestesistas disponibles: {e}"

from datetime import datetime

def verificar_disponibilidad(anestesista_id, fecha):
    try:
        # Asegurarse de que fecha esté en formato DATE (sin tiempo)
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Consulta SQL en BigQuery
        query = """
            SELECT *
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
              AND Fecha >= @fecha
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
            ]
        )

        query_job = client.query(query, job_config=job_config)
        result = query_job.result()  # Espera a que la consulta termine

        rows = list(result)
        if rows:
            return {"disponibilidades": rows}
        else:
            return {"mensaje": "No hay disponibilidades registradas para el anestesista en la fecha solicitada."}

    except Exception as e:
        print(f"Error al verificar disponibilidad: {e}")
        return {"error": f"Error al verificar disponibilidad: {str(e)}"}

def verificar_disponibilidadFecha(anestesista_id, fecha):
    try:
        # Asegurarse de que fecha esté en formato DATE (sin tiempo)
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Consulta SQL en BigQuery
        query = """
            SELECT *
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE AnestesistaID = @anestesista_id
              AND Fecha >= @fecha
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
            ]
        )

        query_job = client.query(query, job_config=job_config)
        result = query_job.result()  # Espera a que la consulta termine

        rows = list(result)
        if rows:
            return {"disponibilidades": rows}
        else:
            return {"mensaje": "No hay disponibilidades registradas para el anestesista en la fecha solicitada."}

    except Exception as e:
        print(f"Error al verificar disponibilidad: {e}")
        return {"error": f"Error al verificar disponibilidad: {str(e)}"}

def obtener_toda_disponibilidad_anestesistas():
    """Obtiene la disponibilidad de todos los anestesistas en BigQuery."""
    try:
        query = """
            SELECT id, AnestesistaID, Fecha, TurnoID, Disponible
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
        """
        query_job = client.query(query)
        resultados = query_job.result()
        disponibilidad = [dict(row) for row in resultados]
        return disponibilidad
    except Exception as e:
        print(f"Ocurrió un error al consultar BigQuery: {e}")
        return 
    
    
def obtener_toda_necesidad_quirofanos():
    """Obtiene la necesidad de todos los quirofanos en BigQuery."""
    try:
        query = """
            SELECT *
            FROM `keen-defender-438815-v9.gestionanestesistas.NecesidadesQuirofanos`
        """
        query_job = client.query(query)
        resultados = query_job.result()
        necesidad = [dict(row) for row in resultados]
        return necesidad
    except Exception as e:
        print(f"Ocurrió un error al consultar BigQuery: {e}")
        return 
    

def registrar_necesidad_quirofano(quirofano_id, fecha, turno_id, necesita_cobertura=True):
    """
    Registra una necesidad para un quirófano en una fecha y turno específicos,
    incluyendo el campo NecesitaCobertura.
    """
    try:
        # Asegurarnos de que fecha sea de tipo datetime.date
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Fecha y hora actual para el campo FechaRegistro
        fecha_registro = datetime.now()  # Guardar la fecha y hora exacta del registro

        # Verificar si ya existe un registro para el quirófano, fecha y turno
        query_existencia = """
            SELECT COUNT(*) as count
            FROM `keen-defender-438815-v9.gestionanestesistas.NecesidadesQuirofanos`
            WHERE QuirofanoID = @quirofano_id
                AND Fecha = @fecha
                AND TurnoID = @turno_id
        """

        job_config_existencia = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
            ]
        )

        # Ejecutar la consulta para verificar si el registro ya existe
        query_job_existencia = client.query(query_existencia, job_config=job_config_existencia)
        result_existencia = query_job_existencia.result()
        count_row = next(result_existencia, None)
        if count_row and count_row['count'] > 0:
            print("Ya existe una necesidad registrada para este quirófano, fecha y turno.")
            return False

        # Generar un nuevo ID para la necesidad
        query_max_id = """
            SELECT MAX(ID) as max_id
            FROM `keen-defender-438815-v9.gestionanestesistas.NecesidadesQuirofanos`
        """
        query_job_max_id = client.query(query_max_id)
        max_id_row = next(query_job_max_id.result(), None)
        nuevo_id = (max_id_row['max_id'] + 1) if max_id_row and max_id_row['max_id'] is not None else 1

        # Construir la consulta de inserción
        query_insert = """
            INSERT INTO `keen-defender-438815-v9.gestionanestesistas.NecesidadesQuirofanos` 
            (ID, QuirofanoID, Fecha, TurnoID, FechaRegistro, NecesitaCobertura)
            VALUES 
            (@nuevo_id, @quirofano_id, @fecha, @turno_id, @fecha_registro, @necesita_cobertura)
        """
        job_config_insert = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("nuevo_id", "INT64", nuevo_id),
                bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
                bigquery.ScalarQueryParameter("fecha_registro", "TIMESTAMP", fecha_registro),
                bigquery.ScalarQueryParameter("necesita_cobertura", "BOOL", necesita_cobertura)
            ]
        )

        # Ejecutar la consulta de inserción
        query_job_insert = client.query(query_insert, job_config=job_config_insert)
        query_job_insert.result()  # Espera a que termine la consulta
        print(f"Necesidad registrada exitosamente con ID {nuevo_id}.")
        return True

    except Exception as e:
        print(f"Error al registrar necesidad: {e}")
        return False

def verificar_necesidad(quirofano_id, fecha, turno):
    try:
        # Asegurarse de que fecha esté en formato DATE (sin tiempo)
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Consulta SQL en BigQuery
        query = """
            SELECT NecesitaCobertura
            FROM `keen-defender-438815-v9.gestionanestesistas.NecesidadesQuirofanos`
            WHERE QuirofanoID = @quirofano_id
                AND Fecha = @fecha
                AND TurnoID = @turno
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),  # Pasar como datetime.date
                bigquery.ScalarQueryParameter("turno", "INT64", turno),
            ]
        )

        query_job = client.query(query, job_config=job_config)
        result = query_job.result()  # Espera a que la consulta termine

        rows = list(result)
        if rows:
            # Obtener el primer resultado
            row = rows[0]
            NecesitaCobertura = row['NecesitaCobertura']

            if NecesitaCobertura:
                return "El quirofano tiene la necesidad"
            else:
                return "El quirofano no tiene la necesidad"
        else:
            return "No se encontró necesidad para el quirofano en la fecha y turno especificados"

    except Exception as e:
        print(f"Error al verificar necesidad: {e}")


def asignar_anestesistas_a_quirofanos(fecha, turno_id, asignado_por, asignado_automatico=True, quirofano_id=None):
    """
    Asigna anestesistas a quirófanos en una fecha y turno específicos y marca su disponibilidad como false.

    Args:
        fecha (date): Fecha específica en formato date o string 'YYYY-MM-DD'.
        turno_id (int): ID del turno (1, 2, 3, etc.).
        asignado_por (int): ID del usuario que realiza la asignación.
        asignado_automatico (bool): Indica si la asignación es automática (True) o manual (False).
        quirofano_id (int, optional): ID del quirófano al que asignar al anestesista. Si no se pasa, se selecciona automáticamente.

    Returns:
        list: Lista de asignaciones realizadas.
    """
    try:
        client = bigquery.Client()

        # Convertir fecha a datetime.date si es necesario
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        print(f"[LOG] Fecha procesada: {fecha_date}, Turno: {turno_id}, Asignado por: {asignado_por}")

        # Validar si el quirófano ya está ocupado en la misma fecha y turno
        query_validar = """
            SELECT 1
            FROM `keen-defender-438815-v9.gestionanestesistas.Asignaciones`
            WHERE Fecha = @fecha AND TurnoID = @turno_id AND QuirofanoID = @quirofano_id AND Cancelado = FALSE
        """
        job_config_validar = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
                bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
            ]
        )
        query_job_validar = client.query(query_validar, job_config=job_config_validar)
        if query_job_validar.result().total_rows > 0:
            print(f"[LOG] Quirófano {quirofano_id} ya está ocupado en el turno {turno_id} para la fecha {fecha_date}.")
            return {
                "error": f"Quirófano {quirofano_id} ya está ocupado en el turno {turno_id} para la fecha {fecha_date}."
            }

        # Consulta para anestesistas disponibles
        query_disponibles = """
            SELECT DISTINCT AnestesistaID
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            WHERE Fecha = @fecha AND TurnoID = @turno_id AND Disponible = TRUE
        """
        job_config_disponibles = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
            ]
        )
        query_job_disponibles = client.query(query_disponibles, job_config=job_config_disponibles)
        anestesistas_disponibles = [row["AnestesistaID"] for row in query_job_disponibles]

        print(f"[LOG] Anestesistas disponibles encontrados: {anestesistas_disponibles}")

        if not anestesistas_disponibles:
            print("[LOG] No hay anestesistas disponibles en la fecha y turno especificados.")
            return {
                "error": "No hay anestesistas disponibles en la fecha y turno especificados."
            }

        # Crear asignaciones
        asignaciones_realizadas = []
        fecha_asignacion = datetime.now()

        for anestesista_id in anestesistas_disponibles:
            query_max_id = """
                SELECT MAX(ID) as max_id
                FROM `keen-defender-438815-v9.gestionanestesistas.Asignaciones`
            """
            query_job_max_id = client.query(query_max_id)
            max_id_row = next(query_job_max_id.result(), None)
            nuevo_id = (max_id_row["max_id"] + 1) if max_id_row and max_id_row["max_id"] is not None else 1

            print(f"[LOG] Generando nueva asignación con ID: {nuevo_id}")

            query_insert = """
                INSERT INTO `keen-defender-438815-v9.gestionanestesistas.Asignaciones`
                (ID, AnestesistaID, QuirofanoID, Fecha, TurnoID, AsignadoPor, AsignadoAutomatico, FechaAsignacion, Confirmado, Cancelado, MotivoCancelacion)
                VALUES
                (@nuevo_id, @anestesista_id, @quirofano_id, @fecha, @turno_id, @asignado_por, @asignado_automatico, @fecha_asignacion, FALSE, FALSE, NULL)
            """
            job_config_insert = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("nuevo_id", "INT64", nuevo_id),
                    bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                    bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
                    bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                    bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
                    bigquery.ScalarQueryParameter("asignado_por", "INT64", asignado_por),
                    bigquery.ScalarQueryParameter("asignado_automatico", "BOOL", asignado_automatico),
                    bigquery.ScalarQueryParameter("fecha_asignacion", "TIMESTAMP", fecha_asignacion),
                ]
            )
            query_job_insert = client.query(query_insert, job_config=job_config_insert)
            query_job_insert.result()

            # Marcar la disponibilidad como FALSE
            query_update_disponibilidad = """
                UPDATE `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
                SET Disponible = FALSE
                WHERE AnestesistaID = @anestesista_id AND Fecha = @fecha AND TurnoID = @turno_id
            """
            job_config_update = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
                    bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
                    bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
                ]
            )
            query_job_update = client.query(query_update_disponibilidad, job_config=job_config_update)
            query_job_update.result()

            asignaciones_realizadas.append({
                "ID": nuevo_id,
                "AnestesistaID": anestesista_id,
                "QuirofanoID": quirofano_id,
                "Fecha": fecha_date,
                "TurnoID": turno_id,
                "AsignadoPor": asignado_por,
                "AsignadoAutomatico": asignado_automatico,
                "FechaAsignacion": fecha_asignacion
            })

        print(f"[LOG] Asignaciones realizadas: {asignaciones_realizadas}")
        return asignaciones_realizadas

    except Exception as e:
        print(f"[ERROR] Error al asignar anestesistas: {e}")
        return {"error": str(e)}



def eliminar_asignacion_anestesista(quirofano_id, anestesista_id, fecha, turno_id):
    """
    Elimina una asignación específica de un anestesista en un quirófano, fecha y turno determinados.
    Luego, actualiza la disponibilidad del anestesista a TRUE.

    Parámetros:
        - quirofano_id (int): ID del quirófano.
        - anestesista_id (int): ID del anestesista.
        - fecha (date): Fecha de la asignación.
        - turno_id (int): ID del turno.
    """
    try:
        client = bigquery.Client()

        # Convertir fecha si es necesario
        fecha_date = fecha.date() if isinstance(fecha, datetime) else fecha

        # Construir la consulta para eliminar SOLO la asignación específica
        query = """
            DELETE FROM `keen-defender-438815-v9.gestionanestesistas.Asignaciones`
            WHERE QuirofanoID = @quirofano_id
            AND AnestesistaID = @anestesista_id
            AND Fecha = @fecha
            AND TurnoID = @turno_id
            LIMIT 1
        """
        
        query_params = [
            bigquery.ScalarQueryParameter("quirofano_id", "INT64", quirofano_id),
            bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
            bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
            bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id),
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job = client.query(query, job_config=job_config)
        query_job.result()  # Esperar ejecución

        print(f"[LOG] Asignación eliminada: Anestesista {anestesista_id} en Quirofano {quirofano_id}, Fecha {fecha_date}, Turno {turno_id}.")

        # Actualizar la disponibilidad del anestesista a TRUE
        update_query = """
            UPDATE `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            SET Disponible = TRUE
            WHERE AnestesistaID = @anestesista_id AND Fecha = @fecha AND TurnoID = @turno_id
        """
        
        update_params = [
            bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
            bigquery.ScalarQueryParameter("fecha", "DATE", fecha_date),
            bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
        ]

        update_job_config = bigquery.QueryJobConfig(query_parameters=update_params)
        update_job = client.query(update_query, job_config=update_job_config)
        update_job.result()  # Esperar ejecución

        print(f"[LOG] Disponibilidad restaurada: Anestesista {anestesista_id}, Fecha {fecha_date}, Turno {turno_id}.")
        
        return {"success": True, "message": "Asignación eliminada correctamente."}

    except Exception as e:
        print(f"[ERROR] Error al eliminar asignación: {e}")
        return {"success": False, "error": str(e)}



def obtener_eventos_calendario(
    start: Optional[date] = None,
    end: Optional[date] = None
):
    """
    Obtiene los eventos de disponibilidad de anestesistas con fecha actual o mayor.
    Si se proporciona `start` y `end`, esos valores se usan para filtrar.
    """
    try:
        # Si no se pasa una fecha de inicio, usar la fecha actual
        if not start:
            start = date.today()

        # Consulta base para obtener la disponibilidad de anestesistas
        query_disponibilidad = """
            SELECT 
                a.NombreCompleto AS AnestesistaNombre,
                d.Fecha, 
                t.NombreTurno AS TurnoNombre
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
            JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` a ON d.AnestesistaID = a.id
            JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Turnos` t ON d.TurnoID = t.id
            WHERE 
                d.Disponible = TRUE
                AND d.Fecha >= @start
        """

        # Si se pasa una fecha `end`, agregar filtro para la fecha final
        if end:
            query_disponibilidad += " AND d.Fecha <= @end"

        # Definir los parámetros de la consulta
        query_params = [bigquery.ScalarQueryParameter("start", "DATE", start)]
        if end:
            query_params.append(bigquery.ScalarQueryParameter("end", "DATE", end))

        # Configurar los parámetros de la consulta
        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job_disponibilidad = client.query(query_disponibilidad, job_config=job_config)

        # Obtener los resultados
        disponibilidad = [
            {
                "AnestesistaNombre": row["AnestesistaNombre"],
                "Fecha": row["Fecha"],
                "TurnoNombre": row["TurnoNombre"]
            }
            for row in query_job_disponibilidad
        ]

        # Procesar los resultados en formato de eventos
        eventos_disponibilidad = [
            {
                "title": f"Anestesista {item['AnestesistaNombre']} - Turno {item['TurnoNombre']}",
                "start": item["Fecha"].isoformat(),
                "color": "#007bff" if item["TurnoNombre"] == "Turno 1" else "#ff5733"
            }
            for item in disponibilidad
        ]

        return eventos_disponibilidad

    except Exception as e:
        print(f"[ERROR] Error al obtener eventos del calendario: {e}")
        return []

def obtener_eventos_calendarioAsignaciones(
    start: Optional[date] = None
):
    """
    Obtiene los eventos del calendario que incluyen solo las asignaciones de anestesistas a turnos,
    a partir del día de la consulta y para fechas futuras, además de mostrar el nombre del quirófano.
    """
    try:
        # Usar la fecha actual si no se pasa fecha
        if not start:
            start = date.today()

        print(f"Fechas de consulta: start={start}")

        # Consulta base para obtener las asignaciones futuras (a partir del start)
        query_asignaciones = """
            SELECT 
                a.AnestesistaID,
                an.NombreCompleto AS NombreAnestesista,
                a.Fecha,
                a.TurnoID,
                a.QuirofanoID
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Asignaciones` a
            INNER JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` an
                ON a.AnestesistaID = an.id
            INNER JOIN
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
                ON a.AnestesistaID = d.AnestesistaID
                AND a.Fecha = d.Fecha
                AND a.TurnoID = d.TurnoID
            WHERE 
                DATE(a.Fecha) >= @start
                AND d.Disponible = FALSE
            ORDER BY 
                a.Fecha, a.TurnoID, an.NombreCompleto;
        """

        # Agregar parámetros de fecha
        query_params = [
            bigquery.ScalarQueryParameter("start", "DATE", start)
        ]

        # Imprimir la consulta final para depuración
        print(f"Consulta SQL ejecutada: {query_asignaciones}")
        
        # Configurar los parámetros
        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job_asignaciones = client.query(query_asignaciones, job_config=job_config)

        # Obtener los resultados
        asignaciones = [
            {
                "AnestesistaNombre": row["NombreAnestesista"],
                "Fecha": row["Fecha"],
                "TurnoID": row["TurnoID"],
                "QuirofanoID": row["QuirofanoID"]
            }
            for row in query_job_asignaciones
        ]

        # Verificar si se encontraron resultados
        print(f"Asignaciones encontradas: {asignaciones}")

        # Procesar asignaciones para el calendario
        eventos_asignaciones = [
            {
                "title": f"Anestesista {item['AnestesistaNombre']} - Turno {item['TurnoID']} en Quirofano {item['QuirofanoID']}",
                "start": item["Fecha"].isoformat(),
                "color": "#007bff" if item["TurnoID"] == 1 else "#ff5733"
            }
            for item in asignaciones
        ]

        return eventos_asignaciones

    except Exception as e:
        print(f"[ERROR] Error al obtener eventos del calendario: {e}")
        return []


def obtener_eventos_calendario_anestesista(
    anestesista_id: Optional[int], 
    fecha: Optional[date], 
    turno: Optional[int]
):
    """
    Devuelve los anestesistas disponibles (no asignados) para esa fecha y turno
    desde la tabla Disponibilidad.
    """
    resultado = []
    try:
        # Construye la cláusula WHERE de forma dinámica
        filtros = []
        
        if anestesista_id is not None:
            filtros.append(f"AnestesistaID = {anestesista_id}")
        if fecha is not None:
            filtros.append(f"Fecha = '{fecha}'")  # BigQuery DATE usa formato YYYY-MM-DD
        if turno is not None:
            filtros.append(f"TurnoID = {turno}")

        # IMPORTANTE: Filtrar por quienes sí están marcados como disponibles
        filtros.append("Disponible = TRUE")
        
        # Si no hay filtros, 'filtro_sql' será ""
        filtro_sql = ""
        if filtros:
            filtro_sql = "WHERE " + " AND ".join(filtros)
        
        query = f"""
            SELECT 
                id,
                AnestesistaID,
                Fecha,
                TurnoID,
                Disponible,
                FechaRegistro
            FROM `keen-defender-438815-v9.gestionanestesistas.Disponibilidad`
            {filtro_sql}
        """

        query_job = client.query(query)
        results = query_job.result()

        for row in results:
            row_dict = dict(row.items())
            # ... formatear fechas si quieres ...
            resultado.append(row_dict)

    except Exception as e:
        print(f"Error al obtener eventos del calendario: {e}")

    return resultado


def obtener_anestesistas_disponibles(fecha, turno_id):
    """
    Obtiene una lista única de anestesistas disponibles para una fecha y turno específicos.

    Args:
        fecha (str): Fecha específica en formato 'YYYY-MM-DD'.
        turno_id (int): ID del turno.

    Returns:
        list: Lista de diccionarios con los IDs y nombres de los anestesistas disponibles.
    """
    try:
        client = bigquery.Client()
        
        query = """
            SELECT DISTINCT
                a.id AS AnestesistaID,
                a.NombreCompleto AS NombreAnestesista
            FROM
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
            INNER JOIN
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` a
                ON d.AnestesistaID = a.id
            WHERE
                d.Fecha = @fecha
                AND d.TurnoID = @turno_id
                AND d.Disponible = TRUE
            ORDER BY
                a.NombreCompleto;
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("fecha", "DATE", fecha),
                bigquery.ScalarQueryParameter("turno_id", "INT64", turno_id)
            ]
        )

        query_job = client.query(query, job_config=job_config)
        results = query_job.result()

        # Construir la lista de anestesistas
        anestesistas = [
            {"AnestesistaID": row.AnestesistaID, "NombreAnestesista": row.NombreAnestesista}
            for row in results
        ]

        return anestesistas

    except Exception as e:
        print(f"Error al obtener la lista de anestesistas: {e}")
        return []
    

def obtener_asignados_por_mes(mes, anio):
    """
    Obtiene la lista de anestesistas asignados en un mes y año específicos, sin filtrar por quirófano.
    Filtra únicamente los anestesistas cuya disponibilidad sea `TRUE` en la tabla `Disponibilidad`.

    Args:
        mes (int): Mes (1-12).
        anio (int): Año (e.g., 2024).

    Returns:
        list: Lista de diccionarios con los anestesistas asignados y su información.
    """
    try:
        client = bigquery.Client()

        query = """
            SELECT 
                a.AnestesistaID,
                an.NombreCompleto AS NombreAnestesista,
                a.Fecha,
                a.TurnoID,
                a.QuirofanoID
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Asignaciones` a
            INNER JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` an
                ON a.AnestesistaID = an.id
            INNER JOIN
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
                ON a.AnestesistaID = d.AnestesistaID
                AND d.Fecha = d.Fecha
                AND d.TurnoID = d.TurnoID
            WHERE 
                EXTRACT(YEAR FROM a.Fecha) = @anio
                AND EXTRACT(MONTH FROM a.Fecha) = @mes
                AND d.Disponible = FALSE
            ORDER BY 
                a.Fecha, a.TurnoID, an.NombreCompleto;
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("anio", "INT64", anio),
                bigquery.ScalarQueryParameter("mes", "INT64", mes)
            ]
        )

        query_job = client.query(query, job_config=job_config)
        results = query_job.result()

        # Construir la lista de anestesistas asignados
        asignados = [
            {
                "AnestesistaID": row.AnestesistaID,
                "NombreAnestesista": row.NombreAnestesista,
                "Fecha": row.Fecha,
                "TurnoID": row.TurnoID,
                "QuirofanoID": row.QuirofanoID
            }
            for row in results
        ]

        return asignados

    except Exception as e:
        print(f"[ERROR] Error al obtener anestesistas asignados: {e}")
        return []


def obtener_eventos_calendario_por_anestesista(
    anestesista_id: int, start: Optional[date] = None
):
    """
    Obtiene los eventos del calendario que incluyen solo las asignaciones de un anestesista específico,
    a partir del día de la consulta y para fechas futuras, además de mostrar el quirófano asociado.

    Args:
        anestesista_id (int): ID del anestesista para filtrar las asignaciones.
        start (date, optional): Fecha de inicio para buscar las asignaciones. Si no se pasa, se usa la fecha actual.

    Returns:
        list: Lista de eventos del calendario con asignaciones del anestesista.
    """
    try:
        # Usar la fecha actual si no se pasa fecha
        if not start:
            start = date.today()

        print(f"Fechas de consulta: start={start}, AnestesistaID={anestesista_id}")

        # Consulta base para obtener las asignaciones futuras (a partir del start) de un anestesista específico
        query_asignaciones = """
            SELECT 
                a.AnestesistaID,
                an.NombreCompleto AS NombreAnestesista,
                a.Fecha,
                a.TurnoID,
                a.QuirofanoID
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Asignaciones` a
            INNER JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` an
                ON a.AnestesistaID = an.id
            INNER JOIN
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
                ON a.AnestesistaID = d.AnestesistaID
                AND a.Fecha = d.Fecha
                AND a.TurnoID = d.TurnoID
            WHERE 
                a.AnestesistaID = @anestesista_id
                AND DATE(a.Fecha) >= @start
                AND d.Disponible = FALSE
            ORDER BY 
                a.Fecha, a.TurnoID;
        """

        # Agregar parámetros de consulta
        query_params = [
            bigquery.ScalarQueryParameter("anestesista_id", "INT64", anestesista_id),
            bigquery.ScalarQueryParameter("start", "DATE", start)
        ]

        # Imprimir la consulta final para depuración
        print(f"Consulta SQL ejecutada: {query_asignaciones}")

        # Configurar los parámetros
        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job_asignaciones = client.query(query_asignaciones, job_config=job_config)

        # Obtener los resultados
        asignaciones = [
            {
                "AnestesistaNombre": row["NombreAnestesista"],
                "Fecha": row["Fecha"],
                "TurnoID": row["TurnoID"],
                "QuirofanoID": row["QuirofanoID"]
            }
            for row in query_job_asignaciones
        ]

        # Verificar si se encontraron resultados
        print(f"Asignaciones encontradas: {asignaciones}")

        # Procesar asignaciones para el calendario
        eventos_asignaciones = [
            {
                "title": f"Turno {item['TurnoID']} en Quirofano {item['QuirofanoID']}",
                "fecha": item["Fecha"].isoformat()
            }
            for item in asignaciones
        ]

        return eventos_asignaciones

    except Exception as e:
        print(f"[ERROR] Error al obtener eventos del calendario: {e}")
        return []


def obtener_eventos_calendario_por_email_disponibilidad(email: str):
    """
    Obtiene los eventos de disponibilidad de un anestesista específico por su correo electrónico,
    para el mes actual y hasta el mismo día del mes siguiente.
    """
    try:
        # Calcular el rango de fechas: inicio del mes actual y la misma fecha del próximo mes
        today = date.today()
        start_date = today.replace(day=1)
        _, last_day = calendar.monthrange(today.year, today.month)
        end_date = (start_date + timedelta(days=last_day)).replace(day=today.day)

        # Consulta base para obtener la disponibilidad de anestesistas por email
        query_disponibilidad = """
            SELECT 
                a.NombreCompleto AS AnestesistaNombre,
                d.Fecha, 
                t.NombreTurno AS TurnoNombre
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Disponibilidad` d
            JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` a ON d.AnestesistaID = a.id
            JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Turnos` t ON d.TurnoID = t.id
            WHERE 
                d.Disponible = TRUE
                AND d.Fecha >= @start_date
                AND d.Fecha <= @end_date
                AND a.Email = @correo
        """

        # Definir los parámetros de la consulta
        query_params = [
            bigquery.ScalarQueryParameter("start_date", "DATE", start_date),
            bigquery.ScalarQueryParameter("end_date", "DATE", end_date),
            bigquery.ScalarQueryParameter("correo", "STRING", email)
        ]

        # Configurar los parámetros de la consulta
        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job_disponibilidad = client.query(query_disponibilidad, job_config=job_config)

        # Obtener los resultados
        disponibilidad = [
            {
                "AnestesistaNombre": row["AnestesistaNombre"],
                "Fecha": row["Fecha"],
                "TurnoNombre": row["TurnoNombre"]
            }
            for row in query_job_disponibilidad
        ]

        # Procesar los resultados en formato de eventos
        eventos_disponibilidad = [
            {
                "title": f"Anestesista {item['AnestesistaNombre']} - Turno {item['TurnoNombre']}",
                "start": item["Fecha"].isoformat(),
                "color": "#007bff" if item["TurnoNombre"] == "Turno 1" else "#ff5733"
            }
            for item in disponibilidad
        ]

        return eventos_disponibilidad

    except Exception as e:
        print(f"[ERROR] Error al obtener eventos del calendario: {e}")
        return []


def obtener_eventos_calendario_por_email_asignaciones(email: str):
    """
    Obtiene los eventos de asignaciones de un anestesista específico por su correo electrónico,
    para el mes actual y hasta el mismo día del mes siguiente.
    """
    try:
        # Calcular el rango de fechas: inicio del mes actual y la misma fecha del próximo mes
        today = date.today()
        start_date = today.replace(day=1)
        _, last_day = calendar.monthrange(today.year, today.month)
        end_date = (start_date + timedelta(days=last_day)).replace(day=today.day)

        # Consulta base para obtener las asignaciones futuras por email
        query_asignaciones = """
            SELECT 
                a.AnestesistaID,
                an.NombreCompleto AS NombreAnestesista,
                a.Fecha,
                a.TurnoID,
                a.QuirofanoID
            FROM 
                `keen-defender-438815-v9.gestionanestesistas.Asignaciones` a
            INNER JOIN 
                `keen-defender-438815-v9.gestionanestesistas.Anestesistas` an
                ON a.AnestesistaID = an.id
            WHERE 
                a.Fecha >= @start_date
                AND a.Fecha <= @end_date
                AND an.Email = @correo
            ORDER BY 
                a.Fecha, a.TurnoID, an.NombreCompleto;
        """

        # Definir los parámetros de la consulta
        query_params = [
            bigquery.ScalarQueryParameter("start_date", "DATE", start_date),
            bigquery.ScalarQueryParameter("end_date", "DATE", end_date),
            bigquery.ScalarQueryParameter("correo", "STRING", email)
        ]

        # Configurar los parámetros
        job_config = bigquery.QueryJobConfig(query_parameters=query_params)

        # Ejecutar la consulta
        query_job_asignaciones = client.query(query_asignaciones, job_config=job_config)

        # Obtener los resultados
        asignaciones = [
            {
                "AnestesistaNombre": row["NombreAnestesista"],
                "Fecha": row["Fecha"],
                "TurnoID": row["TurnoID"],
                "QuirofanoID": row["QuirofanoID"]
            }
            for row in query_job_asignaciones
        ]

        # Procesar asignaciones para el calendario
        eventos_asignaciones = [
            {
                "title": f"Anestesista {item['AnestesistaNombre']} - Turno {item['TurnoID']} en Quirofano {item['QuirofanoID']}",
                "start": item["Fecha"].isoformat(),
                "color": "#007bff" if item["TurnoID"] == 1 else "#ff5733"
            }
            for item in asignaciones
        ]

        return eventos_asignaciones

    except Exception as e:
        print(f"[ERROR] Error al obtener eventos del calendario: {e}")
        return []


def obtener_asignaciones_proximas_48h() -> List[Dict]:
    """
    Obtiene la lista de asignaciones de anestesistas dentro de las próximas 48 horas.
    
    Returns:
        List[Dict]: Lista de asignaciones con información del anestesista y su turno.
    """
    client = bigquery.Client()

    query = """
        SELECT
            an.NumeroTelefono AS TelefonoAnestesista,
            an.NombreCompleto AS NombreAnestesista,
            CONCAT(
                q.NombreQuirofano, ', turno ', t.NombreTurno, ', ', FORMAT_DATE('%d/%m/%y', asg.Fecha)
            ) AS InformacionTurno
        FROM 
            `keen-defender-438815-v9.gestionanestesistas.Asignaciones` asg
        JOIN 
            `keen-defender-438815-v9.gestionanestesistas.Anestesistas` an ON asg.AnestesistaID = an.id
        JOIN 
            `keen-defender-438815-v9.gestionanestesistas.Turnos` t ON asg.TurnoID = t.id
        JOIN 
            `keen-defender-438815-v9.gestionanestesistas.Quirofanos` q ON asg.QuirofanoID = q.id
        WHERE 
            asg.Cancelado = FALSE
            AND DATE_DIFF(asg.Fecha, CURRENT_DATE(), DAY) <= 2
            AND DATE_DIFF(asg.Fecha, CURRENT_DATE(), DAY) >= 0
        ORDER BY 
            asg.Fecha, t.NombreTurno, an.NombreCompleto;
    """

    query_job = client.query(query)

    resultados = query_job.result()
    asignaciones = [
        {
            "TelefonoAnestesista": row["TelefonoAnestesista"],
            "NombreAnestesista": row["NombreAnestesista"],
            "InformacionTurno": row["InformacionTurno"]
        }
        for row in resultados
    ]
    return asignaciones


def subir_asignaciones_a_sheets(asignaciones):
    """
    Guarda las asignaciones en el Google Sheet.

    Args:
        asignaciones (List[Dict]): Lista de asignaciones con la información de:
            - TelefonoAnestesista
            - NombreAnestesista
            - InformacionTurno
    """
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    SHEET_ID = '1zsDvBzcJcFp6kZvg8rXzELdIr5245IC7UrPbJwyD7AU'
    RANGE_NAME = 'Seguimientos!A:D'

    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'key.json', SCOPES)
            creds = flow.run_local_server(port=3000)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()

        # Prepara los valores para insertar
        values = []
        for asignacion in asignaciones:
            values.append([
                '34'+asignacion["TelefonoAnestesista"],  # Columna A
                asignacion["NombreAnestesista"],    # Columna B
                asignacion["InformacionTurno"],     # Columna C
                "Enviar"                            # Columna D
            ])

        # Llama a la API de Google Sheets para agregar los datos
        sheet.values().append(
            spreadsheetId=SHEET_ID,
            range=RANGE_NAME,
            valueInputOption="USER_ENTERED",
            body={"values": values}
        ).execute()

        print("Asignaciones subidas exitosamente al Google Sheet.")
    except Exception as err:
        print(f"Error al guardar asignaciones en Google Sheets: {err}")


def guardar_asignaciones_proximas_en_sheets():
    """
    Obtiene las asignaciones de los próximos 48 horas y las guarda en el Google Sheet.
    """
    # Obtiene las asignaciones
    asignaciones = obtener_asignaciones_proximas_48h()

    # Sube las asignaciones al Google Sheet
    subir_asignaciones_a_sheets(asignaciones)
