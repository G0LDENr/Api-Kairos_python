import os
import sys
import random
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

# Cargar variables del entorno
load_dotenv()

# Configuración desde .env
MONGO_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/kairos')
DB_NAME = os.getenv('DB_NAME', 'kairos')

# Configuración de directorios
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'tutoriales')
VIDEOS_FOLDER = os.path.join(BASE_DIR, 'uploads', 'videos')  # ⭐ NUEVO: Carpeta para videos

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

def crear_directorios_uploads():
    """Crea los directorios de uploads si no existen"""
    try:
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(VIDEOS_FOLDER, exist_ok=True)  # ⭐ NUEVO
        print(f"✅ Directorios creados: {UPLOAD_FOLDER}, {VIDEOS_FOLDER}")
        return True
    except Exception as e:
        print(f"❌ Error creando directorios: {e}")
        return False

def crear_frame_video(titulo, categoria, ancho=640, alto=480):
    """Crea un frame de video con texto"""
    try:
        # Colores de fondo por categoría (mismos que las miniaturas)
        colores_categoria = {
            "Cortes": (70, 130, 180),      # Steel Blue (BGR)
            "Coloración": (147, 112, 219),  # Medium Purple
            "Peinados": (255, 165, 0),      # Orange
            "Tratamientos": (60, 179, 113), # Medium Sea Green
            "Maquillaje": (255, 105, 180),  # Hot Pink
            "Barba": (139, 69, 19),         # Saddle Brown
            "Uñas": (220, 20, 60)           # Crimson
        }
        
        color_bgr = colores_categoria.get(categoria, (100, 100, 100))
        
        # Crear frame con color de fondo
        frame = np.full((alto, ancho, 3), color_bgr, dtype=np.uint8)
        
        # Agregar texto con OpenCV
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.8
        font_color = (255, 255, 255)  # Blanco
        thickness = 2
        
        # Texto principal (título recortado)
        titulo_corto = titulo[:30] + "..." if len(titulo) > 30 else titulo
        text_size = cv2.getTextSize(titulo_corto, font, font_scale, thickness)[0]
        text_x = (ancho - text_size[0]) // 2
        text_y = (alto - text_size[1]) // 2 - 20
        
        cv2.putText(frame, titulo_corto, (text_x, text_y), font, font_scale, font_color, thickness)
        
        # Texto categoría
        cat_text = f"Categoría: {categoria}"
        cat_size = cv2.getTextSize(cat_text, font, font_scale-0.2, thickness-1)[0]
        cat_x = (ancho - cat_size[0]) // 2
        cat_y = text_y + text_size[1] + 30
        
        cv2.putText(frame, cat_text, (cat_x, cat_y), font, font_scale-0.2, font_color, thickness-1)
        
        # Texto duración
        dur_text = "Duración: 1 segundo"
        dur_size = cv2.getTextSize(dur_text, font, font_scale-0.3, thickness-1)[0]
        dur_x = (ancho - dur_size[0]) // 2
        dur_y = cat_y + cat_size[1] + 20
        
        cv2.putText(frame, dur_text, (dur_x, dur_y), font, font_scale-0.3, font_color, thickness-1)
        
        return frame
    except Exception as e:
        print(f"❌ Error creando frame de video: {e}")
        return None

def crear_video_1_segundo(tutorial_id, titulo, categoria):
    """Crea un video real de 1 segundo de duración"""
    try:
        # Configuración del video
        ancho, alto = 640, 480
        fps = 30  # 30 frames por segundo
        duracion = 1  # 1 segundo
        total_frames = fps * duracion  # 30 frames
        
        # Nombre del archivo
        nombre_archivo = f"video_{tutorial_id}.mp4"
        ruta_video = os.path.join(VIDEOS_FOLDER, nombre_archivo)
        
        # Configurar el codec y crear VideoWriter
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(ruta_video, fourcc, fps, (ancho, alto))
        
        # Crear el mismo frame 30 veces (para 1 segundo a 30fps)
        frame = crear_frame_video(titulo, categoria, ancho, alto)
        
        if frame is not None:
            for _ in range(total_frames):
                video_writer.write(frame)
            
            video_writer.release()
            print(f"✅ Video creado: {nombre_archivo}")
            return nombre_archivo
        else:
            return None
            
    except Exception as e:
        print(f"❌ Error creando video: {e}")
        return None

def crear_miniatura_placeholder(titulo, categoria, ancho=320, alto=180):
    """Crea una miniatura placeholder para el tutorial"""
    try:
        # Colores de fondo por categoría
        colores_categoria = {
            "Cortes": (70, 130, 180),      # Steel Blue
            "Coloración": (147, 112, 219),  # Medium Purple
            "Peinados": (255, 165, 0),      # Orange
            "Tratamientos": (60, 179, 113), # Medium Sea Green
            "Maquillaje": (255, 105, 180),  # Hot Pink
            "Barba": (139, 69, 19),         # Saddle Brown
            "Uñas": (220, 20, 60)           # Crimson
        }
        
        color_fondo = colores_categoria.get(categoria, (100, 100, 100))
        
        # Crear imagen
        imagen = Image.new('RGB', (ancho, alto), color_fondo)
        draw = ImageDraw.Draw(imagen)
        
        # Agregar texto
        try:
            font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
        
        # Texto principal (título recortado)
        titulo_corto = titulo[:20] + "..." if len(titulo) > 20 else titulo
        bbox_titulo = draw.textbbox((0, 0), titulo_corto, font=font)
        ancho_titulo = bbox_titulo[2] - bbox_titulo[0]
        x_titulo = (ancho - ancho_titulo) // 2
        draw.text((x_titulo, alto // 2 - 20), titulo_corto, fill=(255, 255, 255), font=font)
        
        # Texto categoría
        bbox_cat = draw.textbbox((0, 0), categoria, font=font)
        ancho_cat = bbox_cat[2] - bbox_cat[0]
        x_cat = (ancho - ancho_cat) // 2
        draw.text((x_cat, alto // 2 + 10), categoria, fill=(255, 255, 255), font=font)
        
        # Duración en esquina inferior derecha
        draw.text((ancho - 40, alto - 20), "1s", fill=(255, 255, 255), font=font)
        
        return imagen
    except Exception as e:
        print(f"❌ Error creando miniatura: {e}")
        return None

def guardar_miniatura(tutorial_id, titulo, categoria):
    """Guarda una miniatura placeholder para el tutorial"""
    try:
        imagen = crear_miniatura_placeholder(titulo, categoria)
        if imagen:
            nombre_archivo = f"miniatura_{tutorial_id}.png"
            ruta_archivo = os.path.join(UPLOAD_FOLDER, nombre_archivo)
            
            # Guardar imagen
            imagen.save(ruta_archivo, "PNG", optimize=True, quality=85)
            return nombre_archivo
    except Exception as e:
        print(f"❌ Error guardando miniatura: {e}")
    
    return None

# Datos para generar tutoriales (mantenemos los mismos)
CATEGORIAS = [
    "Cortes", "Coloración", "Peinados", "Tratamientos", 
    "Maquillaje", "Barba", "Uñas"
]

NIVELES = ["Principiante", "Intermedio", "Avanzado"]

TITULOS_POR_CATEGORIA = {
    "Cortes": [
        "Técnica de corte en capas", "Corte bob moderno", "Corte pixie paso a paso",
        "Corte degradado profesional", "Técnica de texturizado", "Corte undercut",
        "Corte mullet contemporáneo", "Técnica de rasurado", "Corte shaggy"
    ],
    "Coloración": [
        "Balayage para principiantes", "Técnica de mechas californianas",
        "Coloración global paso a paso", "Técnica de root shadow",
        "Color fantasía: azul pastel", "Técnica de ombré",
        "Coloración con foils profesional", "Técnica de baby lights"
    ],
    "Peinados": [
        "Recogido elegante para eventos", "Ondas beachy paso a paso",
        "Peinado recogido moño", "Trenza francesa básica",
        "Peinado para bodas", "Ondas con plancha",
        "Recogido casual diario", "Peinado con volumen"
    ],
    "Tratamientos": [
        "Tratamiento de keratina casero", "Hidratación profunda capilar",
        "Tratamiento reconstructor", "Mascarilla nutritiva DIY",
        "Técnica de oil treatment", "Tratamiento para cuero cabelludo"
    ],
    "Maquillaje": [
        "Maquillaje natural diario", "Técnica de contouring",
        "Maquillaje de noche elegante", "Técnica de smokey eyes",
        "Maquillaje para novias", "Técnica de base flawless"
    ],
    "Barba": [
        "Afeitado perfecto paso a paso", "Diseño de barba profesional",
        "Técnica de recorte de barba", "Cuidado de barba diario",
        "Estilo barba candado", "Técnica de degradado en barba"
    ],
    "Uñas": [
        "Manicura básica profesional", "Técnica de esmaltado perfecto",
        "Uñas acrílicas paso a paso", "Diseño de uñas francés",
        "Técnica de polygel", "Uñas esculpidas para principiantes"
    ]
}

ADJETIVOS = [
    "Fácil", "Rápido", "Profesional", "Moderno", "Elegante", "Natural",
    "Intenso", "Suave", "Dramático", "Minimalista", "Detallado", "Express"
]

def generar_titulo(categoria):
    """Genera un título para el tutorial"""
    if categoria in TITULOS_POR_CATEGORIA:
        base = random.choice(TITULOS_POR_CATEGORIA[categoria])
    else:
        base = f"Tutorial de {categoria}"
    
    adjetivo = random.choice(ADJETIVOS)
    return f"{adjetivo}: {base}"

def generar_descripcion(titulo, categoria, nivel):
    """Genera una descripción para el tutorial"""
    descripciones = [
        f"Aprende {titulo.lower()} con esta técnica {nivel.lower()}. Perfecto para salón o casa.",
        f"Tutorial {nivel.lower()} de {categoria.lower()}. {titulo} explicado paso a paso.",
        f"Domina {titulo.lower()} con este tutorial {nivel.lower()}. Resultados profesionales garantizados.",
        f"Técnica {nivel.lower()} para {titulo.lower()}. Incluye todos los secretos profesionales."
    ]
    return random.choice(descripciones)

def generar_tutoriales(db, cantidad=5000):
    """Genera tutoriales de ejemplo con VIDEOS REALES de 1 segundo"""
    print(f"🔄 Generando {cantidad} tutoriales con VIDEOS REALES de 1 segundo...")
    
    # Crear directorios de uploads
    if not crear_directorios_uploads():
        print("❌ No se pudo crear los directorios de uploads")
        return 0
    
    tutoriales = []
    contador_miniaturas = 0
    contador_videos = 0
    
    for i in range(cantidad):
        categoria = random.choice(CATEGORIAS)
        nivel = random.choice(NIVELES)
        titulo = generar_titulo(categoria)
        
        tutorial = {
            'titulo': titulo,
            'descripcion': generar_descripcion(titulo, categoria, nivel),
            'duracion': 1,  # ⭐ AHORA SÍ: 1 segundo REAL
            'categoria': categoria,
            'nivel': nivel,
            'video_url': None,  # ⭐ Se asignará con el video real
            'video_filename': None,  # ⭐ NUEVO: Nombre del archivo de video
            'miniatura': None,
            'vistas': random.randint(0, 10000),
            'likes': random.randint(0, 5000),
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc),
            'tipo_contenido': 'video_real'  # ⭐ NUEVO: Indicar que tiene video real
        }
        
        tutoriales.append(tutorial)
        
        # Mostrar progreso
        if (i + 1) % 500 == 0:
            print(f"🎬 Generados {i + 1} tutoriales...")
    
    # Insertar en la base de datos
    if tutoriales:
        try:
            result = db.tutoriales.insert_many(tutoriales)
            print(f"✅ Se insertaron {len(result.inserted_ids)} tutoriales")
            
            # Ahora crear y asignar miniaturas y videos a cada tutorial
            print("🖼️  Creando miniaturas y videos para los tutoriales...")
            for i, inserted_id in enumerate(result.inserted_ids):
                tutorial = tutoriales[i]
                tutorial_id = str(inserted_id)
                
                # ⭐ PRIMERO: Crear video real de 1 segundo
                nombre_video = crear_video_1_segundo(tutorial_id, tutorial['titulo'], tutorial['categoria'])
                if nombre_video:
                    # Actualizar tutorial con el video
                    db.tutoriales.update_one(
                        {'_id': inserted_id},
                        {'$set': {
                            'video_filename': nombre_video,
                            'video_url': f"/uploads/videos/{nombre_video}"  # ⭐ URL real
                        }}
                    )
                    contador_videos += 1
                
                # ⭐ SEGUNDO: Crear miniatura
                nombre_miniatura = guardar_miniatura(tutorial_id, tutorial['titulo'], tutorial['categoria'])
                if nombre_miniatura:
                    db.tutoriales.update_one(
                        {'_id': inserted_id},
                        {'$set': {'miniatura': nombre_miniatura}}
                    )
                    contador_miniaturas += 1
                
                if (i + 1) % 500 == 0:
                    print(f"🎥 Procesados {i + 1} tutoriales - Videos: {contador_videos}, Miniaturas: {contador_miniaturas}")
            
            print(f"✅ Se crearon {contador_videos} videos y {contador_miniaturas} miniaturas")
            
            # Crear índices
            db.tutoriales.create_index([("titulo", "text")])
            db.tutoriales.create_index([("categoria", 1)])
            db.tutoriales.create_index([("nivel", 1)])
            db.tutoriales.create_index([("vistas", -1)])
            db.tutoriales.create_index([("likes", -1)])
            print("🔍 Índices creados para optimizar búsquedas")
            
        except Exception as e:
            print(f"❌ Error al insertar tutoriales: {e}")
            return 0
    
    return len(tutoriales)

def limpiar_tutoriales(db):
    """Elimina todos los tutoriales existentes, sus miniaturas y videos"""
    try:
        # Primero obtener información de tutoriales para eliminar archivos
        tutoriales = list(db.tutoriales.find({}, {'miniatura': 1, 'video_filename': 1}))
        
        # Eliminar miniaturas y videos
        contador_miniaturas = 0
        contador_videos = 0
        
        for tutorial in tutoriales:
            # Eliminar miniatura
            if tutorial.get('miniatura'):
                ruta_miniatura = os.path.join(UPLOAD_FOLDER, tutorial['miniatura'])
                if os.path.exists(ruta_miniatura):
                    os.remove(ruta_miniatura)
                    contador_miniaturas += 1
            
            # Eliminar video
            if tutorial.get('video_filename'):
                ruta_video = os.path.join(VIDEOS_FOLDER, tutorial['video_filename'])
                if os.path.exists(ruta_video):
                    os.remove(ruta_video)
                    contador_videos += 1
        
        # Eliminar tutoriales de la base de datos
        result = db.tutoriales.delete_many({})
        print(f"🗑️  Se eliminaron {result.deleted_count} tutoriales, {contador_videos} videos y {contador_miniaturas} miniaturas")
        
    except Exception as e:
        print(f"❌ Error al limpiar tutoriales: {e}")

def mostrar_estadisticas(db):
    """Muestra estadísticas de los tutoriales"""
    try:
        total = db.tutoriales.count_documents({})
        print(f"📊 Total de tutoriales en la base: {total}")
        
        # Tutoriales con/sin miniatura y video
        con_miniatura = db.tutoriales.count_documents({'miniatura': {'$ne': None}})
        con_video = db.tutoriales.count_documents({'video_filename': {'$ne': None}})
        
        print(f"🖼️  Tutoriales con miniatura: {con_miniatura}")
        print(f"🎥 Tutoriales con video: {con_video}")
        
        # Estadísticas por categoría
        pipeline = [
            {
                '$group': {
                    '_id': '$categoria',
                    'count': {'$sum': 1},
                    'vistas_promedio': {'$avg': '$vistas'},
                    'likes_promedio': {'$avg': '$likes'},
                    'videos_contenidos': {'$sum': {'$cond': [{'$ne': ['$video_filename', None]}, 1, 0]}}
                }
            },
            {'$sort': {'count': -1}}
        ]
        
        stats = list(db.tutoriales.aggregate(pipeline))
        
        print("\n📈 Estadísticas por categoría:")
        print("=" * 80)
        for stat in stats:
            print(f"  {stat['_id']:15} | {stat['count']:4} tutoriales | {stat['vistas_promedio']:7.0f} vistas promedio | {stat['likes_promedio']:5.0f} likes promedio | {stat['videos_contenidos']:3} videos")
        print("=" * 80)
        
        # Estadísticas por nivel
        pipeline_nivel = [
            {
                '$group': {
                    '_id': '$nivel',
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'count': -1}}
        ]
        
        stats_nivel = list(db.tutoriales.aggregate(pipeline_nivel))
        
        print("\n🎓 Distribución por nivel:")
        for stat in stats_nivel:
            porcentaje = (stat['count'] / total) * 100
            print(f"  {stat['_id']:12} | {stat['count']:4} tutoriales ({porcentaje:.1f}%)")
        
    except Exception as e:
        print(f"❌ Error al obtener estadísticas: {e}")

def main():
    """Función principal"""
    print("🚀 Iniciando generación de tutoriales...")
    print(f"🎯 Objetivo: 5,000 tutoriales en la base de datos '{DB_NAME}'")
    print("📹 Características:")
    print("   - ✅ VIDEOS REALES de 1 segundo cada uno")
    print("   - ✅ Miniaturas personalizadas por categoría")
    print("   - ✅ Archivos MP4 reales servidos localmente")
    
    # Verificar que OpenCV esté instalado
    try:
        import cv2
        print("✅ OpenCV disponible para crear videos")
    except ImportError:
        print("❌ OpenCV no está instalado. Instala con: pip install opencv-python")
        return
    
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
    
    # Preguntar si limpiar tutoriales existentes
    respuesta = input("¿Deseas eliminar los tutoriales existentes antes de generar nuevos? (s/n): ")
    if respuesta.lower() == 's':
        limpiar_tutoriales(db)
    
    # Generar tutoriales
    cantidad = 5000
    total_generados = generar_tutoriales(db, cantidad)
    
    print(f"🎉 Generación completada! {total_generados} tutoriales creados.")
    
    # Mostrar estadísticas
    mostrar_estadisticas(db)
    
    print(f"\n📁 Las miniaturas se guardaron en: {UPLOAD_FOLDER}")
    print(f"🎥 Los videos se guardaron en: {VIDEOS_FOLDER}")
    print("✅ Proceso finalizado exitosamente!")

if __name__ == "__main__":
    main()