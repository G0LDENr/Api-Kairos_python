from flask import Flask, send_from_directory, jsonify
from config import mongo
from dotenv import load_dotenv
import os
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flasgger import Swagger
from bson import ObjectId
import json

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'estilistas')
PRODUCTOS_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'productos')
TUTORIALES_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'tutoriales')
VIDEOS_FOLDER = os.path.join(BASE_DIR, 'uploads', 'videos')  # Carpeta para videos
DEFAULT_IMAGE_PATH = os.path.join(BASE_DIR, 'uploads', 'default_estilista.png')

class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    app.json_encoder = JSONEncoder

    # Configuración JWT
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'tu_super_secreto_aqui')
    jwt = JWTManager(app)

    # Configuración MongoDB
    app.config['MONGO_URI'] = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/kairos')
    
    # Configuración de directorios de uploads
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['PRODUCTOS_UPLOAD_FOLDER'] = PRODUCTOS_UPLOAD_FOLDER
    app.config['TUTORIALES_UPLOAD_FOLDER'] = TUTORIALES_UPLOAD_FOLDER
    app.config['VIDEOS_FOLDER'] = VIDEOS_FOLDER  # Configurar carpeta de videos

    # Inicializar MongoDB
    mongo.init_app(app)

    # Configurar Swagger
    app.config['SWAGGER'] = {
        'title': "Kairo's API",
        'description': "Gestión de usuarios, estilistas, citas, productos y tutoriales con MongoDB",
        'uiversion': 3,
        'specs_route': '/docs/'
    }
    Swagger(app)

    # Importar las rutas
    from Routes.user import user_bp
    from Routes.estilistas import estilista_bp
    from Routes.citas import cita_bp
    from Routes.productos import producto_bp
    from Routes.tutoriales import tutorial_bp

    # Registrar blueprints
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(estilista_bp, url_prefix='/api/estilistas')
    app.register_blueprint(cita_bp, url_prefix='/api/citas')
    app.register_blueprint(producto_bp, url_prefix='/api/productos')
    app.register_blueprint(tutorial_bp, url_prefix='/api/tutoriales')

    # Ruta para servir archivos de estilistas
    @app.route('/images/estilistas/<filename>')
    def serve_estilista_image(filename):
        if filename == 'default_estilista.png':
            return send_from_directory(os.path.join(BASE_DIR, 'uploads'), filename)

        image_path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(image_path):
            return send_from_directory(UPLOAD_FOLDER, filename)
        return send_from_directory(os.path.join(BASE_DIR, 'uploads'), 'default_estilista.png')

    # Ruta para servir archivos de productos
    @app.route('/uploads/productos/<filename>')
    def serve_producto_image(filename):
        try:
            image_path = os.path.join(PRODUCTOS_UPLOAD_FOLDER, filename)
            if os.path.exists(image_path):
                return send_from_directory(PRODUCTOS_UPLOAD_FOLDER, filename)
            else:
                return '''
                <svg width="200" height="200" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
                    <rect width="200" height="200" fill="#f0f0f0"/>
                    <text x="100" y="100" font-family="Arial" font-size="14" fill="#999" text-anchor="middle">
                        Imagen no disponible
                    </text>
                </svg>
                ''', 200, {'Content-Type': 'image/svg+xml'}
        except Exception as e:
            print(f"Error sirviendo imagen de producto: {e}")
            return 'Error cargando imagen', 404

    # Ruta para servir miniaturas de tutoriales
    @app.route('/uploads/tutoriales/<filename>')
    def serve_tutorial_image(filename):
        try:
            image_path = os.path.join(TUTORIALES_UPLOAD_FOLDER, filename)
            if os.path.exists(image_path):
                return send_from_directory(TUTORIALES_UPLOAD_FOLDER, filename)
            else:
                return '''
                <svg width="200" height="200" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
                    <rect width="200" height="200" fill="#f0f0f0"/>
                    <text x="100" y="100" font-family="Arial" font-size="14" fill="#999" text-anchor="middle">
                        Imagen no disponible
                    </text>
                </svg>
                ''', 200, {'Content-Type': 'image/svg+xml'}
        except Exception as e:
            print(f"Error sirviendo imagen de tutorial: {e}")
            return 'Error cargando imagen', 404

    # Ruta para servir archivos de video (CORREGIDA)
    @app.route('/uploads/videos/<filename>')
    def serve_video(filename):
        try:
            video_path = os.path.join(VIDEOS_FOLDER, filename)
            if os.path.exists(video_path):
                return send_from_directory(VIDEOS_FOLDER, filename)
            else:
                return jsonify({'error': 'Video no encontrado'}), 404
        except Exception as e:
            print(f"Error sirviendo video: {e}")
            return jsonify({'error': 'Error cargando video'}), 500

    # Health check
    @app.route('/health')
    def health_check():
        try:
            mongo.db.command('ping')
            return jsonify({
                'status': 'healthy',
                'database': 'connected'
            }), 200
        except Exception as e:
            return jsonify({
                'status': 'unhealthy',
                'database': 'disconnected',
                'error': str(e)
            }), 500

    # Ruta de prueba
    @app.route('/')
    def home():
        return jsonify({
            'message': 'Kairos API funcionando correctamente',
            'database': 'MongoDB',
            'status': 'online',
            'features': ['users', 'estilistas', 'citas', 'productos', 'tutoriales']
        })
    
    return app

app = create_app()

if __name__ == '__main__':
    # Crear directorios necesarios
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(PRODUCTOS_UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(TUTORIALES_UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(VIDEOS_FOLDER, exist_ok=True)  # NUEVO: Crear carpeta de videos
    os.makedirs(os.path.join(BASE_DIR, 'uploads'), exist_ok=True)
    
    try:
        with app.app_context():
            mongo.db.command('ping')
        print("✅ Conectado a MongoDB correctamente")
        print("🚀 Servidor iniciado en http://localhost:5000")
        print("📚 Documentación disponible en http://localhost:5000/docs/")
        print("🖼️  Directorio de productos: " + PRODUCTOS_UPLOAD_FOLDER)
        print("🎬 Directorio de tutoriales: " + TUTORIALES_UPLOAD_FOLDER)
        print("🎥 Directorio de videos: " + VIDEOS_FOLDER)  # NUEVO
        app.run(debug=True, port=5000)
    except Exception as e:
        print(f"❌ Error conectando a MongoDB: {e}")
        print("Por favor, verifica que MongoDB esté encendido y corriendo")