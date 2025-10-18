from Models.Tutoriales import Tutorial
from flask import jsonify, request
from config import mongo
from bson import ObjectId
import os
from werkzeug.utils import secure_filename

# Configuración para archivos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'tutoriales')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Verifica si la extensión del archivo está permitida"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, file_type, tutorial_id):
    """Guarda un archivo en el sistema si cumple con las validaciones"""
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{file_type}_{tutorial_id}_{file.filename}")
        try:
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            return filename
        except FileNotFoundError as e:
            print(f"Error al guardar archivo: {str(e)}")
            return None
    return None

def get_all_tutoriales():
    """Obtiene todos los tutoriales registrados"""
    try:
        # Parámetros de paginación
        pagina = request.args.get('pagina', 1, type=int)
        por_pagina = request.args.get('por_pagina', 10000, type=int)  # 10000 por defecto
        
        tutoriales = Tutorial.get_tutoriales_paginados(pagina, por_pagina)
        total = Tutorial.count_tutoriales()
        
        tutoriales_dict = [Tutorial.to_dict(tutorial) for tutorial in tutoriales]
        
        return jsonify({
            'tutoriales': tutoriales_dict,
            'total': total,
            'pagina': pagina,
            'por_pagina': por_pagina,
            'paginas': (total + por_pagina - 1) // por_pagina
        }), 200
    except Exception as error:
        print(f"Error al obtener tutoriales: {error}")
        return jsonify({"msg": "Error al obtener los tutoriales"}), 500

def get_single_tutorial(tutorial_id):
    """Obtiene un tutorial específico por su ID"""
    try:
        if not ObjectId.is_valid(tutorial_id):
            return jsonify({"msg": "ID de tutorial inválido"}), 400
            
        tutorial = Tutorial.find_by_id(tutorial_id)
        if not tutorial:
            return jsonify({"msg": "Tutorial no encontrado"}), 404
            
        # Incrementar vistas
        Tutorial.incrementar_vistas(tutorial_id)
            
        tutorial_dict = Tutorial.to_dict(tutorial)
        return jsonify(tutorial_dict), 200
    except Exception as error:
        print(f"Error al obtener el tutorial: {error}")
        return jsonify({"msg": "Error al obtener el tutorial"}), 500

def buscar_tutoriales():
    """Busca tutoriales por título o categoría"""
    try:
        query = request.args.get('q', '')
        campo = request.args.get('campo', 'titulo')
        
        if not query:
            return jsonify({"msg": "Query de búsqueda requerida"}), 400
            
        tutoriales = Tutorial.buscar_tutoriales(query, campo)
        tutoriales_dict = [Tutorial.to_dict(tutorial) for tutorial in tutoriales]
        
        return jsonify({
            'tutoriales': tutoriales_dict,
            'total': len(tutoriales_dict)
        }), 200
    except Exception as error:
        print(f"Error al buscar tutoriales: {error}")
        return jsonify({"msg": "Error al buscar tutoriales"}), 500

def create_tutorial():
    """Crea un nuevo tutorial en el sistema"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    try:
        data = request.form
        files = request.files
        
        # Validación de campos obligatorios
        campos_requeridos = ['titulo', 'descripcion', 'duracion', 'categoria', 'nivel', 'video_url']
        if not all(key in data for key in campos_requeridos):
            return jsonify({"msg": f"Faltan campos obligatorios: {', '.join(campos_requeridos)}"}), 400

        # Crear nuevo tutorial
        tutorial_id = Tutorial.create_tutorial(
            titulo=data['titulo'],
            descripcion=data['descripcion'],
            duracion=int(data['duracion']),
            categoria=data['categoria'],
            nivel=data['nivel'],
            video_url=data['video_url'],
            miniatura=None
        )

        # Procesar miniatura subida
        miniatura = save_file(files.get('miniatura'), 'miniatura', tutorial_id)

        # Actualizar tutorial con la miniatura
        if miniatura:
            Tutorial.update_tutorial(tutorial_id, miniatura=miniatura)

        # Obtener el tutorial creado
        tutorial = Tutorial.find_by_id(tutorial_id)
        tutorial_dict = Tutorial.to_dict(tutorial)
        
        return jsonify(tutorial_dict), 201

    except Exception as error:
        print(f"Error al crear el tutorial: {error}")
        return jsonify({
            "msg": "Error al crear el tutorial", 
            "error": str(error)
        }), 500

def delete_tutorial(tutorial_id):
    """Elimina un tutorial del sistema"""
    try:
        if not ObjectId.is_valid(tutorial_id):
            return jsonify({"msg": "ID de tutorial inválido"}), 400
            
        tutorial = Tutorial.find_by_id(tutorial_id)
        if not tutorial:
            return jsonify({"msg": "Tutorial no encontrado"}), 404
        
        # Eliminar miniatura asociada si existe
        if (tutorial.get('miniatura') and 
            os.path.exists(os.path.join(UPLOAD_FOLDER, tutorial['miniatura']))):
            try:
                os.remove(os.path.join(UPLOAD_FOLDER, tutorial['miniatura']))
            except Exception as e:
                print(f"Error al eliminar archivo de miniatura: {str(e)}")

        # Eliminar el tutorial de la base de datos
        if Tutorial.delete_tutorial(tutorial_id):
            return jsonify({"msg": "Tutorial eliminado exitosamente"}), 200
        else:
            return jsonify({"msg": "Error al eliminar el tutorial"}), 500
            
    except Exception as error:
        print(f"Error al eliminar el tutorial: {error}")
        return jsonify({"msg": "Error al eliminar el tutorial"}), 500

def update_tutorial(tutorial_id):
    """Actualiza los datos de un tutorial existente"""
    # Verificar existencia del directorio
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    try:
        if not ObjectId.is_valid(tutorial_id):
            return jsonify({"msg": "ID de tutorial inválido"}), 400
            
        tutorial = Tutorial.find_by_id(tutorial_id)
        if not tutorial:
            return jsonify({"msg": "Tutorial no encontrado"}), 404

        data = request.form
        files = request.files

        update_data = {}

        # Actualizar campos básicos
        campos_permitidos = ['titulo', 'descripcion', 'categoria', 'nivel', 'video_url']
        for campo in campos_permitidos:
            if campo in data:
                update_data[campo] = data[campo]

        # Actualizar campos numéricos
        if 'duracion' in data:
            try:
                update_data['duracion'] = int(data['duracion'])
            except ValueError:
                return jsonify({"msg": "Duración debe ser un número entero válido"}), 400

        if 'vistas' in data:
            try:
                update_data['vistas'] = int(data['vistas'])
            except ValueError:
                return jsonify({"msg": "Vistas debe ser un número entero válido"}), 400

        if 'likes' in data:
            try:
                update_data['likes'] = int(data['likes'])
            except ValueError:
                return jsonify({"msg": "Likes debe ser un número entero válido"}), 400

        # Procesar nueva miniatura si se subió
        if 'miniatura' in files:
            new_miniatura = save_file(files['miniatura'], 'miniatura', tutorial_id)
            if new_miniatura:
                # Eliminar miniatura anterior si existe
                if (tutorial.get('miniatura') and 
                    os.path.exists(os.path.join(UPLOAD_FOLDER, tutorial['miniatura']))):
                    try:
                        os.remove(os.path.join(UPLOAD_FOLDER, tutorial['miniatura']))
                    except Exception as e:
                        print(f"Error al eliminar miniatura anterior: {str(e)}")
                update_data['miniatura'] = new_miniatura

        # Actualizar en la base de datos
        if update_data:
            Tutorial.update_tutorial(tutorial_id, **update_data)
            
        # Obtener el tutorial actualizado
        tutorial_actualizado = Tutorial.find_by_id(tutorial_id)
        tutorial_dict = Tutorial.to_dict(tutorial_actualizado)
        
        return jsonify({
            "msg": "Tutorial actualizado exitosamente",
            "tutorial": tutorial_dict
        }), 200
        
    except Exception as error:
        print(f"Error al actualizar el tutorial: {error}")
        return jsonify({
            "msg": "Error al actualizar el tutorial",
            "error": str(error)
        }), 500

def incrementar_likes(tutorial_id):
    """Incrementa los likes de un tutorial"""
    try:
        if not ObjectId.is_valid(tutorial_id):
            return jsonify({"msg": "ID de tutorial inválido"}), 400
            
        tutorial = Tutorial.find_by_id(tutorial_id)
        if not tutorial:
            return jsonify({"msg": "Tutorial no encontrado"}), 404

        # Incrementar likes
        Tutorial.update_tutorial(tutorial_id, likes=tutorial.get('likes', 0) + 1)
        
        return jsonify({"msg": "Like agregado exitosamente"}), 200
        
    except Exception as error:
        print(f"Error al incrementar likes: {error}")
        return jsonify({"msg": "Error al incrementar likes"}), 500