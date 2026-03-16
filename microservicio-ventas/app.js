/**
 * Microservicio de Ventas - Express + MongoDB
 * Responsable del registro de ventas.
 */

require('dotenv').config();
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const axios = require('axios');

const app = express();

// Middlewares
app.use(cors());
app.use(express.json());

// Configuración
const PORT = process.env.PORT || 5002;
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/ventas_db';
const INVENTARIO_SERVICE_URL = process.env.INVENTARIO_SERVICE_URL || 'http://localhost:5001';

// Conexión a MongoDB
mongoose.connect(MONGODB_URI)
    .then(() => console.log('✅ MongoDB conectado correctamente'))
    .catch(err => {
        console.error('❌ Error al conectar con MongoDB:', err.message);
        console.log('⚠️ El microservicio funcionará sin conexión a MongoDB');
    });

// Esquema de Venta
const ventaSchema = new mongoose.Schema({
    usuario_id: {
        type: String,
        required: true
    },
    productos: [{
        producto_id: {
            type: String,
            required: true
        },
        nombre: {
            type: String,
            required: true
        },
        cantidad: {
            type: Number,
            required: true,
            min: 1
        },
        precio_unitario: {
            type: Number,
            required: true
        },
        subtotal: {
            type: Number,
            required: true
        }
    }],
    total: {
        type: Number,
        required: true
    },
    estado: {
        type: String,
        enum: ['pendiente', 'completada', 'cancelada'],
        default: 'completada'
    },
    metodo_pago: {
        type: String,
        default: 'efectivo'
    },
    fecha_venta: {
        type: Date,
        default: Date.now
    },
    created_at: {
        type: Date,
        default: Date.now
    },
    updated_at: {
        type: Date,
        default: Date.now
    }
});

// Índices para consultas eficientes
ventaSchema.index({ usuario_id: 1 });
ventaSchema.index({ fecha_venta: 1 });
ventaSchema.index({ estado: 1 });

const Venta = mongoose.model('Venta', ventaSchema);

// ==================== ENDPOINTS ====================

// Health Check
app.get('/health', (req, res) => {
    res.json({
        status: 'ok',
        service: 'microservicio-ventas',
        mongodb_connected: mongoose.connection.readyState === 1,
        timestamp: new Date().toISOString()
    });
});

// Listar todas las ventas
app.get('/ventas', async (req, res) => {
    try {
        const { limite = 50, pagina = 1 } = req.query;
        const skip = (pagina - 1) * limite;
        
        const ventas = await Venta.find()
            .sort({ fecha_venta: -1 })
            .skip(skip)
            .limit(parseInt(limite));
        
        const total = await Venta.countDocuments();
        
        res.json({
            success: true,
            data: ventas,
            pagination: {
                total,
                pagina: parseInt(pagina),
                limite: parseInt(limite),
                total_paginas: Math.ceil(total / limite)
            }
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Obtener una venta por ID
app.get('/ventas/:id', async (req, res) => {
    try {
        const venta = await Venta.findById(req.params.id);
        
        if (!venta) {
            return res.status(404).json({
                success: false,
                error: 'Venta no encontrada'
            });
        }
        
        res.json({
            success: true,
            data: venta
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Registrar una nueva venta
app.post('/ventas', async (req, res) => {
    try {
        const { usuario_id, productos, metodo_pago } = req.body;
        
        // Validar campos requeridos
        if (!usuario_id || !productos || !Array.isArray(productos) || productos.length === 0) {
            return res.status(400).json({
                success: false,
                error: 'Los campos usuario_id y productos son requeridos'
            });
        }
        
        // Verificar stock con el microservicio de inventario
        const productosVerificar = productos.map(p => ({
            id: p.producto_id,
            cantidad: p.cantidad
        }));
        
        try {
            const verificacionResponse = await axios.post(
                `${INVENTARIO_SERVICE_URL}/productos/verificar-stock`,
                { productos: productosVerificar }
            );
            
            if (!verificacionResponse.data.disponible) {
                return res.status(400).json({
                    success: false,
                    error: 'Stock insuficiente para uno o más productos',
                    detalles: verificacionResponse.data.detalles
                });
            }
        } catch (error) {
            console.error('Error al verificar stock:', error.message);
            // Continuar sin verificación si el servicio no está disponible
        }
        
        // Calcular totales
        let total = 0;
        const productosProcesados = productos.map(p => {
            const subtotal = p.cantidad * p.precio_unitario;
            total += subtotal;
            return {
                ...p,
                subtotal
            };
        });
        
        // Crear la venta
        const venta = new Venta({
            usuario_id,
            productos: productosProcesados,
            total,
            metodo_pago: metodo_pago || 'efectivo',
            estado: 'completada'
        });
        
        await venta.save();
        
        // Actualizar stock en el microservicio de inventario
        try {
            await axios.post(
                `${INVENTARIO_SERVICE_URL}/productos/actualizar-stock`,
                { productos: productosVerificar }
            );
        } catch (error) {
            console.error('Error al actualizar stock:', error.message);
            // La venta ya está registrada, pero el stock no se actualizó
        }
        
        res.status(201).json({
            success: true,
            message: 'Venta registrada exitosamente',
            data: venta
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Consultar ventas por usuario
app.get('/ventas/usuario/:usuario_id', async (req, res) => {
    try {
        const { limite = 50, pagina = 1 } = req.query;
        const skip = (pagina - 1) * limite;
        
        const ventas = await Venta.find({ usuario_id: req.params.usuario_id })
            .sort({ fecha_venta: -1 })
            .skip(skip)
            .limit(parseInt(limite));
        
        const total = await Venta.countDocuments({ usuario_id: req.params.usuario_id });
        
        res.json({
            success: true,
            data: ventas,
            pagination: {
                total,
                pagina: parseInt(pagina),
                limite: parseInt(limite),
                total_paginas: Math.ceil(total / limite)
            }
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Consultar ventas por fecha
app.get('/ventas/fecha/:fecha', async (req, res) => {
    try {
        const fecha = new Date(req.params.fecha);
        
        if (isNaN(fecha.getTime())) {
            return res.status(400).json({
                success: false,
                error: 'Formato de fecha inválido. Use YYYY-MM-DD'
            });
        }
        
        const fechaInicio = new Date(fecha.setHours(0, 0, 0, 0));
        const fechaFin = new Date(fecha.setHours(23, 59, 59, 999));
        
        const ventas = await Venta.find({
            fecha_venta: {
                $gte: fechaInicio,
                $lte: fechaFin
            }
        }).sort({ fecha_venta: -1 });
        
        res.json({
            success: true,
            data: ventas,
            total: ventas.length
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Consultar ventas por rango de fechas
app.get('/ventas/rango-fechas', async (req, res) => {
    try {
        const { fecha_inicio, fecha_fin } = req.query;
        
        if (!fecha_inicio || !fecha_fin) {
            return res.status(400).json({
                success: false,
                error: 'Los parámetros fecha_inicio y fecha_fin son requeridos'
            });
        }
        
        const inicio = new Date(fecha_inicio);
        const fin = new Date(fecha_fin);
        
        if (isNaN(inicio.getTime()) || isNaN(fin.getTime())) {
            return res.status(400).json({
                success: false,
                error: 'Formato de fecha inválido. Use YYYY-MM-DD'
            });
        }
        
        const fechaInicio = new Date(inicio.setHours(0, 0, 0, 0));
        const fechaFin = new Date(fin.setHours(23, 59, 59, 999));
        
        const ventas = await Venta.find({
            fecha_venta: {
                $gte: fechaInicio,
                $lte: fechaFin
            }
        }).sort({ fecha_venta: -1 });
        
        res.json({
            success: true,
            data: ventas,
            total: ventas.length
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Cancelar una venta
app.put('/ventas/:id/cancelar', async (req, res) => {
    try {
        const venta = await Venta.findById(req.params.id);
        
        if (!venta) {
            return res.status(404).json({
                success: false,
                error: 'Venta no encontrada'
            });
        }
        
        if (venta.estado === 'cancelada') {
            return res.status(400).json({
                success: false,
                error: 'La venta ya está cancelada'
            });
        }
        
        // Restaurar stock
        const productosRestaurar = venta.productos.map(p => ({
            id: p.producto_id,
            cantidad: p.cantidad
        }));
        
        // Actualizar estado
        venta.estado = 'cancelada';
        venta.updated_at = new Date();
        await venta.save();
        
        // Restaurar stock en el microservicio de inventario
        try {
            // Invertir la cantidad para restaurar el stock
            const productosInvertidos = productosRestaurar.map(p => ({
                ...p,
                cantidad: -p.cantidad // Negativo para sumar al stock
            }));
            
            await axios.post(
                `${INVENTARIO_SERVICE_URL}/productos/actualizar-stock`,
                { productos: productosInvertidos.map(p => ({ id: p.id, cantidad: -p.cantidad })) }
            );
        } catch (error) {
            console.error('Error al restaurar stock:', error.message);
        }
        
        res.json({
            success: true,
            message: 'Venta cancelada exitosamente',
            data: venta
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Estadísticas de ventas
app.get('/ventas/stats/resumen', async (req, res) => {
    try {
        const totalVentas = await Venta.countDocuments({ estado: 'completada' });
        const montoTotal = await Venta.aggregate([
            { $match: { estado: 'completada' } },
            { $group: { _id: null, total: { $sum: '$total' } } }
        ]);
        
        const ventasPorDia = await Venta.aggregate([
            { $match: { estado: 'completada' } },
            {
                $group: {
                    _id: {
                        $dateToString: { format: '%Y-%m-%d', date: '$fecha_venta' }
                    },
                    cantidad: { $sum: 1 },
                    monto: { $sum: '$total' }
                }
            },
            { $sort: { _id: -1 } },
            { $limit: 30 }
        ]);
        
        res.json({
            success: true,
            data: {
                total_ventas: totalVentas,
                monto_total: montoTotal[0]?.total || 0,
                ventas_por_dia: ventasPorDia
            }
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// Iniciar servidor
app.listen(PORT, () => {
    console.log('=' .repeat(50));
    console.log('🚀 Microservicio de Ventas - Express + MongoDB');
    console.log('=' .repeat(50));
    console.log(`Puerto: ${PORT}`);
    console.log('Endpoints disponibles:');
    console.log('  - GET    /health');
    console.log('  - GET    /ventas');
    console.log('  - POST   /ventas');
    console.log('  - GET    /ventas/:id');
    console.log('  - GET    /ventas/usuario/:usuario_id');
    console.log('  - GET    /ventas/fecha/:fecha');
    console.log('  - GET    /ventas/rango-fechas');
    console.log('  - PUT    /ventas/:id/cancelar');
    console.log('  - GET    /ventas/stats/resumen');
    console.log('=' .repeat(50));
});