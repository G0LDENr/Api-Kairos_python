import os
import sys
import random
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont
import io

# Cargar variables del entorno
load_dotenv()

# Configuración desde .env
MONGO_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/kairos')
DB_NAME = os.getenv('DB_NAME', 'kairos')

# Configuración de directorios
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'productos')

def get_db_connection():
    """Establece conexión directa con MongoDB"""
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        client.admin.command('ping')
        print(f"✅ Conectado a MongoDB: {DB_NAME}")
        return db
    except Exception as e:
        print(f"❌ Error conectando a MongoDB: {e}")
        return None

def crear_directorio_uploads():
    """Crea el directorio de uploads si no existe"""
    try:
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        print(f"✅ Directorio creado: {UPLOAD_FOLDER}")
        return True
    except Exception as e:
        print(f"❌ Error creando directorio: {e}")
        return False

def crear_imagen_placeholder(texto, ancho=200, alto=200):
    """Crea una imagen placeholder simple"""
    try:
        # Crear imagen con fondo aleatorio
        colores_fondo = [
            (240, 248, 255), (255, 250, 240), (245, 245, 220), 
            (240, 255, 240), (255, 240, 245), (240, 255, 255)
        ]
        color_fondo = random.choice(colores_fondo)
        
        # Crear imagen
        imagen = Image.new('RGB', (ancho, alto), color_fondo)
        draw = ImageDraw.Draw(imagen)
        
        # Agregar texto centrado
        try:
            # Intentar usar una fuente más grande
            font = ImageFont.load_default()
            # Si quieres usar una fuente específica, descomenta la línea siguiente:
            # font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Dividir texto si es muy largo
        palabras = texto.split()
        lineas = []
        linea_actual = ""
        
        for palabra in palabras:
            if len(linea_actual + " " + palabra) <= 15:  # Máximo 15 caracteres por línea
                linea_actual += " " + palabra if linea_actual else palabra
            else:
                if linea_actual:
                    lineas.append(linea_actual)
                linea_actual = palabra
        if linea_actual:
            lineas.append(linea_actual)
        
        # Dibujar líneas de texto
        y_text = alto // 2 - (len(lineas) * 10)
        for linea in lineas:
            bbox = draw.textbbox((0, 0), linea, font=font)
            ancho_texto = bbox[2] - bbox[0]
            x_text = (ancho - ancho_texto) // 2
            draw.text((x_text, y_text), linea, fill=(100, 100, 100), font=font)
            y_text += 20
        
        return imagen
    except Exception as e:
        print(f"❌ Error creando imagen placeholder: {e}")
        return None

def guardar_imagen_placeholder(producto_id, categoria, nombre):
    """Guarda una imagen placeholder para el producto"""
    try:
        # Texto para la imagen
        texto_imagen = f"{categoria}\n{nombre[:20]}"
        
        # Crear imagen
        imagen = crear_imagen_placeholder(texto_imagen)
        if imagen:
            # Nombre del archivo
            nombre_archivo = f"producto_{producto_id}.png"
            ruta_archivo = os.path.join(UPLOAD_FOLDER, nombre_archivo)
            
            # Guardar imagen
            imagen.save(ruta_archivo, "PNG")
            print(f"🖼️  Imagen creada: {nombre_archivo}")
            return nombre_archivo
    except Exception as e:
        print(f"❌ Error guardando imagen: {e}")
    
    return None

# Categorías de productos para estética
CATEGORIAS = [
    "Shampoo", "Acondicionador", "Gel", "Cera", "Spray", "Mousse", 
    "Tinte", "Tratamiento", "Mascarilla", "Aceite", "Serum", "Crema",
    "Loción", "Exfoliante", "Tonico"
]

# Nombres de productos por categoría
PRODUCTOS_POR_CATEGORIA = {
    "Shampoo": [
        "Shampoo Hidratante", "Shampoo Anticaída", "Shampoo Revitalizante", 
        "Shampoo para Cabello Teñido", "Shampoo Anticaspa", "Shampoo Nutritivo"
    ],
    "Acondicionador": [
        "Acondicionador Hidratante", "Acondicionador Reparador", 
        "Acondicionador Sin Enjuague", "Acondicionador Profundo"
    ],
    "Gel": ["Gel Fijador", "Gel Brillante", "Gel Natural", "Gel Profesional"],
    "Cera": ["Cera Modeladora", "Cera para Barba", "Cera Mate", "Cera Brillante"],
    "Spray": ["Spray Fijador", "Spray Brillante", "Spray Termoprotector"],
    "Tinte": ["Tinte Permanente", "Tinte Semi-Permanente", "Tinte Natural"]
}

# Marcas de productos
MARCAS = [
    "L'Oréal", "Wella", "Schwarzkopf", "Matrix", "Redken", "Paul Mitchell",
    "TIGI", "Kerastase", "Moroccanoil", "Olaplex", "Pantene", "Herbal Essences"
]

def generar_descripcion(categoria, marca):
    """Genera una descripción para el producto"""
    descripciones = [
        f"{marca} {categoria} profesional para salón de belleza",
        f"{categoria} de alta calidad {marca} para cuidado capilar",
        f"Producto {marca} {categoria} con fórmula avanzada"
    ]
    return random.choice(descripciones)

def generar_precio():
    """Genera un precio aleatorio entre $50 y $500"""
    return round(random.uniform(50, 500), 2)

def generar_stock():
    """Genera stock aleatorio entre 0 y 100"""
    return random.randint(0, 100)

def generar_productos(db, cantidad=1000):  # Reducido a 1000 para prueba
    """Genera productos de ejemplo"""
    print(f"🔄 Generando {cantidad} productos...")
    
    # Crear directorio de uploads
    if not crear_directorio_uploads():
        print("❌ No se pudo crear el directorio de uploads")
        return 0
    
    productos = []
    contador_imagenes = 0
    
    for i in range(cantidad):
        # Seleccionar categoría aleatoria
        categoria = random.choice(CATEGORIAS)
        
        # Seleccionar nombre basado en la categoría
        if categoria in PRODUCTOS_POR_CATEGORIA:
            nombre_base = random.choice(PRODUCTOS_POR_CATEGORIA[categoria])
        else:
            nombre_base = f"{categoria} Profesional"
        
        marca = random.choice(MARCAS)
        nombre = f"{marca} {nombre_base}"
        
        # Crear producto sin imagen primero
        producto = {
            'nombre': nombre,
            'descripcion': generar_descripcion(categoria, marca),
            'precio': generar_precio(),
            'categoria': categoria,
            'stock': generar_stock(),
            'foto': None,  # Inicialmente sin imagen
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        productos.append(producto)
        
        # Mostrar progreso
        if (i + 1) % 500 == 0:
            print(f"📦 Generados {i + 1} productos...")
    
    # Insertar en la base de datos
    if productos:
        try:
            result = db.productos.insert_many(productos)
            print(f"✅ Se insertaron {len(result.inserted_ids)} productos")
            
            # Ahora crear y asignar imágenes a cada producto
            print("🖼️  Creando imágenes para los productos...")
            for i, inserted_id in enumerate(result.inserted_ids):
                producto = productos[i]
                producto_id = str(inserted_id)
                
                # Crear imagen placeholder
                nombre_archivo = guardar_imagen_placeholder(
                    producto_id, 
                    producto['categoria'], 
                    producto['nombre']
                )
                
                if nombre_archivo:
                    # Actualizar producto con la imagen
                    db.productos.update_one(
                        {'_id': inserted_id},
                        {'$set': {'foto': nombre_archivo}}
                    )
                    contador_imagenes += 1
                
                if (i + 1) % 500 == 0:
                    print(f"🖼️  Procesadas {i + 1} imágenes...")
            
            print(f"✅ Se crearon {contador_imagenes} imágenes")
            
            # Crear índices
            db.productos.create_index([("nombre", "text")])
            db.productos.create_index([("categoria", 1)])
            db.productos.create_index([("precio", 1)])
            print("🔍 Índices creados")
            
        except Exception as e:
            print(f"❌ Error al insertar productos: {e}")
            return 0
    
    return len(productos)

def limpiar_productos(db):
    """Elimina todos los productos existentes y sus imágenes"""
    try:
        # Primero obtener información de productos para eliminar imágenes
        productos = list(db.productos.find({}, {'foto': 1}))
        
        # Eliminar imágenes
        contador_imagenes = 0
        for producto in productos:
            if producto.get('foto'):
                ruta_imagen = os.path.join(UPLOAD_FOLDER, producto['foto'])
                if os.path.exists(ruta_imagen):
                    os.remove(ruta_imagen)
                    contador_imagenes += 1
        
        # Eliminar productos de la base de datos
        result = db.productos.delete_many({})
        print(f"🗑️  Se eliminaron {result.deleted_count} productos y {contador_imagenes} imágenes")
        
    except Exception as e:
        print(f"❌ Error al limpiar productos: {e}")

def mostrar_estadisticas(db):
    """Muestra estadísticas de los productos"""
    try:
        total = db.productos.count_documents({})
        print(f"📊 Total de productos en la base: {total}")
        
        # Productos con/sin imagen
        con_imagen = db.productos.count_documents({'foto': {'$ne': None}})
        sin_imagen = total - con_imagen
        print(f"🖼️  Productos con imagen: {con_imagen}")
        print(f"❌ Productos sin imagen: {sin_imagen}")
        
        # Estadísticas por categoría
        pipeline = [
            {
                '$group': {
                    '_id': '$categoria',
                    'count': {'$sum': 1},
                    'precio_promedio': {'$avg': '$precio'},
                    'stock_total': {'$sum': '$stock'}
                }
            },
            {'$sort': {'count': -1}}
        ]
        
        stats = list(db.productos.aggregate(pipeline))
        
        print("\n📈 Estadísticas por categoría:")
        print("=" * 60)
        for stat in stats:
            print(f"  {stat['_id']:15} | {stat['count']:4} productos | ${stat['precio_promedio']:7.2f} promedio | {stat['stock_total']:5} en stock")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error al obtener estadísticas: {e}")

def main():
    """Función principal"""
    print("🚀 Iniciando generación de productos...")
    print(f"🎯 Objetivo: 1,000 productos en la base de datos '{DB_NAME}'")  # Reducido para prueba
    
    # Establecer conexión
    db = get_db_connection()
    if db is None:
        return
    
    # Mostrar colecciones existentes
    try:
        collections = db.list_collection_names()
        print(f"📂 Colecciones en la base de datos: {collections}")
    except Exception as e:
        print(f"❌ Error al listar colecciones: {e}")
        return
    
    # Preguntar si limpiar productos existentes
    respuesta = input("¿Deseas eliminar los productos existentes antes de generar nuevos? (s/n): ")
    if respuesta.lower() == 's':
        limpiar_productos(db)
    
    # Generar productos
    cantidad = 1000  # Reducido para prueba
    total_generados = generar_productos(db, cantidad)
    
    print(f"🎉 Generación completada! {total_generados} productos creados.")
    
    # Mostrar estadísticas
    mostrar_estadisticas(db)
    
    print(f"\n📁 Las imágenes se guardaron en: {UPLOAD_FOLDER}")
    print("✅ Proceso finalizado exitosamente!")

if __name__ == "__main__":
    main()