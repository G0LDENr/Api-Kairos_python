from Models.Estilistas import Estilista
from flask import jsonify, request
from config import mongo
from bson import ObjectId
import os
from werkzeug.utils import secure_filename
import shutil

# Configuración para archivos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'estilistas')
DEFAULT_IMAGE = 'default_estilista.png'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Verifica si la extensión del archivo está permitida"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, file_type, estilista_id):
    """Guarda un archivo en el sistema si cumple con las validaciones"""
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{file_type}_{estilista_id}_{file.filename}")
        try:
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            return filename
        except FileNotFoundError as e:
            print(f"Error al guardar archivo: {str(e)}")
            print(f"Directorio no encontrado: {UPLOAD_FOLDER}")
            return None
    return None

def get_all_estilistas():
    """Obtiene todos los estilistas registrados"""
    try:
        estilistas = Estilista.get_all_estilistas()
        estilistas_dict = [Estilista.to_dict(estilista) for estilista in estilistas]
        return jsonify(estilistas_dict), 200
    except Exception as error:
        print(f"Error al obtener estilistas: {error}")
        return jsonify({"msg": "Error al obtener los estilistas"}), 500
    
def get_single_estilista(estilista_id):
    """Obtiene un estilista específico por su ID"""
    try:
        if not ObjectId.is_valid(estilista_id):
            return jsonify({"msg": "ID de estilista inválido"}), 400
            
        estilista = Estilista.find_by_id(estilista_id)
        if not estilista:
            return jsonify({"msg": "Estilista no encontrado"}), 404
            
        estilista_dict = Estilista.to_dict(estilista)
        return jsonify(estilista_dict), 200
    except Exception as error:
        print(f"Error al obtener el estilista: {error}")
        return jsonify({"msg": "Error al obtener el estilista"}), 500
    
def create_estilista():
    """Crea un nuevo estilista en el sistema"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        error_msg = f"Directorio de uploads no encontrado: {UPLOAD_FOLDER}"
        print(error_msg)
        return jsonify({
            "msg": "Configuración de almacenamiento no disponible",
            "error": error_msg
        }), 500

    try:
        data = request.form
        files = request.files
        
        # Validación de campos obligatorios
        if not all(key in data for key in ['nombre', 'telefono']):
            return jsonify({"msg": "Faltan campos obligatorios (nombre, telefono)"}), 400

        # Verificar si el teléfono ya existe
        existing_estilista = mongo.db.estilistas.find_one({'telefono': data['telefono']})
        if existing_estilista:
            return jsonify({"msg": "El teléfono ya está registrado"}), 400

        # Crear nuevo estilista (sin foto primero para obtener el ID)
        estilista_data = {
            'nombre': data['nombre'],
            'telefono': data['telefono'],
            'foto': None
        }
        
        estilista_id = Estilista.create_estilista(
            estilista_data['nombre'], 
            estilista_data['telefono'], 
            estilista_data['foto']
        )

        # Procesar foto subida
        foto = save_file(files.get('foto'), 'foto', estilista_id)

        # Asignar imagen por defecto si no se subió foto
        if not foto:
            default_path = os.path.join(UPLOAD_FOLDER, DEFAULT_IMAGE)
            if os.path.exists(default_path):
                new_filename = f"foto_{estilista_id}_{DEFAULT_IMAGE}"
                new_path = os.path.join(UPLOAD_FOLDER, new_filename)
                try:
                    shutil.copy2(default_path, new_path)
                    foto = new_filename
                except Exception as e:
                    print(f"Error al copiar imagen por defecto: {str(e)}")

        # Actualizar estilista con la foto
        if foto:
            Estilista.update_estilista(estilista_id, foto=foto)

        # Obtener el estilista creado
        estilista = Estilista.find_by_id(estilista_id)
        estilista_dict = Estilista.to_dict(estilista)
        
        return jsonify(estilista_dict), 201

    except Exception as error:
        print(f"Error al crear el estilista: {error}")
        return jsonify({
            "msg": "Error al crear el estilista", 
            "error": str(error)
        }), 500
    
def delete_estilista(estilista_id):
    """Elimina un estilista del sistema"""
    try:
        if not ObjectId.is_valid(estilista_id):
            return jsonify({"msg": "ID de estilista inválido"}), 400
            
        estilista = Estilista.find_by_id(estilista_id)
        if not estilista:
            return jsonify({"msg": "Estilista no encontrado"}), 404
        
        # Eliminar foto asociada si existe y no es la imagen por defecto
        if (estilista.get('foto') and 
            os.path.exists(os.path.join(UPLOAD_FOLDER, estilista['foto'])) and
            DEFAULT_IMAGE not in estilista['foto']):
            try:
                os.remove(os.path.join(UPLOAD_FOLDER, estilista['foto']))
            except Exception as e:
                print(f"Error al eliminar archivo de imagen: {str(e)}")

        # Eliminar el estilista de la base de datos
        if Estilista.delete_estilista(estilista_id):
            return jsonify({"msg": "Estilista eliminado exitosamente"}), 200
        else:
            return jsonify({"msg": "Error al eliminar el estilista"}), 500
            
    except Exception as error:
        print(f"Error al eliminar el estilista: {error}")
        return jsonify({"msg": "Error al eliminar el estilista"}), 500
    
def update_estilista(estilista_id):
    """Actualiza los datos de un estilista existente"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        error_msg = f"Directorio de uploads no encontrado: {UPLOAD_FOLDER}"
        print(error_msg)
        return jsonify({
            "msg": "Configuración de almacenamiento no disponible",
            "error": error_msg
        }), 500

    try:
        if not ObjectId.is_valid(estilista_id):
            return jsonify({"msg": "ID de estilista inválido"}), 400
            
        estilista = Estilista.find_by_id(estilista_id)
        if not estilista:
            return jsonify({"msg": "Estilista no encontrado"}), 404

        data = request.form
        files = request.files

        update_data = {}

        # Actualizar campos básicos
        if 'nombre' in data:
            update_data['nombre'] = data['nombre']
            
        if 'telefono' in data:
            # Verificar duplicados de teléfono
            existing = mongo.db.estilistas.find_one({
                'telefono': data['telefono'], 
                '_id': {'$ne': ObjectId(estilista_id)}
            })
            if existing:
                return jsonify({"msg": "El teléfono ya está en uso por otro estilista"}), 400
            update_data['telefono'] = data['telefono']

        # Procesar nueva foto si se subió
        if 'foto' in files:
            new_foto = save_file(files['foto'], 'foto', estilista_id)
            if new_foto:
                # Eliminar foto anterior si existe
                if (estilista.get('foto') and 
                    os.path.exists(os.path.join(UPLOAD_FOLDER, estilista['foto'])) and
                    DEFAULT_IMAGE not in estilista['foto']):
                    try:
                        os.remove(os.path.join(UPLOAD_FOLDER, estilista['foto']))
                    except Exception as e:
                        print(f"Error al eliminar foto anterior: {str(e)}")
                update_data['foto'] = new_foto

        # Actualizar en la base de datos
        if update_data:
            Estilista.update_estilista(
                estilista_id, 
                update_data.get('nombre'), 
                update_data.get('telefono'), 
                update_data.get('foto')
            )
            
        # Obtener el estilista actualizado
        estilista_actualizado = Estilista.find_by_id(estilista_id)
        estilista_dict = Estilista.to_dict(estilista_actualizado)
        
        return jsonify({
            "msg": "Estilista actualizado exitosamente",
            "estilista": estilista_dict
        }), 200
        
    except Exception as error:
        print(f"Error al actualizar el estilista: {error}")
        return jsonify({
            "msg": "Error al actualizar el estilista",
            "error": str(error)
        }), 500