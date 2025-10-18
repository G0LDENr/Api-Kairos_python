from Models.Citas import Cita
from Models.Estilistas import Estilista
from flask import jsonify, request
from bson import ObjectId
from datetime import datetime

def get_all_citas():
    """Obtiene todas las citas registradas"""
    try:
        citas = Cita.get_all_citas()
        citas_dict = [Cita.to_dict(cita) for cita in citas]
        return jsonify(citas_dict), 200
    except Exception as error:
        print(f"Error al obtener citas: {error}")
        return jsonify({"msg": "Error al obtener las citas"}), 500
    
def get_single_cita(cita_id):
    """Obtiene una cita específica por su ID"""
    try:
        if not ObjectId.is_valid(cita_id):
            return jsonify({"msg": "ID de cita inválido"}), 400
            
        cita = Cita.find_by_id(cita_id)
        if not cita:
            return jsonify({"msg": "Cita no encontrada"}), 404
            
        cita_dict = Cita.to_dict(cita)
        return jsonify(cita_dict), 200
    except Exception as error:
        print(f"Error al obtener la cita: {error}")
        return jsonify({"msg": "Error al obtener la cita"}), 500
    
def create_cita():
    """Crea una nueva cita en el sistema"""
    try:
        data = request.get_json()
        
        # Validación de campos obligatorios
        required_fields = ['nombre_cliente', 'telefono_cliente', 'fecha', 'hora', 'corte', 'estilista']
        if not all(key in data for key in required_fields):
            return jsonify({"msg": f"Faltan campos obligatorios: {required_fields}"}), 400

        # Validar formato de fecha
        try:
            fecha = datetime.fromisoformat(data['fecha'])
        except ValueError:
            return jsonify({"msg": "Formato de fecha inválido. Use formato ISO (YYYY-MM-DD)"}), 400

        # Validar formato de hora (HH:MM)
        if not isinstance(data['hora'], str) or len(data['hora']) != 5 or data['hora'][2] != ':':
            return jsonify({"msg": "Formato de hora inválido. Use formato HH:MM"}), 400

        # Verificar que el estilista exista
        if not ObjectId.is_valid(data['estilista']):
            return jsonify({"msg": "ID de estilista inválido"}), 400
            
        estilista = Estilista.find_by_id(data['estilista'])
        if not estilista:
            return jsonify({"msg": "El estilista especificado no existe"}), 400

        # Crear nueva cita
        cita_id = Cita.create_cita(
            nombre_cliente=data['nombre_cliente'],
            telefono_cliente=data['telefono_cliente'],
            fecha=data['fecha'],  # MongoDB almacena como string, puedes cambiar a Date si prefieres
            hora=data['hora'],
            corte=data['corte'],
            estilista_id=data['estilista']
        )

        # Obtener la cita creada
        cita = Cita.find_by_id(cita_id)
        cita_dict = Cita.to_dict(cita)
        
        return jsonify(cita_dict), 201

    except Exception as error:
        print(f"Error al crear la cita: {error}")
        return jsonify({
            "msg": "Error al crear la cita", 
            "error": str(error)
        }), 500
    
def delete_cita(cita_id):
    """Elimina una cita del sistema"""
    try:
        if not ObjectId.is_valid(cita_id):
            return jsonify({"msg": "ID de cita inválido"}), 400
            
        if Cita.delete_cita(cita_id):
            return jsonify({"msg": "Cita eliminada exitosamente"}), 200
        else:
            return jsonify({"msg": "Cita no encontrada"}), 404
            
    except Exception as error:
        print(f"Error al eliminar la cita: {error}")
        return jsonify({"msg": "Error al eliminar la cita"}), 500
    
def update_cita(cita_id):
    """Actualiza los datos de una cita existente"""
    try:
        if not ObjectId.is_valid(cita_id):
            return jsonify({"msg": "ID de cita inválido"}), 400
            
        cita = Cita.find_by_id(cita_id)
        if not cita:
            return jsonify({"msg": "Cita no encontrada"}), 404

        data = request.get_json()

        # Preparar datos de actualización
        nombre_cliente = data.get('nombre_cliente')
        telefono_cliente = data.get('telefono_cliente')
        fecha = data.get('fecha')
        hora = data.get('hora')
        corte = data.get('corte')
        estilista_id = data.get('estilista')

        # Validaciones
        if fecha:
            try:
                datetime.fromisoformat(fecha)
            except ValueError:
                return jsonify({"msg": "Formato de fecha inválido. Use formato ISO (YYYY-MM-DD)"}), 400

        if hora:
            if not isinstance(hora, str) or len(hora) != 5 or hora[2] != ':':
                return jsonify({"msg": "Formato de hora inválido. Use formato HH:MM"}), 400

        if estilista_id:
            if not ObjectId.is_valid(estilista_id):
                return jsonify({"msg": "ID de estilista inválido"}), 400
            estilista = Estilista.find_by_id(estilista_id)
            if not estilista:
                return jsonify({"msg": "El estilista especificado no existe"}), 400

        # Actualizar la cita
        if Cita.update_cita(
            cita_id, 
            nombre_cliente, 
            telefono_cliente, 
            fecha, 
            hora, 
            corte, 
            estilista_id
        ):
            # Obtener la cita actualizada
            cita_actualizada = Cita.find_by_id(cita_id)
            cita_dict = Cita.to_dict(cita_actualizada)
            
            return jsonify({
                "msg": "Cita actualizada exitosamente",
                "cita": cita_dict
            }), 200
        else:
            return jsonify({"msg": "Error al actualizar la cita"}), 500
        
    except Exception as error:
        print(f"Error al actualizar la cita: {error}")
        return jsonify({
            "msg": "Error al actualizar la cita",
            "error": str(error)
        }), 500