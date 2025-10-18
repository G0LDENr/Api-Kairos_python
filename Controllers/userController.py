from Models.User import User
from flask import jsonify, request
from config import mongo
from flask_jwt_extended import create_access_token
from pymongo.errors import DuplicateKeyError, PyMongoError
from bson import ObjectId
from datetime import datetime
import bcrypt

def login_user(email, password):
    """
    Iniciar sesión de usuario - CON BCRYPT COMO EN TKINTER
    """
    try:
        if not email or not password:
            return jsonify({"msg": "Email y password son requeridos"}), 400
            
        print(f"🎯 Intentando login para: {email}")
        
        # Buscar usuario con la estructura actual
        user = User.find_by_credentials(email, password)
        
        if user:
            print(f"✅ Usuario autenticado: {user.get('correo')}")
            
            # Crear token JWT
            access_token = create_access_token(identity=str(user['_id']))
            
            # Convertir usuario a formato para frontend
            user_dict = User.to_dict(user)
            
            return jsonify({
                'access_token': access_token,
                'user': user_dict
            }), 200
        else:
            print(f"❌ Falló autenticación para: {email}")
            return jsonify({"msg": "Credenciales inválidas"}), 401
            
    except Exception as error:
        print(f"💥 Error completo en login: {error}")
        return jsonify({"msg": "Error al iniciar sesión"}), 500

def get_all_users():
    """
    Obtener todos los usuarios
    """
    try:
        users = User.get_all_users()
        users_dict = [User.to_dict(user) for user in users]
        return jsonify(users_dict), 200
    except PyMongoError as error:
        print(f"Error al obtener usuarios: {error}")
        return jsonify({"msg": "Error al obtener los usuarios"}), 500

def get_single_user(user_id):
    """
    Obtener un usuario por ID
    """
    try:
        if not ObjectId.is_valid(user_id):
            return jsonify({"msg": "ID de usuario inválido"}), 400
            
        user = User.find_by_id(user_id)
        if not user:
            return jsonify({"msg": "Usuario no encontrado"}), 404
        
        user_dict = User.to_dict(user)
        return jsonify(user_dict), 200
    except Exception as error:
        print(f"Error al obtener el usuario: {error}")
        return jsonify({"msg": "Error al obtener el usuario"}), 500

def create_user(name, email, password, role=2, telefono='', sexo=''):
    """
    Crear nuevo usuario - CON BCRYPT COMO EN TKINTER
    """
    try:
        # Mapear role numérico a string
        role_map = {
            1: 'admin',
            2: 'user',
            3: 'estilista'
        }
        role_string = role_map.get(role, 'user')
        
        # Verificar si el usuario ya existe
        existing_user = User.find_by_email(email)
        if existing_user:
            return jsonify({"msg": "El correo electrónico ya está en uso"}), 400
        
        # Crear nuevo usuario con estructura actual Y BCRYPT
        user_data = {
            'nombre': name,
            'correo': email.lower().strip(),
            'contraseña': password,  # Se hasheará automáticamente en el modelo
            'role': role_string,
            'telefono': telefono,
            'sexo': sexo,
            'fecha_registro': datetime.utcnow()
        }
        
        user_id = User.create_user(user_data)
        user = User.find_by_id(user_id)
        user_dict = User.to_dict(user)
        
        return jsonify(user_dict), 201
        
    except Exception as error:
        print(f"Error al crear el usuario: {error}")
        return jsonify({"msg": "Error al crear el usuario"}), 500

def delete_user(user_id):
    """Eliminar un usuario por ID"""
    try:
        if not ObjectId.is_valid(user_id):
            return jsonify({"msg": "ID de usuario inválido"}), 400
            
        if User.delete_user(user_id):
            return jsonify({"msg": "Usuario eliminado exitosamente"}), 200
        else:
            return jsonify({"msg": "Usuario no encontrado"}), 404
    except Exception as error:
        print(f"Error al eliminar el usuario: {error}")
        return jsonify({"msg": "Error al eliminar el usuario"}), 500

def update_user(user_id, name=None, email=None, password=None, role=None, telefono=None, sexo=None):
    """
    Actualizar un usuario por ID
    """
    try:
        if not ObjectId.is_valid(user_id):
            return jsonify({"msg": "ID de usuario inválido"}), 400
        
        # Verificar si el usuario existe
        existing_user = User.find_by_id(user_id)
        if not existing_user:
            return jsonify({"msg": "Usuario no encontrado"}), 404
        
        update_data = {}
        
        if name is not None:
            update_data['nombre'] = name
        if email is not None:
            # Verificar si el email ya está en uso por otro usuario
            email_user = User.find_by_email(email)
            if email_user and str(email_user['_id']) != user_id:
                return jsonify({"msg": "El correo electrónico ya está en uso"}), 400
            update_data['correo'] = email.lower().strip()
        if password is not None:
            update_data['contraseña'] = password  # Se hasheará automáticamente
        if role is not None:
            role_map = {
                1: 'admin',
                2: 'user', 
                3: 'estilista'
            }
            update_data['role'] = role_map.get(role, 'user')
        if telefono is not None:
            update_data['telefono'] = telefono
        if sexo is not None:
            update_data['sexo'] = sexo
        
        if update_data:
            if User.update_user(user_id, update_data):
                # Obtener el usuario actualizado
                updated_user = User.find_by_id(user_id)
                user_dict = User.to_dict(updated_user)
                
                return jsonify({
                    "msg": "Usuario actualizado exitosamente",
                    "user": user_dict
                }), 200
            else:
                return jsonify({"msg": "No se realizaron cambios en el usuario"}), 200
        else:
            return jsonify({"msg": "No se proporcionaron datos para actualizar"}), 400
            
    except Exception as error:
        print(f"Error al actualizar el usuario: {error}")
        return jsonify({
            "msg": "Error al actualizar el usuario",
            "error": str(error)
        }), 500

def get_user_profile(user_id):
    """Obtener perfil de usuario"""
    return get_single_user(user_id)

def create_social_user(name, email, social_id, social_provider):
    """Crear usuario desde red social"""
    try:
        if not name or not email or not social_id or not social_provider:
            return jsonify({"msg": "Datos incompletos para crear usuario social"}), 400
            
        user_id = User.create_social_user(name, email, social_id, social_provider)
        user = User.find_by_id(user_id)
        user_dict = User.to_dict(user)
        
        # Crear token JWT
        access_token = create_access_token(identity=str(user['_id']))
        
        return jsonify({
            'access_token': access_token,
            'user': user_dict
        }), 201
        
    except Exception as error:
        print(f"Error al crear usuario social: {error}")
        return jsonify({"msg": "Error al crear usuario desde red social"}), 500

def search_users(query):
    """Buscar usuarios por nombre o email"""
    try:
        if query:
            users = list(mongo.db.users.find({
                '$or': [
                    {'nombre': {'$regex': query, '$options': 'i'}},
                    {'correo': {'$regex': query, '$options': 'i'}}
                ]
            }))
        else:
            users = User.get_all_users()
        
        users_dict = [User.to_dict(user) for user in users]
        return jsonify(users_dict), 200
        
    except Exception as error:
        print(f"Error al buscar usuarios: {error}")
        return jsonify({"msg": "Error al buscar usuarios"}), 500

def change_password(user_id, current_password, new_password):
    """
    Cambiar contraseña de usuario
    """
    try:
        if not ObjectId.is_valid(user_id):
            return jsonify({"msg": "ID de usuario inválido"}), 400
            
        user = User.find_by_id(user_id)
        if not user:
            return jsonify({"msg": "Usuario no encontrado"}), 404
        
        # Verificar contraseña actual
        stored_password = user.get('contraseña')
        current_password_valid = False
        
        if stored_password:
            if hasattr(stored_password, 'decode'):
                password_hash = stored_password.decode('utf-8')
            else:
                password_hash = str(stored_password)
            
            # Verificar con bcrypt
            if bcrypt.checkpw(current_password.encode('utf-8'), password_hash.encode('utf-8')):
                current_password_valid = True
        
        if not current_password_valid:
            return jsonify({"msg": "Contraseña actual incorrecta"}), 401
        
        # Validar nueva contraseña
        if len(new_password) < 6:
            return jsonify({"msg": "La nueva contraseña debe tener al menos 6 caracteres"}), 400
        
        # Actualizar contraseña (se hasheará automáticamente)
        result = mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'contraseña': new_password}}
        )
        
        if result.modified_count > 0:
            return jsonify({"msg": "Contraseña actualizada exitosamente"}), 200
        else:
            return jsonify({"msg": "Error al actualizar la contraseña"}), 500
            
    except Exception as error:
        print(f"Error al cambiar contraseña: {error}")
        return jsonify({"msg": "Error al cambiar contraseña"}), 500