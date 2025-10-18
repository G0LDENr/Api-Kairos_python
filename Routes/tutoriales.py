from flask import Blueprint
from Controllers.tutorialController import (
    get_all_tutoriales,
    get_single_tutorial,
    buscar_tutoriales,
    create_tutorial,
    delete_tutorial,
    update_tutorial,
    incrementar_likes
)
from flask_jwt_extended import jwt_required

# Creamos un Blueprint para agrupar las rutas relacionadas con tutoriales
tutorial_bp = Blueprint('tutoriales', __name__)

@tutorial_bp.route('/', methods=['GET'])
@jwt_required()
def index():
    """
    Obtener todos los tutoriales (con paginación)
    ---
    tags:
      - Tutoriales
    parameters:
      - name: pagina
        in: query
        type: integer
        required: false
        default: 1
      - name: por_pagina
        in: query
        type: integer
        required: false
        default: 10000
    responses:
      200:
        description: Lista de tutoriales paginada
      500:
        description: Error del servidor
    """
    return get_all_tutoriales()

@tutorial_bp.route('/buscar', methods=['GET'])
@jwt_required()
def buscar():
    """
    Buscar tutoriales por título o categoría
    ---
    tags:
      - Tutoriales
    parameters:
      - name: q
        in: query
        type: string
        required: true
        description: Término de búsqueda
      - name: campo
        in: query
        type: string
        required: false
        default: titulo
        enum: [titulo, categoria, nivel]
    responses:
      200:
        description: Resultados de búsqueda
      400:
        description: Query requerida
      500:
        description: Error del servidor
    """
    return buscar_tutoriales()

@tutorial_bp.route('/<string:tutorial_id>', methods=['GET'])
@jwt_required()
def obtener_tutorial(tutorial_id):
    """
    Obtener un tutorial específico por su ID
    ---
    tags:
      - Tutoriales
    parameters:
      - name: tutorial_id
        in: path
        type: string
        required: true
        description: ID del tutorial (ObjectId de MongoDB)
    responses:
      200:
        description: Datos del tutorial
      404:
        description: Tutorial no encontrado
      500:
        description: Error del servidor
    """
    return get_single_tutorial(tutorial_id)

@tutorial_bp.route('/', methods=['POST'])
@jwt_required()
def tutorial_store():
    """
    Crear un nuevo tutorial
    ---
    tags:
      - Tutoriales
    consumes:
      - multipart/form-data
    parameters:
      - name: titulo
        in: formData
        type: string
        required: true
      - name: descripcion
        in: formData
        type: string
        required: true
      - name: duracion
        in: formData
        type: integer
        required: true
      - name: categoria
        in: formData
        type: string
        required: true
      - name: nivel
        in: formData
        type: string
        required: true
      - name: video_url
        in: formData
        type: string
        required: true
      - name: miniatura
        in: formData
        type: file
        required: false
    responses:
      201:
        description: Tutorial creado
      400:
        description: Datos inválidos
      500:
        description: Error del servidor
    """
    return create_tutorial()

@tutorial_bp.route('/<string:tutorial_id>', methods=['DELETE'])
@jwt_required()
def tutorial_delete(tutorial_id):
    """
    Eliminar un tutorial
    ---
    tags:
      - Tutoriales
    parameters:
      - name: tutorial_id
        in: path
        type: string
        required: true
        description: ID del tutorial (ObjectId de MongoDB)
    responses:
      200:
        description: Tutorial eliminado exitosamente
      404:
        description: Tutorial no encontrado
      500:
        description: Error del servidor
    """
    return delete_tutorial(tutorial_id)

@tutorial_bp.route('/<string:tutorial_id>', methods=['PUT'])
@jwt_required()
def tutorial_update(tutorial_id):
    """
    Actualizar un tutorial existente
    ---
    tags:
      - Tutoriales
    consumes:
      - multipart/form-data
    parameters:
      - name: tutorial_id
        in: path
        type: string
        required: true
        description: ID del tutorial (ObjectId de MongoDB)
      - name: titulo
        in: formData
        type: string
        required: false
      - name: descripcion
        in: formData
        type: string
        required: false
      - name: duracion
        in: formData
        type: integer
        required: false
      - name: categoria
        in: formData
        type: string
        required: false
      - name: nivel
        in: formData
        type: string
        required: false
      - name: video_url
        in: formData
        type: string
        required: false
      - name: miniatura
        in: formData
        type: file
        required: false
    responses:
      200:
        description: Tutorial actualizado exitosamente
      400:
        description: Datos inválidos
      404:
        description: Tutorial no encontrado
      500:
        description: Error del servidor
    """
    return update_tutorial(tutorial_id)

@tutorial_bp.route('/<string:tutorial_id>/like', methods=['POST'])
@jwt_required()
def tutorial_like(tutorial_id):
    """
    Dar like a un tutorial
    ---
    tags:
      - Tutoriales
    parameters:
      - name: tutorial_id
        in: path
        type: string
        required: true
        description: ID del tutorial (ObjectId de MongoDB)
    responses:
      200:
        description: Like agregado exitosamente
      404:
        description: Tutorial no encontrado
      500:
        description: Error del servidor
    """
    return incrementar_likes(tutorial_id)