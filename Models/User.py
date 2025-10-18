from config import mongo
from bson import ObjectId
from datetime import datetime
import bcrypt
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    @staticmethod
    def find_by_email(email):
        """Buscar usuario por email"""
        return mongo.db.users.find_one({'correo': email.lower().strip()})

    @staticmethod
    def find_by_credentials(email, password):
        """Buscar usuario por email y verificar contraseña con bcrypt - COMO EN TKINTER"""
        try:
            user = User.find_by_email(email)
            if not user:
                print(f"❌ Usuario no encontrado: {email}")
                return None
                
            print(f"✅ Usuario encontrado: {user.get('correo')}")
            
            stored_password = user.get('contraseña')
            if not stored_password:
                print("❌ No hay contraseña almacenada")
                return None
            
            # Convertir Binary a string si es necesario (como en tu Tkinter)
            if hasattr(stored_password, 'decode'):
                password_hash = stored_password.decode('utf-8')
            else:
                password_hash = str(stored_password)
            
            print(f"🔐 Hash bcrypt: {password_hash}")
            
            # Verificar con bcrypt - EXACTAMENTE COMO EN TU TKINTER
            password_bytes = password.encode('utf-8')
            hash_bytes = password_hash.encode('utf-8')
            
            if bcrypt.checkpw(password_bytes, hash_bytes):
                print("✅ Contraseña válida!")
                return user
            else:
                print("❌ Contraseña incorrecta")
                return None
                
        except Exception as e:
            print(f"💥 Error en find_by_credentials: {e}")
            return None

    @staticmethod
    def to_dict(user):
        """Convierte el documento de usuario en un diccionario"""
        if not user:
            return None
            
        # Convertir role de string a número para el frontend
        role_map = {
            'admin': 1,
            'cliente': 2,
        }
        
        user_role = user.get('role', 'user')
        role_number = role_map.get(user_role.lower(), 2)
            
        user_dict = {
            'id': str(user['_id']),
            'name': user.get('nombre', ''),
            'email': user.get('correo', ''),
            'role': role_number,
            'telefono': user.get('telefono', ''),
            'sexo': user.get('sexo', ''),
            'fecha_registro': user.get('fecha_registro'),
            'nombre': user.get('nombre', ''),
            'correo': user.get('correo', '')
        }
        
        return user_dict

    @staticmethod
    def get_all_users():
        """Obtener todos los usuarios"""
        return list(mongo.db.users.find())

    @staticmethod
    def find_by_id(user_id):
        """Buscar usuario por ID"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        return mongo.db.users.find_one({'_id': user_id})

    @staticmethod
    def create_user(user_data):
        """Crear nuevo usuario - CON BCRYPT COMO EN TKINTER"""
        # Hashear la contraseña con bcrypt como en tu Tkinter
        if 'contraseña' in user_data and user_data['contraseña']:
            password = user_data['contraseña']
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            user_data['contraseña'] = hashed
        
        user_data['correo'] = user_data.get('correo', '').lower().strip()
        user_data['fecha_registro'] = datetime.utcnow()
        user_data['role'] = user_data.get('role', 'user')
        
        result = mongo.db.users.insert_one(user_data)
        return str(result.inserted_id)

    @staticmethod
    def update_user(user_id, update_data):
        """Actualizar usuario"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
            
        # Hashear nueva contraseña si se proporciona
        if 'contraseña' in update_data and update_data['contraseña']:
            password = update_data['contraseña']
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            update_data['contraseña'] = hashed
            
        update_data['updated_at'] = datetime.utcnow()
        result = mongo.db.users.update_one(
            {'_id': user_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

    @staticmethod
    def delete_user(user_id):
        """Eliminar usuario"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
            
        result = mongo.db.users.delete_one({'_id': user_id})
        return result.deleted_count > 0

    @staticmethod
    def create_social_user(name, email, social_id, social_provider):
        """Crear usuario de red social"""
        user_data = {
            'nombre': name,
            'correo': email,
            'social_id': social_id,
            'social_provider': social_provider,
            'role': 'user',
            'fecha_registro': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = mongo.db.users.insert_one(user_data)
        return str(result.inserted_id)