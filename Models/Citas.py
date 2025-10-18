from config import mongo
from bson import ObjectId
from datetime import datetime

class Cita:
    @staticmethod
    def create_cita(nombre_cliente, telefono_cliente, fecha, hora, corte, estilista_id):
        """Crear nueva cita"""
        cita_data = {
            'nombre_cliente': nombre_cliente,
            'telefono_cliente': telefono_cliente,
            'fecha': fecha,
            'hora': hora,
            'corte': corte,
            'estilista_id': estilista_id,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = mongo.db.citas.insert_one(cita_data)
        return str(result.inserted_id)

    @staticmethod
    def find_by_id(cita_id):
        """Buscar cita por ID"""
        if isinstance(cita_id, str):
            cita_id = ObjectId(cita_id)
        return mongo.db.citas.find_one({'_id': cita_id})

    @staticmethod
    def get_all_citas():
        """Obtener todas las citas"""
        return list(mongo.db.citas.find())

    @staticmethod
    def find_by_estilista(estilista_id):
        """Buscar citas por estilista"""
        if isinstance(estilista_id, str):
            estilista_id = ObjectId(estilista_id)
        return list(mongo.db.citas.find({'estilista_id': estilista_id}))

    @staticmethod
    def update_cita(cita_id, nombre_cliente=None, telefono_cliente=None, fecha=None, hora=None, corte=None, estilista_id=None):
        """Actualizar cita"""
        if isinstance(cita_id, str):
            cita_id = ObjectId(cita_id)
            
        update_data = {'updated_at': datetime.utcnow()}
        
        if nombre_cliente is not None:
            update_data['nombre_cliente'] = nombre_cliente
        if telefono_cliente is not None:
            update_data['telefono_cliente'] = telefono_cliente
        if fecha is not None:
            update_data['fecha'] = fecha
        if hora is not None:
            update_data['hora'] = hora
        if corte is not None:
            update_data['corte'] = corte
        if estilista_id is not None:
            update_data['estilista_id'] = estilista_id
        
        result = mongo.db.citas.update_one(
            {'_id': cita_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

    @staticmethod
    def delete_cita(cita_id):
        """Eliminar cita"""
        if isinstance(cita_id, str):
            cita_id = ObjectId(cita_id)
            
        result = mongo.db.citas.delete_one({'_id': cita_id})
        return result.deleted_count > 0

    @staticmethod
    def to_dict(cita):
        """Convierte el documento de cita en un diccionario"""
        if not cita:
            return None
            
        return {
            'id_cita': str(cita['_id']),
            'nombre_cliente': cita.get('nombre_cliente', ''),
            'telefono_cliente': cita.get('telefono_cliente', ''),
            'fecha': cita.get('fecha'),
            'hora': cita.get('hora', ''),
            'corte': cita.get('corte', ''),
            'estilista': cita.get('estilista_id'),
            'created_at': cita.get('created_at'),
            'updated_at': cita.get('updated_at')
        }