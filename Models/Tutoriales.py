from config import mongo
from bson import ObjectId
from datetime import datetime

class Tutorial:
    @staticmethod
    def create_tutorial(titulo, descripcion, duracion, categoria, nivel, video_url, miniatura=None):
        """Crear nuevo tutorial"""
        tutorial_data = {
            'titulo': titulo,
            'descripcion': descripcion,
            'duracion': duracion,
            'categoria': categoria,
            'nivel': nivel,
            'video_url': video_url,
            'miniatura': miniatura,
            'vistas': 0,
            'likes': 0,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = mongo.db.tutoriales.insert_one(tutorial_data)
        return str(result.inserted_id)

    @staticmethod
    def find_by_id(tutorial_id):
        """Buscar tutorial por ID"""
        if isinstance(tutorial_id, str):
            tutorial_id = ObjectId(tutorial_id)
        return mongo.db.tutoriales.find_one({'_id': tutorial_id})

    @staticmethod
    def get_all_tutoriales():
        """Obtener todos los tutoriales"""
        return list(mongo.db.tutoriales.find())

    @staticmethod
    def get_tutoriales_paginados(pagina=1, por_pagina=10):
        """Obtener tutoriales paginados"""
        skip = (pagina - 1) * por_pagina
        return list(mongo.db.tutoriales.find().skip(skip).limit(por_pagina))

    @staticmethod
    def count_tutoriales():
        """Contar total de tutoriales"""
        return mongo.db.tutoriales.count_documents({})

    @staticmethod
    def update_tutorial(tutorial_id, **kwargs):
        """Actualizar tutorial"""
        if isinstance(tutorial_id, str):
            tutorial_id = ObjectId(tutorial_id)
            
        update_data = {'updated_at': datetime.utcnow()}
        
        campos_permitidos = ['titulo', 'descripcion', 'duracion', 'categoria', 'nivel', 'video_url', 'miniatura', 'vistas', 'likes']
        for campo in campos_permitidos:
            if campo in kwargs and kwargs[campo] is not None:
                update_data[campo] = kwargs[campo]
        
        result = mongo.db.tutoriales.update_one(
            {'_id': tutorial_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

    @staticmethod
    def delete_tutorial(tutorial_id):
        """Eliminar tutorial"""
        if isinstance(tutorial_id, str):
            tutorial_id = ObjectId(tutorial_id)
            
        result = mongo.db.tutoriales.delete_one({'_id': tutorial_id})
        return result.deleted_count > 0

    @staticmethod
    def buscar_tutoriales(query, campo='titulo'):
        """Buscar tutoriales por query"""
        return list(mongo.db.tutoriales.find({
            campo: {'$regex': query, '$options': 'i'}
        }))

    @staticmethod
    def get_tutoriales_por_categoria(categoria):
        """Obtener tutoriales por categoría"""
        return list(mongo.db.tutoriales.find({'categoria': categoria}))

    @staticmethod
    def get_tutoriales_por_nivel(nivel):
        """Obtener tutoriales por nivel"""
        return list(mongo.db.tutoriales.find({'nivel': nivel}))

    @staticmethod
    def incrementar_vistas(tutorial_id):
        """Incrementar contador de vistas"""
        if isinstance(tutorial_id, str):
            tutorial_id = ObjectId(tutorial_id)
            
        mongo.db.tutoriales.update_one(
            {'_id': tutorial_id},
            {'$inc': {'vistas': 1}}
        )

    @staticmethod
    def to_dict(tutorial):
        """Convierte el documento de tutorial en un diccionario"""
        if not tutorial:
            return None
            
        return {
            'id_tutorial': str(tutorial['_id']),
            'titulo': tutorial.get('titulo', ''),
            'descripcion': tutorial.get('descripcion', ''),
            'duracion': tutorial.get('duracion', 0),
            'categoria': tutorial.get('categoria', ''),
            'nivel': tutorial.get('nivel', ''),
            'video_url': tutorial.get('video_url', ''),
            'miniatura': tutorial.get('miniatura'),
            'vistas': tutorial.get('vistas', 0),
            'likes': tutorial.get('likes', 0),
            'created_at': tutorial.get('created_at'),
            'updated_at': tutorial.get('updated_at')
        }