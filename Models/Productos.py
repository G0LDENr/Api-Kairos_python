from config import mongo
from bson import ObjectId
from datetime import datetime

class Producto:
    @staticmethod
    def create_producto(nombre, descripcion, precio, categoria, stock, foto=None):
        """Crear nuevo producto"""
        producto_data = {
            'nombre': nombre,
            'descripcion': descripcion,
            'precio': float(precio),
            'categoria': categoria,
            'stock': int(stock),
            'foto': foto,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = mongo.db.productos.insert_one(producto_data)
        return str(result.inserted_id)

    @staticmethod
    def find_by_id(producto_id):
        """Buscar producto por ID"""
        if isinstance(producto_id, str):
            producto_id = ObjectId(producto_id)
        return mongo.db.productos.find_one({'_id': producto_id})

    @staticmethod
    def get_all_productos():
        """Obtener todos los productos"""
        return list(mongo.db.productos.find())

    @staticmethod
    def get_productos_paginados(pagina=1, por_pagina=10):
        """Obtener productos paginados"""
        skip = (pagina - 1) * por_pagina
        return list(mongo.db.productos.find().skip(skip).limit(por_pagina))

    @staticmethod
    def count_productos():
        """Contar total de productos"""
        return mongo.db.productos.count_documents({})

    @staticmethod
    def update_producto(producto_id, **kwargs):
        """Actualizar producto"""
        if isinstance(producto_id, str):
            producto_id = ObjectId(producto_id)
            
        update_data = {'updated_at': datetime.utcnow()}
        
        campos_permitidos = ['nombre', 'descripcion', 'precio', 'categoria', 'stock', 'foto']
        for campo in campos_permitidos:
            if campo in kwargs and kwargs[campo] is not None:
                if campo in ['precio']:
                    update_data[campo] = float(kwargs[campo])
                elif campo in ['stock']:
                    update_data[campo] = int(kwargs[campo])
                else:
                    update_data[campo] = kwargs[campo]
        
        result = mongo.db.productos.update_one(
            {'_id': producto_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

    @staticmethod
    def delete_producto(producto_id):
        """Eliminar producto"""
        if isinstance(producto_id, str):
            producto_id = ObjectId(producto_id)
            
        result = mongo.db.productos.delete_one({'_id': producto_id})
        return result.deleted_count > 0

    @staticmethod
    def buscar_productos(query, campo='nombre'):
        """Buscar productos por query"""
        return list(mongo.db.productos.find({
            campo: {'$regex': query, '$options': 'i'}
        }))

    @staticmethod
    def get_productos_por_categoria(categoria):
        """Obtener productos por categoría"""
        return list(mongo.db.productos.find({'categoria': categoria}))

    @staticmethod
    def to_dict(producto):
        """Convierte el documento de producto en un diccionario"""
        if not producto:
            return None
            
        return {
            'id_producto': str(producto['_id']),
            'nombre': producto.get('nombre', ''),
            'descripcion': producto.get('descripcion', ''),
            'precio': producto.get('precio', 0),
            'categoria': producto.get('categoria', ''),
            'stock': producto.get('stock', 0),
            'foto': producto.get('foto'),
            'created_at': producto.get('created_at'),
            'updated_at': producto.get('updated_at')
        }