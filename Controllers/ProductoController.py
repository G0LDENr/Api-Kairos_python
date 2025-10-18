from Models.Productos import Producto
from flask import jsonify, request
from config import mongo
from bson import ObjectId
import os
from werkzeug.utils import secure_filename
import shutil

# Configuración para archivos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'productos')
DEFAULT_IMAGE = 'default_producto.png'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Verifica si la extensión del archivo está permitida"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, file_type, producto_id):
    """Guarda un archivo en el sistema si cumple con las validaciones"""
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{file_type}_{producto_id}_{file.filename}")
        try:
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            return filename
        except FileNotFoundError as e:
            print(f"Error al guardar archivo: {str(e)}")
            print(f"Directorio no encontrado: {UPLOAD_FOLDER}")
            return None
    return None

def get_all_productos():
    """Obtiene todos los productos registrados"""
    try:
        # Parámetros de paginación - CAMBIADO: 10000 en lugar de 10
        pagina = request.args.get('pagina', 1, type=int)
        por_pagina = request.args.get('por_pagina', 10000, type=int)  # Cambiado de 10 a 10000
        
        productos = Producto.get_productos_paginados(pagina, por_pagina)
        total = Producto.count_productos()
        
        productos_dict = [Producto.to_dict(producto) for producto in productos]
        
        return jsonify({
            'productos': productos_dict,
            'total': total,
            'pagina': pagina,
            'por_pagina': por_pagina,
            'paginas': (total + por_pagina - 1) // por_pagina
        }), 200
    except Exception as error:
        print(f"Error al obtener productos: {error}")
        return jsonify({"msg": "Error al obtener los productos"}), 500

def get_single_producto(producto_id):
    """Obtiene un producto específico por su ID"""
    try:
        if not ObjectId.is_valid(producto_id):
            return jsonify({"msg": "ID de producto inválido"}), 400
            
        producto = Producto.find_by_id(producto_id)
        if not producto:
            return jsonify({"msg": "Producto no encontrado"}), 404
            
        producto_dict = Producto.to_dict(producto)
        return jsonify(producto_dict), 200
    except Exception as error:
        print(f"Error al obtener el producto: {error}")
        return jsonify({"msg": "Error al obtener el producto"}), 500

def buscar_productos():
    """Busca productos por nombre o categoría"""
    try:
        query = request.args.get('q', '')
        campo = request.args.get('campo', 'nombre')
        
        if not query:
            return jsonify({"msg": "Query de búsqueda requerida"}), 400
            
        productos = Producto.buscar_productos(query, campo)
        productos_dict = [Producto.to_dict(producto) for producto in productos]
        
        return jsonify({
            'productos': productos_dict,
            'total': len(productos_dict)
        }), 200
    except Exception as error:
        print(f"Error al buscar productos: {error}")
        return jsonify({"msg": "Error al buscar productos"}), 500

def create_producto():
    """Crea un nuevo producto en el sistema"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    try:
        data = request.form
        files = request.files
        
        # Validación de campos obligatorios
        campos_requeridos = ['nombre', 'descripcion', 'precio', 'categoria', 'stock']
        if not all(key in data for key in campos_requeridos):
            return jsonify({"msg": f"Faltan campos obligatorios: {', '.join(campos_requeridos)}"}), 400

        # Validar tipos de datos
        try:
            precio = float(data['precio'])
            stock = int(data['stock'])
        except ValueError:
            return jsonify({"msg": "Precio y stock deben ser números válidos"}), 400

        # Crear nuevo producto (sin foto primero para obtener el ID)
        producto_id = Producto.create_producto(
            nombre=data['nombre'],
            descripcion=data['descripcion'],
            precio=precio,
            categoria=data['categoria'],
            stock=stock,
            foto=None
        )

        # Procesar foto subida
        foto = save_file(files.get('foto'), 'foto', producto_id)

        # Asignar imagen por defecto si no se subió foto
        if not foto:
            # Crear una imagen por defecto simple (puedes agregar una imagen real después)
            default_path = os.path.join(UPLOAD_FOLDER, DEFAULT_IMAGE)
            if not os.path.exists(default_path):
                # Si no existe la imagen por defecto, simplemente no asignamos foto
                foto = None
            else:
                new_filename = f"foto_{producto_id}_{DEFAULT_IMAGE}"
                new_path = os.path.join(UPLOAD_FOLDER, new_filename)
                try:
                    shutil.copy2(default_path, new_path)
                    foto = new_filename
                except Exception as e:
                    print(f"Error al copiar imagen por defecto: {str(e)}")

        # Actualizar producto con la foto
        if foto:
            Producto.update_producto(producto_id, foto=foto)

        # Obtener el producto creado
        producto = Producto.find_by_id(producto_id)
        producto_dict = Producto.to_dict(producto)
        
        return jsonify(producto_dict), 201

    except Exception as error:
        print(f"Error al crear el producto: {error}")
        return jsonify({
            "msg": "Error al crear el producto", 
            "error": str(error)
        }), 500

def delete_producto(producto_id):
    """Elimina un producto del sistema"""
    try:
        if not ObjectId.is_valid(producto_id):
            return jsonify({"msg": "ID de producto inválido"}), 400
            
        producto = Producto.find_by_id(producto_id)
        if not producto:
            return jsonify({"msg": "Producto no encontrado"}), 404
        
        # Eliminar foto asociada si existe y no es la imagen por defecto
        if (producto.get('foto') and 
            os.path.exists(os.path.join(UPLOAD_FOLDER, producto['foto'])) and
            DEFAULT_IMAGE not in producto['foto']):
            try:
                os.remove(os.path.join(UPLOAD_FOLDER, producto['foto']))
            except Exception as e:
                print(f"Error al eliminar archivo de imagen: {str(e)}")

        # Eliminar el producto de la base de datos
        if Producto.delete_producto(producto_id):
            return jsonify({"msg": "Producto eliminado exitosamente"}), 200
        else:
            return jsonify({"msg": "Error al eliminar el producto"}), 500
            
    except Exception as error:
        print(f"Error al eliminar el producto: {error}")
        return jsonify({"msg": "Error al eliminar el producto"}), 500

def update_producto(producto_id):
    """Actualiza los datos de un producto existente"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    try:
        if not ObjectId.is_valid(producto_id):
            return jsonify({"msg": "ID de producto inválido"}), 400
            
        producto = Producto.find_by_id(producto_id)
        if not producto:
            return jsonify({"msg": "Producto no encontrado"}), 404

        data = request.form
        files = request.files

        update_data = {}

        # Actualizar campos básicos
        campos_permitidos = ['nombre', 'descripcion', 'categoria']
        for campo in campos_permitidos:
            if campo in data:
                update_data[campo] = data[campo]

        # Actualizar campos numéricos
        if 'precio' in data:
            try:
                update_data['precio'] = float(data['precio'])
            except ValueError:
                return jsonify({"msg": "Precio debe ser un número válido"}), 400

        if 'stock' in data:
            try:
                update_data['stock'] = int(data['stock'])
            except ValueError:
                return jsonify({"msg": "Stock debe ser un número entero válido"}), 400

        # Procesar nueva foto si se subió
        if 'foto' in files:
            new_foto = save_file(files['foto'], 'foto', producto_id)
            if new_foto:
                # Eliminar foto anterior si existe
                if (producto.get('foto') and 
                    os.path.exists(os.path.join(UPLOAD_FOLDER, producto['foto'])) and
                    DEFAULT_IMAGE not in producto['foto']):
                    try:
                        os.remove(os.path.join(UPLOAD_FOLDER, producto['foto']))
                    except Exception as e:
                        print(f"Error al eliminar foto anterior: {str(e)}")
                update_data['foto'] = new_foto

        # Actualizar en la base de datos
        if update_data:
            Producto.update_producto(producto_id, **update_data)
            
        # Obtener el producto actualizado
        producto_actualizado = Producto.find_by_id(producto_id)
        producto_dict = Producto.to_dict(producto_actualizado)
        
        return jsonify({
            "msg": "Producto actualizado exitosamente",
            "producto": producto_dict
        }), 200
        
    except Exception as error:
        print(f"Error al actualizar el producto: {error}")
        return jsonify({
            "msg": "Error al actualizar el producto",
            "error": str(error)
        }), 500