from flask import Blueprint
from Controllers.ProductoController import (
    get_all_productos,
    get_single_producto,
    buscar_productos,
    create_producto,
    delete_producto,
    update_producto
)
from flask_jwt_extended import jwt_required

# Creamos un Blueprint para agrupar las rutas relacionadas con productos
producto_bp = Blueprint('productos', __name__)

@producto_bp.route('/', methods=['GET'])
@jwt_required()
def index():
    """
    Obtener todos los productos (con paginación)
    ---
    tags:
      - Productos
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
        default: 10
    responses:
      200:
        description: Lista de productos paginada
      500:
        description: Error del servidor
    """
    return get_all_productos()

@producto_bp.route('/buscar', methods=['GET'])
@jwt_required()
def buscar():
    """
    Buscar productos por nombre o categoría
    ---
    tags:
      - Productos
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
        default: nombre
        enum: [nombre, categoria]
    responses:
      200:
        description: Resultados de búsqueda
      400:
        description: Query requerida
      500:
        description: Error del servidor
    """
    return buscar_productos()

@producto_bp.route('/<string:producto_id>', methods=['GET'])
@jwt_required()
def obtener_producto(producto_id):
    """
    Obtener un producto específico por su ID
    ---
    tags:
      - Productos
    parameters:
      - name: producto_id
        in: path
        type: string
        required: true
        description: ID del producto (ObjectId de MongoDB)
    responses:
      200:
        description: Datos del producto
      404:
        description: Producto no encontrado
      500:
        description: Error del servidor
    """
    return get_single_producto(producto_id)

@producto_bp.route('/', methods=['POST'])
@jwt_required()
def producto_store():
    """
    Crear un nuevo producto
    ---
    tags:
      - Productos
    consumes:
      - multipart/form-data
    parameters:
      - name: nombre
        in: formData
        type: string
        required: true
      - name: descripcion
        in: formData
        type: string
        required: true
      - name: precio
        in: formData
        type: number
        required: true
      - name: categoria
        in: formData
        type: string
        required: true
      - name: stock
        in: formData
        type: integer
        required: true
      - name: foto
        in: formData
        type: file
        required: false
    responses:
      201:
        description: Producto creado
      400:
        description: Datos inválidos
      500:
        description: Error del servidor
    """
    return create_producto()

@producto_bp.route('/<string:producto_id>', methods=['DELETE'])
@jwt_required()
def producto_delete(producto_id):
    """
    Eliminar un producto
    ---
    tags:
      - Productos
    parameters:
      - name: producto_id
        in: path
        type: string
        required: true
        description: ID del producto (ObjectId de MongoDB)
    responses:
      200:
        description: Producto eliminado exitosamente
      404:
        description: Producto no encontrado
      500:
        description: Error del servidor
    """
    return delete_producto(producto_id)

@producto_bp.route('/<string:producto_id>', methods=['PUT'])
@jwt_required()
def producto_update(producto_id):
    """
    Actualizar un producto existente
    ---
    tags:
      - Productos
    consumes:
      - multipart/form-data
    parameters:
      - name: producto_id
        in: path
        type: string
        required: true
        description: ID del producto (ObjectId de MongoDB)
      - name: nombre
        in: formData
        type: string
        required: false
      - name: descripcion
        in: formData
        type: string
        required: false
      - name: precio
        in: formData
        type: number
        required: false
      - name: categoria
        in: formData
        type: string
        required: false
      - name: stock
        in: formData
        type: integer
        required: false
      - name: foto
        in: formData
        type: file
        required: false
    responses:
      200:
        description: Producto actualizado exitosamente
      400:
        description: Datos inválidos
      404:
        description: Producto no encontrado
      500:
        description: Error del servidor
    """
    return update_producto(producto_id)