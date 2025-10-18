from config import mongo
from bson import ObjectId
from datetime import datetime

class Estilista:
    @staticmethod
    def create_estilista(nombre, telefono, foto=None):
        """Crear nuevo estilista"""
        estilista_data = {
            'nombre': nombre,
            'telefono': telefono,
            'foto': foto,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = mongo.db.estilistas.insert_one(estilista_data)
        return str(result.inserted_id)

    @staticmethod
    def find_by_id(estilista_id):
        """Buscar estilista por ID"""
        if isinstance(estilista_id, str):
            estilista_id = ObjectId(estilista_id)
        return mongo.db.estilistas.find_one({'_id': estilista_id})

    @staticmethod
    def get_all_estilistas():
        """Obtener todos los estilistas"""
        return list(mongo.db.estilistas.find())

    @staticmethod
    def update_estilista(estilista_id, nombre=None, telefono=None, foto=None):
        """Actualizar estilista"""
        if isinstance(estilista_id, str):
            estilista_id = ObjectId(estilista_id)
            
        update_data = {'updated_at': datetime.utcnow()}
        
        if nombre is not None:
            update_data['nombre'] = nombre
        if telefono is not None:
            update_data['telefono'] = telefono
        if foto is not None:
            update_data['foto'] = foto
        
        result = mongo.db.estilistas.update_one(
            {'_id': estilista_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

    @staticmethod
    def delete_estilista(estilista_id):
        """Eliminar estilista"""
        if isinstance(estilista_id, str):
            estilista_id = ObjectId(estilista_id)
            
        result = mongo.db.estilistas.delete_one({'_id': estilista_id})
        return result.deleted_count > 0

    @staticmethod
    def to_dict(estilista):
        """Convierte el documento de estilista en un diccionario"""
        if not estilista:
            return None
            
        return {
            'id_estilista': str(estilista['_id']),
            'foto': estilista.get('foto'),
            'nombre': estilista.get('nombre', ''),
            'telefono': estilista.get('telefono', ''),
            'created_at': estilista.get('created_at'),
            'updated_at': estilista.get('updated_at')
        }