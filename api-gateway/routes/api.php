<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\AuthController;
use App\Http\Controllers\GatewayController;

/*
|--------------------------------------------------------------------------
| API Routes
|--------------------------------------------------------------------------
|
| Aquí se registran las rutas del API Gateway para el sistema de ventas.
|
*/

// ==================== RUTAS PÚBLICAS ====================

// Health Check
Route::get('/health', [GatewayController::class, 'healthCheck']);

// Autenticación (sin JWT requerido)
Route::prefix('auth')->group(function () {
    Route::post('/register', [AuthController::class, 'register']);
    Route::post('/login', [AuthController::class, 'login']);
});

// ==================== RUTAS PROTEGIDAS (Requieren JWT) ====================

Route::middleware(['jwt.auth'])->group(function () {
    
    // ------------------ AUTENTICACIÓN ------------------
    Route::prefix('auth')->group(function () {
        Route::get('/me', [AuthController::class, 'me']);
        Route::post('/logout', [AuthController::class, 'logout']);
        Route::post('/refresh', [AuthController::class, 'refresh']);
        Route::get('/validate', [AuthController::class, 'validateToken']);
    });

    // ------------------ PRODUCTOS (Inventario) ------------------
    Route::prefix('productos')->group(function () {
        Route::get('/', [GatewayController::class, 'listarProductos']);
        Route::post('/', [GatewayController::class, 'registrarProducto']);
        Route::get('/categoria/{categoria}', [GatewayController::class, 'productosPorCategoria']);
        Route::get('/{id}', [GatewayController::class, 'obtenerProducto'])->where('id', '[^/]+');
        Route::put('/{id}', [GatewayController::class, 'actualizarProducto'])->where('id', '[^/]+');
        Route::delete('/{id}', [GatewayController::class, 'eliminarProducto'])->where('id', '[^/]+');
        Route::get('/{id}/stock', [GatewayController::class, 'verificarStock'])->where('id', '[^/]+');
    });

    // ------------------ VENTAS ------------------
    Route::prefix('ventas')->group(function () {
        Route::get('/', [GatewayController::class, 'listarVentas']);
        Route::post('/', [GatewayController::class, 'registrarVenta']);
        Route::get('/stats/resumen', [GatewayController::class, 'estadisticasVentas']);
        Route::get('/mis-ventas', [GatewayController::class, 'ventasPorUsuario']);
        Route::get('/usuario/{usuario_id}', [GatewayController::class, 'ventasPorUsuario']);
        Route::get('/fecha/{fecha}', [GatewayController::class, 'ventasPorFecha']);
        Route::get('/rango-fechas', [GatewayController::class, 'ventasPorRangoFechas']);
        Route::get('/{id}', [GatewayController::class, 'obtenerVenta']);
        Route::put('/{id}/cancelar', [GatewayController::class, 'cancelarVenta']);
    });
});