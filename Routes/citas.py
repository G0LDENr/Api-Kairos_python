from flask import Blueprint, request, jsonify
from Controllers.citaController import (
    get_all_citas,
    get_single_cita,
    create_cita,
    delete_cita,
    update_cita
)
from flask_jwt_extended import jwt_required

# Creamos un Blueprint para agrupar las rutas relacionadas con citas
cita_bp = Blueprint('citas', __name__)

@cita_bp.route('/', methods=['GET'])
@jwt_required()
def index():
    """
    Obtener todas las citas
    ---
    tags:
      - Citas
    responses:
      200:
        description: Lista de todas las citas
      500:
        description: Error del servidor
    """
    return get_all_citas()

@cita_bp.route('/<string:cita_id>', methods=['GET'])  # Cambiado a string
@jwt_required()
def obtener_cita(cita_id):
    """
    Obtener una cita específica por su ID
    ---
    tags:
      - Citas
    parameters:
      - name: cita_id
        in: path
        type: string
        required: true
        description: ID de la cita (ObjectId de MongoDB)
    responses:
      200:
        description: Datos de la cita
      404:
        description: Cita no encontrada
      500:
        description: Error del servidor
    """
    return get_single_cita(cita_id)

@cita_bp.route('/', methods=['POST'])
@jwt_required()
def cita_store():
    """
    Crear una nueva cita
    ---
    tags:
      - Citas
    consumes:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - nombre_cliente
            - telefono_cliente
            - fecha
            - hora
            - corte
            - estilista
          properties:
            nombre_cliente:
              type: string
              example: "Juan Pérez"
            telefono_cliente:
              type: string
              example: "5551234567"
            fecha:
              type: string
              format: date
              example: "2023-12-31"
            hora:
              type: string
              example: "14:30"
            corte:
              type: string
              example: "Corte clásico"
            estilista:
              type: string
              example: "507f1f77bcf86cd799439011"
              description: ID del estilista (ObjectId de MongoDB)
    responses:
      201:
        description: Cita creada exitosamente
      400:
        description: Datos inválidos o faltantes
      500:
        description: Error del servidor
    """
    return create_cita()

@cita_bp.route('/<string:cita_id>', methods=['DELETE'])  # Cambiado a string
@jwt_required()
def cita_delete(cita_id):
    """
    Eliminar una cita
    ---
    tags:
      - Citas
    parameters:
      - name: cita_id
        in: path
        type: string
        required: true
        description: ID de la cita (ObjectId de MongoDB)
    responses:
      200:
        description: Cita eliminada exitosamente
      404:
        description: Cita no encontrada
      500:
        description: Error del servidor
    """
    return delete_cita(cita_id)

@cita_bp.route('/<string:cita_id>', methods=['PUT'])  # Cambiado a string
@jwt_required()
def cita_update(cita_id):
    """
    Actualizar una cita existente
    ---
    tags:
      - Citas
    consumes:
      - application/json
    parameters:
      - name: cita_id
        in: path
        type: string
        required: true
        description: ID de la cita (ObjectId de MongoDB)
      - name: body
        in: body
        required: false
        schema:
          type: object
          properties:
            nombre_cliente:
              type: string
              example: "Juan Pérez"
            telefono_cliente:
              type: string
              example: "5551234567"
            fecha:
              type: string
              format: date
              example: "2023-12-31"
            hora:
              type: string
              example: "14:30"
            corte:
              type: string
              example: "Corte clásico"
            estilista:
              type: string
              example: "507f1f77bcf86cd799439011"
              description: ID del estilista (ObjectId de MongoDB)
    responses:
      200:
        description: Cita actualizada exitosamente
      400:
        description: Datos inválidos
      404:
        description: Cita no encontrada
      500:
        description: Error del servidor
    """
    return update_cita(cita_id)