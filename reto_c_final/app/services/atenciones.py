from ..models.atenciones import crear_atencion, obtener_atencion, listar_atenciones


def registrar_atencion(datos):
    return crear_atencion(datos)


def consultar_atencion(atencion_id):
    return obtener_atencion(atencion_id)


def consultar_atenciones():
    return listar_atenciones()