from ..models.seguimientos import crear_seguimiento, listar_seguimientos, obtener_seguimiento


def registrar_seguimiento(datos):
    return crear_seguimiento(datos)


def consultar_seguimientos(atencion_id=None):
    return listar_seguimientos(atencion_id)


def consultar_seguimiento(seguimiento_id):
    return obtener_seguimiento(seguimiento_id)