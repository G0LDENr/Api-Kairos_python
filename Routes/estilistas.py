from flask import Blueprint, request, jsonify
from Controllers.estilistaController import (
    get_all_estilistas,
    get_single_estilista,
    create_estilista,
    delete_estilista,
    update_estilista
)
from flask_jwt_extended import jwt_required

# Creamos un Blueprint para agrupar las rutas relacionadas con estilistas
estilista_bp = Blueprint('estilistas', __name__)

@estilista_bp.route('/', methods=['GET'])
@jwt_required()
def index():
    """
    Obtener todos los estilistas
    ---
    tags:
      - Estilistas
    responses:
      200:
        description: Lista de todos los estilistas
      500:
        description: Error del servidor
    """
    return get_all_estilistas()

@estilista_bp.route('/<string:estilista_id>', methods=['GET'])  # Cambiado a string
@jwt_required()
def obtener_estilista(estilista_id):
    """
    Obtener un estilista específico por su ID
    ---
    tags:
      - Estilistas
    parameters:
      - name: estilista_id
        in: path
        type: string
        required: true
        description: ID del estilista (ObjectId de MongoDB)
    responses:
      200:
        description: Datos del estilista
      404:
        description: Estilista no encontrado
      500:
        description: Error del servidor
    """
    return get_single_estilista(estilista_id)

@estilista_bp.route('/', methods=['POST'])
@jwt_required()
def estilista_store():
    """
    Crear un nuevo estilista
    ---
    tags:
      - Estilistas
    consumes:
      - multipart/form-data
    parameters:
      - name: nombre
        in: formData
        type: string
        required: true
      - name: telefono
        in: formData
        type: string
        required: true
      - name: foto
        in: formData
        type: file
        required: false
    responses:
      201:
        description: Estilista creado
      400:
        description: Datos inválidos
      500:
        description: Error del servidor
    """
    return create_estilista()

@estilista_bp.route('/<string:estilista_id>', methods=['DELETE'])  # Cambiado a string
@jwt_required()
def estilista_delete(estilista_id):
    """
    Eliminar un estilista
    ---
    tags:
      - Estilistas
    parameters:
      - name: estilista_id
        in: path
        type: string
        required: true
        description: ID del estilista (ObjectId de MongoDB)
    responses:
      200:
        description: Estilista eliminado exitosamente
      404:
        description: Estilista no encontrado
      500:
        description: Error del servidor
    """
    return delete_estilista(estilista_id)

@estilista_bp.route('/<string:estilista_id>', methods=['PUT'])  # Cambiado a string
@jwt_required()
def estilista_update(estilista_id):
    """
    Actualizar un estilista existente
    ---
    tags:
      - Estilistas
    consumes:
      - multipart/form-data
    parameters:
      - name: estilista_id
        in: path
        type: string
        required: true
        description: ID del estilista (ObjectId de MongoDB)
      - name: nombre
        in: formData
        type: string
        required: false
      - name: telefono
        in: formData
        type: string
        required: false
      - name: foto
        in: formData
        type: file
        required: false
    responses:
      200:
        description: Estilista actualizado exitosamente
      400:
        description: Datos inválidos
      404:
        description: Estilista no encontrado
      500:
        description: Error del servidor
    """
    return update_estilista(estilista_id)