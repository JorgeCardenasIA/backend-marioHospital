import uvicorn 
from datetime import date
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query 
from google.cloud import bigquery
from pydantic import BaseModel 
from common.db_operations import *
from google.oauth2 import service_account  
from typing import Optional           
from fastapi.middleware.cors import CORSMiddleware  #
from fastapi.encoders import jsonable_encoder

credentials = service_account.Credentials.from_service_account_file('./keen-defender-438815-v9-4f0d3951e180.json')
bigquery_client = bigquery.Client(credentials=credentials)


app = FastAPI()

load_dotenv()

app.add_middleware(
    CORSMiddleware,
    allow_origins= ["*"] ,            # Orígenes permitidos
    allow_credentials=True,           # Permitir credenciales
    allow_methods=["*"],              # Métodos HTTP permitidos
    allow_headers=["*"],              # Headers permitidos
)

@app.get("/anestesistas/")
def get_obtener_anestesistas():
    """
    Endpoint para obtener la lista de anestesistas disponibles.
    """
    try:
        return {"anestesistas": obtener_anestesistas()}
    except Exception as e:
        return {"error": f"Error al obtener anestesistas: {str(e)}"}


@app.get("/anestesistas_desactivados/")
def get_obtener_anestesistas_desactivados():
    """
    Endpoint para obtener la lista de anestesistas disponibles.
    """
    try:
        return {"anestesistas": obtener_anestesistas_desactivados()}
    except Exception as e:
        return {"error": f"Error al obtener anestesistas: {str(e)}"}
 

@app.get("/anestesistas_completo/")
def get_obtener_anestesistas_completo():
    """
    Endpoint para obtener la lista de anestesistas disponibles.
    """
    try:
        return {"anestesistas": obtener_anestesistas_completo()}
    except Exception as e:
        return {"error": f"Error al obtener anestesistas: {str(e)}"}

class Anestesista(BaseModel):
    nombre_completo: str
    nick: str
    numero_colegiado: str
    email: str
    numero_telefono: str
    activo: bool = True


@app.get("/turnos/")
def get_obtener_turnos():
    """
    Endpoint para obtener la lista de turnos activos.
    """
    try:
        return {"turnos": obtener_turnos()}
    except Exception as e:
        return {"error": f"Error al obtener turnos: {str(e)}"}

@app.get("/quirofanos/")
def get_obtener_quirofanos():
    """
    Endpoint para obtener la lista de quirófanos disponibles.
    """
    try:
        return {"quirofanos": obtener_quirofanos()}
    except Exception as e:
        return {"error": f"Error al obtener quirófanos: {str(e)}"}


@app.get("/disponibilidad-anestesistas/")
def get_obtener_toda_disponibilidad_anestesistas():
    """
    Endpoint para obtener la disponibilidad de todos los anestesistas.
    """
    try:
        disponibilidad = obtener_toda_disponibilidad_anestesistas()
        if disponibilidad is not None:
            return {"disponibilidad": disponibilidad}
        else:
            return {"mensaje": "No se pudo obtener la disponibilidad de anestesistas."}
    except Exception as e:
        return {"error": f"Error al obtener la disponibilidad de anestesistas: {str(e)}"}


@app.get("/necesidad-quirofanos/")
def get_obtener_toda_necesidad_quirofanos():
    """
    Endpoint para obtener la necesidad de todos los quirófanos.
    """
    try:
        necesidad = obtener_toda_necesidad_quirofanos()
        if necesidad is not None:
            return {"necesidad": necesidad}
        else:
            return {"mensaje": "No se pudo obtener la necesidad de quirófanos."}
    except Exception as e:
        return {"error": f"Error al obtener la necesidad de quirófanos: {str(e)}"}


@app.get("/eventos-calendario/")
def get_obtener_eventos_calendario(
    start: Optional[date] = Query(None, description="Fecha de inicio en formato YYYY-MM-DD"),
    end: Optional[date] = Query(None, description="Fecha de fin en formato YYYY-MM-DD")
):
    """
    Endpoint para obtener eventos del calendario que incluyen
    la disponibilidad de anestesistas y las necesidades de quirófanos.
    """
    try:
        eventos = obtener_eventos_calendario(start=start, end=end)
        return {"eventos": eventos}
    except Exception as e:
        return {"error": f"Error al obtener eventos del calendario: {str(e)}"}


@app.get("/eventos-calendario-anestesista/")
def get_obtener_eventos_calendario(
    anestesista_id: Optional[int] = Query(None, description="ID del anestesista"),
    fecha: Optional[date]        = Query(None, description="Fecha en formato YYYY-MM-DD"),
    turno: Optional[int]         = Query(None, description="ID del turno (ej. 1=Mañana)")
):
    """
    Endpoint para obtener eventos del calendario, filtrados por:
    - AnestesistaID (opcional)
    - Fecha (opcional)
    - TurnoID (opcional)
    """
    try:
        eventos = obtener_eventos_calendario_anestesista(anestesista_id, fecha, turno)
        if not eventos:
            return {"mensaje": "No hay eventos para los filtros especificados"}
        return {"eventos": eventos}
    except Exception as e:
        return {"error": f"Error al obtener eventos del calendario: {str(e)}"}


@app.get("/eventos-calendarioAsignaciones/")
def get_obtener_eventos_calendario(
    start: Optional[date] = Query(None, description="Fecha de inicio en formato YYYY-MM-DD")
):
    """
    Endpoint para obtener las asignaciones a partir del día de la consulta y para fechas futuras.
    """
    try:
        eventos = obtener_eventos_calendarioAsignaciones(start=start)
        return {"eventos": eventos}
    except Exception as e:
        return {"error": f"Error al obtener eventos: {str(e)}"}


@app.get("/anestesistas-disponibles-dia/")
def get_anestesistas_disponibles(
    fecha: Optional[date] = Query(..., description="Fecha en formato YYYY-MM-DD"),
    turno_id: Optional[int] = Query(..., description="ID del turno")
):
    """
    Endpoint para obtener la lista de anestesistas disponibles para una fecha y turno específicos.
    """
    try:
        anestesistas = obtener_anestesistas_disponibles(fecha=str(fecha), turno_id=turno_id)
        return {"anestesistas": anestesistas}
    except Exception as e:
        return {"error": f"Error al obtener anestesistas: {str(e)}"}


@app.get("/asignados-por-mes/")
def get_asignados_por_mes(
    mes: Optional[int] = Query(..., ge=1, le=12, description="Mes en formato numérico (1-12)"),
    anio: Optional[int] = Query(..., description="Año en formato numérico (e.g., 2024)")
):
    """
    Endpoint para obtener la lista de anestesistas asignados en un mes y año específicos.
    """
    try:
        asignados = obtener_asignados_por_mes(mes=mes, anio=anio)
        return {"asignados": asignados}
    except Exception as e:
        return {"error": f"Error al obtener anestesistas asignados: {str(e)}"}


@app.get("/asignaciones-por-anestesista/")
def get_asignaciones_por_anestesista(
    anestesista_id: int = Query(..., description="ID del anestesista"),
    start: Optional[date] = Query(None, description="Fecha de inicio para las asignaciones (opcional)")
):
    """
    Endpoint para obtener la lista de asignaciones de un anestesista específico a partir de una fecha dada.

    Args:
        anestesista_id (int): ID del anestesista.
        start (date, optional): Fecha de inicio para filtrar asignaciones. Si no se proporciona, se toma la fecha actual.

    Returns:
        dict: Lista de asignaciones filtradas por anestesista y fecha.
    """
    try:
        # Llama a la función que obtiene los eventos de calendario por anestesista
        asignaciones = obtener_eventos_calendario_por_anestesista(
            anestesista_id=anestesista_id, start=start
        )
        return {"asignaciones": asignaciones}
    except Exception as e:
        return {"error": f"Error al obtener asignaciones para el anestesista {anestesista_id}: {str(e)}"}


@app.get("/disponibilidad-por-email/")
def get_disponibilidad_por_email(
    email: str = Query(..., description="Correo electrónico del anestesista")
):
    """
    Endpoint para obtener la disponibilidad de un anestesista específico basado en su correo electrónico,
    para el mes actual y hasta la misma fecha del mes siguiente.

    Args:
        email (str): Correo electrónico del anestesista.

    Returns:
        dict: Lista de eventos de disponibilidad para el calendario.
    """
    try:
        disponibilidad = obtener_eventos_calendario_por_email_disponibilidad(email=email)
        return {"disponibilidad": disponibilidad}
    except Exception as e:
        return {"error": f"Error al obtener disponibilidad para el anestesista con email {email}: {str(e)}"}


@app.get("/asignaciones-por-email/")
def get_asignaciones_por_email(
    email: str = Query(..., description="Correo electrónico del anestesista")
):
    """
    Endpoint para obtener las asignaciones de un anestesista específico basado en su correo electrónico,
    para el mes actual y hasta la misma fecha del mes siguiente.

    Args:
        email (str): Correo electrónico del anestesista.

    Returns:
        dict: Lista de eventos de asignaciones para el calendario.
    """
    try:
        asignaciones = obtener_eventos_calendario_por_email_asignaciones(email=email)
        return {"asignaciones": asignaciones}
    except Exception as e:
        return {"error": f"Error al obtener asignaciones para el anestesista con email {email}: {str(e)}"}


@app.get("/asignaciones-proximas-48h/")
def get_asignaciones_proximas_48h():
    """
    Endpoint para obtener la lista de asignaciones dentro de las próximas 48 horas.
    
    Returns:
        dict: Lista de asignaciones con información del anestesista y su turno.
    """
    try:
        asignaciones = obtener_asignaciones_proximas_48h()
        return {"asignaciones": asignaciones}
    except Exception as e:
        return {"error": f"Error al obtener asignaciones: {str(e)}"}


@app.get("/asignaciones-proximas-48h-sheet/")
def subir_asignaciones_proximas():
    """
    Endpoint para subir las asignaciones de los próximos 48 horas al Google Sheet.
    """
    try:
        guardar_asignaciones_proximas_en_sheets()
        return {"message": "Asignaciones subidas correctamente al Google Sheet."}
    except Exception as e:
        return {"error": f"Error al subir las asignaciones: {str(e)}"}


@app.get("/buscar-anestesista/")
def buscar_anestesista(
    nombre: str = Query(..., description="Nombre del anestesista")
):
    """
    Endpoint para obtener las/los anestesistas por el nombre.

    Args:
        nombre (str): Nombre a buscar.
    """
    try:
        asignaciones = buscar_anestesistas_fuzzy(nombre)
        return {"asignaciones": asignaciones}
    except Exception as e:
        return {"error": f"Error al obtener la informacion del anestesista: {str(e)}"}
    
# Modelo de entrada para el endpoint
class DisponibilidadRequest(BaseModel):
    anestesista_id: int
    fecha: date

@app.post("/verificar-disponibilidad/")
def post_verificar_disponibilidad(request: DisponibilidadRequest):
    """
    Endpoint para verificar la disponibilidad de un anestesista en una fecha y turno específicos.
    """
    try:
        mensaje = verificar_disponibilidad(
            anestesista_id=request.anestesista_id,
            fecha=request.fecha
        )
        return {"mensaje": mensaje}
    except Exception as e:
        return {"error": f"Error al verificar disponibilidad: {str(e)}"}


class DisponibilidadFechaRequest(BaseModel):
    anestesista_id: int
    fecha: date

# Endpoint para verificar la disponibilidad de un anestesista
@app.post("/verificar-disponibilidadFecha/")
def post_verificar_disponibilidad(request: DisponibilidadFechaRequest):
    """
    Endpoint para verificar la disponibilidad de un anestesista en una fecha especificada.
    """
    try:
        # Llamamos a la función para obtener la disponibilidad
        respuesta = verificar_disponibilidadFecha(
            anestesista_id=request.anestesista_id,
            fecha=request.fecha
        )
        return respuesta
    except Exception as e:
        return {"error": f"Error al verificar disponibilidad: {str(e)}"}
    

    
# Modelo de entrada para el endpoint
class RegistrarDisponibilidadRequest(BaseModel):
    anestesista_id: int
    fecha: date
    turno_id: int
    disponible: bool = True

@app.post("/registrar-disponibilidad/")
def post_registrar_disponibilidad(request: RegistrarDisponibilidadRequest):
    """
    Endpoint para registrar la disponibilidad de un anestesista.
    """
    try:
        resultado = registrar_disponibilidad(
            anestesista_id=request.anestesista_id,
            fecha=request.fecha,
            turno_id=request.turno_id,
            disponible=request.disponible
        )
        if resultado:
            return {"mensaje": "Disponibilidad registrada exitosamente."}
        else:
            return {"mensaje": "La disponibilidad ya existe o no se pudo registrar."}
    except Exception as e:
        return {"error": f"Error al registrar disponibilidad: {str(e)}"}


class ActualizarDisponibilidadRequest(BaseModel):
    anestesista_id: int
    fecha: date
    turno_id: int
    nueva_fecha: date
    nuevo_turno_id: int

class EliminarDisponibilidadRequest(BaseModel):
    anestesista_id: int
    fecha: date
    turno_id: int
  
@app.post("/eliminar-disponibilidad/")
def post_eliminar_disponibilidad(request: EliminarDisponibilidadRequest):
    """
    Endpoint para eliminar la disponibilidad de un anestesista en una fecha y turno específicos.
    """
    try:
        mensaje = eliminar_disponibilidad(
            anestesista_id=request.anestesista_id,
            fecha=request.fecha,
            turno_id=request.turno_id
        )
        return {"mensaje": mensaje}
    except Exception as e:
        return {"error": f"Error al eliminar disponibilidad: {str(e)}"}


# Modelo de entrada para el endpoint
class NecesidadRequest(BaseModel):
    quirofano_id: int
    fecha: date
    turno: int

@app.post("/verificar-necesidad/")
def post_verificar_necesidad(request: NecesidadRequest):
    """
    Endpoint para verificar la necesidad de un quirofano en una fecha y turno específicos.
    """
    try:
        mensaje = verificar_necesidad(
            quirofano_id=request.quirofano_id,
            fecha=request.fecha,
            turno=request.turno
        )
        return {"mensaje": mensaje}
    except Exception as e:
        return {"error": f"Error al verificar necesidad: {str(e)}"}

class RegistrarNecesidadQuirofanoRequest(BaseModel):
    quirofano_id: int
    fecha: date
    turno_id: int
    necesita_cobertura: bool = True
    
@app.post("/registrar-necesidad-quirofano/")
def post_registrar_necesidad_quirofano(request: RegistrarNecesidadQuirofanoRequest):
    """
    Endpoint para registrar una necesidad para un quirófano en una fecha y turno específicos.
    """
    try:
        resultado = registrar_necesidad_quirofano(
            quirofano_id=request.quirofano_id,
            fecha=request.fecha,
            turno_id=request.turno_id,
            necesita_cobertura=request.necesita_cobertura
        )
        if resultado:
            return {"mensaje": "Necesidad registrada exitosamente."}
        else:
            return {"mensaje": "La necesidad ya existe o no se pudo registrar."}
    except Exception as e:
        return {"error": f"Error al registrar la necesidad: {str(e)}"}


# Modelo de entrada para el endpoint
# Modelo actualizado
class AsignarAnestesistasRequest(BaseModel):
    fecha: date
    turno_id: int
    anestesista_id: int  # Cambiado desde "asignado_por"
    quirofano_id: int    # Nuevo campo agregado

@app.post("/asignar-anestesistas/")
def post_asignar_anestesistas_a_quirofanos(request: AsignarAnestesistasRequest):
    """
    Endpoint para asignar anestesistas disponibles a quirófanos con necesidad en una fecha y turno específicos.
    """
    try:
        asignaciones = asignar_anestesistas_a_quirofanos(
            fecha=request.fecha,
            turno_id=request.turno_id,
            asignado_por=request.anestesista_id,  # Cambiado a "anestesista_id"
            quirofano_id=request.quirofano_id     # Nuevo parámetro agregado
        )
        if asignaciones:
            return {"mensaje": "Asignaciones realizadas exitosamente.", "asignaciones": asignaciones}
        else:
            return {"mensaje": "No se pudieron realizar asignaciones. Verifique si hay disponibilidad."}
    except Exception as e:
        return {"error": f"Error al asignar anestesistas: {str(e)}"}


# Modelo de entrada para el endpoint
class EliminarAsignacionRequest(BaseModel):
    quirofano_id: int
    anestesista_id: Optional[int] = None
    fecha: Optional[date] = None
    turno_id: Optional[int] = None

@app.post("/eliminar-asignacion/")
def post_eliminar_asignacion_anestesista(request: EliminarAsignacionRequest):
    """
    Endpoint para eliminar asignaciones de anestesistas a quirófanos con base en los criterios especificados.
    """
    try:
        resultado = eliminar_asignacion_anestesista(
            quirofano_id=request.quirofano_id,
            anestesista_id=request.anestesista_id,
            fecha=request.fecha,
            turno_id=request.turno_id
        )
        if resultado:
            return {"mensaje": "Asignaciones eliminadas exitosamente."}
        else:
            return {"mensaje": "No se pudieron eliminar las asignaciones. Verifique los criterios proporcionados."}
    except Exception as e:
        return {"error": f"Error al eliminar asignaciones: {str(e)}"}

@app.post("/agregar_anestesistas/")
def endpoint_agregar_anestesista(anestesista: Anestesista):
    """
    Endpoint para agregar un nuevo anestesista con id autoincremental.
    """
    resultado = agregar_anestesista(
        nombre_completo=anestesista.nombre_completo,
        nick=anestesista.nick,
        numero_colegiado=anestesista.numero_colegiado,
        email=anestesista.email,
        numero_telefono=anestesista.numero_telefono,
        activo=anestesista.activo
    )
    if "error" in resultado:
        raise HTTPException(status_code=500, detail=resultado["error"])
    return resultado


@app.put("/desactivar_anestesista/{id}/")
def endpoint_desactivar_anestesista(id: int):
    """
    Endpoint para desactivar (poner 'Activo' en False) a un anestesista basado en su id.
    """
    resultado = desactivar_anestesista(id=id)
    if "error" in resultado:
        raise HTTPException(status_code=500, detail=resultado["error"])
    return resultado

@app.put("/activar_anestesista/{id}/")
def endpoint_activar_anestesista(id: int):
    """
    Endpoint para activar (poner 'Activo' en True) a un anestesista basado en su id.
    """
    resultado = activar_anestesista(id=id)
    if "error" in resultado:
        raise HTTPException(status_code=500, detail=resultado["error"])
    return resultado


@app.put("/actualizar-disponibilidad/")
def put_actualizar_disponibilidad(request: ActualizarDisponibilidadRequest):
    """
    Endpoint para actualizar la disponibilidad de un anestesista.
    """
    try:
        resultado = actualizar_disponibilidad(
            anestesista_id=request.anestesista_id,
            fecha=request.fecha,
            turno_id=request.turno_id,
            nueva_fecha=request.nueva_fecha,
            nuevo_turno_id=request.nuevo_turno_id
        )
        if resultado:
            return {"mensaje": "Disponibilidad actualizada exitosamente."}
        else:
            return {"mensaje": "No se encontró la disponibilidad para actualizar."}
    except Exception as e:
        return {"error": f"Error al actualizar disponibilidad: {str(e)}"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)