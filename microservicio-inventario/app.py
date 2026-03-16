"""
Microservicio de Inventario - Flask + Firebase
Responsable de la gestión de productos e inventario.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)


firebase_creds_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'firebase-credentials.json')

try:
    if os.path.exists(firebase_creds_path):
        cred = credentials.Certificate(firebase_creds_path)
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        print("✅ Firebase conectado correctamente")
    else:
        print("⚠️ Archivo de credenciales de Firebase no encontrado.")
        print("   El microservicio funcionará en modo simulación.")
        db = None
except Exception as e:
    print(f"❌ Error al conectar con Firebase: {e}")
    db = None

# Colección de productos en Firestore
PRODUCTS_COLLECTION = 'productos'

# ==================== ENDPOINTS ====================

@app.route('/health', methods=['GET'])
def health_check():
    """Verificar estado del microservicio"""
    return jsonify({
        'status': 'ok',
        'service': 'microservicio-inventario',
        'firebase_connected': db is not None,
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.route('/productos', methods=['GET'])
def listar_productos():
    """
    Listar todos los productos
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        productos_ref = db.collection(PRODUCTS_COLLECTION)
        docs = productos_ref.stream()
        
        productos = []
        for doc in docs:
            producto = doc.to_dict()
            producto['id'] = doc.id
            productos.append(producto)
        
        return jsonify({
            'success': True,
            'data': productos,
            'total': len(productos)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/<producto_id>', methods=['GET'])
def obtener_producto(producto_id):
    """
    Obtener un producto por su ID
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        producto = doc.to_dict()
        producto['id'] = doc.id
        
        return jsonify({
            'success': True,
            'data': producto
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos', methods=['POST'])
def registrar_producto():
    """
    Registrar un nuevo producto
    
    Body:
    {
        "nombre": "string",
        "descripcion": "string",
        "precio": float,
        "stock": integer,
        "categoria": "string"
    }
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        data = request.get_json()
        
        # Validar campos requeridos
        campos_requeridos = ['nombre', 'precio', 'stock']
        for campo in campos_requeridos:
            if campo not in data:
                return jsonify({
                    'success': False,
                    'error': f'El campo {campo} es requerido'
                }), 400
        
        # Crear documento del producto
        producto = {
            'nombre': data['nombre'],
            'descripcion': data.get('descripcion', ''),
            'precio': float(data['precio']),
            'stock': int(data['stock']),
            'categoria': data.get('categoria', 'general'),
            'activo': True,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        # Guardar en Firebase
        doc_ref = db.collection(PRODUCTS_COLLECTION).document()
        doc_ref.set(producto)
        
        producto['id'] = doc_ref.id
        
        return jsonify({
            'success': True,
            'message': 'Producto registrado exitosamente',
            'data': producto
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/<producto_id>', methods=['PUT'])
def actualizar_producto(producto_id):
    """
    Actualizar un producto existente
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        data = request.get_json()
        
        doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        # Preparar datos de actualización
        update_data = {'updated_at': datetime.utcnow().isoformat()}
        
        if 'nombre' in data:
            update_data['nombre'] = data['nombre']
        if 'descripcion' in data:
            update_data['descripcion'] = data['descripcion']
        if 'precio' in data:
            update_data['precio'] = float(data['precio'])
        if 'stock' in data:
            update_data['stock'] = int(data['stock'])
        if 'categoria' in data:
            update_data['categoria'] = data['categoria']
        if 'activo' in data:
            update_data['activo'] = data['activo']
        
        doc_ref.update(update_data)
        
        producto_actualizado = doc_ref.get().to_dict()
        producto_actualizado['id'] = producto_id
        
        return jsonify({
            'success': True,
            'message': 'Producto actualizado exitosamente',
            'data': producto_actualizado
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/<producto_id>', methods=['DELETE'])
def eliminar_producto(producto_id):
    """
    Eliminar un producto
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        doc_ref.delete()
        
        return jsonify({
            'success': True,
            'message': 'Producto eliminado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/<producto_id>/stock', methods=['GET'])
def verificar_stock(producto_id):
    """
    Verificar stock disponible de un producto
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        producto = doc.to_dict()
        
        return jsonify({
            'success': True,
            'data': {
                'id': producto_id,
                'nombre': producto.get('nombre'),
                'stock_disponible': producto.get('stock', 0),
                'disponible': producto.get('stock', 0) > 0
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/verificar-stock', methods=['POST'])
def verificar_stock_multiple():
    """
    Verificar stock de múltiples productos para una venta
    
    Body:
    {
        "productos": [
            {"id": "producto_id", "cantidad": 2},
            {"id": "producto_id2", "cantidad": 1}
        ]
    }
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        data = request.get_json()
        productos_solicitados = data.get('productos', [])
        
        resultados = []
        todos_disponibles = True
        
        for item in productos_solicitados:
            producto_id = item.get('id')
            cantidad_solicitada = item.get('cantidad', 0)
            
            doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                resultados.append({
                    'id': producto_id,
                    'disponible': False,
                    'error': 'Producto no encontrado'
                })
                todos_disponibles = False
                continue
            
            producto = doc.to_dict()
            stock_actual = producto.get('stock', 0)
            disponible = stock_actual >= cantidad_solicitada
            
            resultados.append({
                'id': producto_id,
                'nombre': producto.get('nombre'),
                'stock_actual': stock_actual,
                'cantidad_solicitada': cantidad_solicitada,
                'disponible': disponible
            })
            
            if not disponible:
                todos_disponibles = False
        
        return jsonify({
            'success': True,
            'disponible': todos_disponibles,
            'detalles': resultados
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/actualizar-stock', methods=['POST'])
def actualizar_stock_venta():
    """
    Actualizar el stock después de una venta
    
    Body:
    {
        "productos": [
            {"id": "producto_id", "cantidad": 2},
            {"id": "producto_id2", "cantidad": 1}
        ]
    }
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        data = request.get_json()
        productos_vendidos = data.get('productos', [])
        
        # Usar batch para actualización atómica
        batch = db.batch()
        actualizaciones = []
        
        for item in productos_vendidos:
            producto_id = item.get('id')
            cantidad_vendida = item.get('cantidad', 0)
            
            doc_ref = db.collection(PRODUCTS_COLLECTION).document(producto_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return jsonify({
                    'success': False,
                    'error': f'Producto {producto_id} no encontrado'
                }), 404
            
            producto = doc.to_dict()
            stock_actual = producto.get('stock', 0)
            nuevo_stock = stock_actual - cantidad_vendida
            
            if nuevo_stock < 0:
                return jsonify({
                    'success': False,
                    'error': f'Stock insuficiente para {producto.get("nombre")}',
                    'stock_disponible': stock_actual,
                    'cantidad_solicitada': cantidad_vendida
                }), 400
            
            batch.update(doc_ref, {
                'stock': nuevo_stock,
                'updated_at': datetime.utcnow().isoformat()
            })
            
            actualizaciones.append({
                'id': producto_id,
                'stock_anterior': stock_actual,
                'stock_nuevo': nuevo_stock
            })
        
        # Ejecutar batch
        batch.commit()
        
        return jsonify({
            'success': True,
            'message': 'Stock actualizado exitosamente',
            'actualizaciones': actualizaciones
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/productos/categoria/<categoria>', methods=['GET'])
def productos_por_categoria(categoria):
    """
    Listar productos por categoría
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase no configurado'}), 503
        
        productos_ref = db.collection(PRODUCTS_COLLECTION).where('categoria', '==', categoria)
        docs = productos_ref.stream()
        
        productos = []
        for doc in docs:
            producto = doc.to_dict()
            producto['id'] = doc.id
            productos.append(producto)
        
        return jsonify({
            'success': True,
            'data': productos,
            'total': len(productos)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Microservicio de Inventario - Flask + Firebase")
    print("=" * 50)
    print("Puerto: 5001")
    print("Endpoints disponibles:")
    print("  - GET    /health")
    print("  - GET    /productos")
    print("  - POST   /productos")
    print("  - GET    /productos/<id>")
    print("  - PUT    /productos/<id>")
    print("  - DELETE /productos/<id>")
    print("  - GET    /productos/<id>/stock")
    print("  - POST   /productos/verificar-stock")
    print("  - POST   /productos/actualizar-stock")
    print("  - GET    /productos/categoria/<categoria>")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5001, debug=True)