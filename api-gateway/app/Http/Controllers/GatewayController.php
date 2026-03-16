<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;

class GatewayController extends Controller
{
    // URLs de los microservicios
    private $inventarioServiceUrl;
    private $ventasServiceUrl;

    public function __construct()
    {
        $this->inventarioServiceUrl = env('INVENTARIO_SERVICE_URL', 'http://localhost:5001');
        $this->ventasServiceUrl = env('VENTAS_SERVICE_URL', 'http://localhost:5002');
    }

    // ==================== PRODUCTOS (Inventario Service) ====================

    /**
     * Listar todos los productos
     */
    public function listarProductos(Request $request)
    {
        try {
            $response = Http::get("{$this->inventarioServiceUrl}/productos");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Obtener un producto por ID
     */
    public function obtenerProducto(Request $request, $id)
    {
        try {
            $response = Http::get("{$this->inventarioServiceUrl}/productos/{$id}");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Registrar un nuevo producto
     */
    public function registrarProducto(Request $request)
    {
        try {
            $response = Http::post("{$this->inventarioServiceUrl}/productos", $request->all());
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Actualizar un producto
     */
    public function actualizarProducto(Request $request, $id)
    {
        try {
            $response = Http::put("{$this->inventarioServiceUrl}/productos/{$id}", $request->all());
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Eliminar un producto
     */
    public function eliminarProducto(Request $request, $id)
    {
        try {
            $response = Http::delete("{$this->inventarioServiceUrl}/productos/{$id}");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Verificar stock de un producto
     */
    public function verificarStock(Request $request, $id)
    {
        try {
            $response = Http::get("{$this->inventarioServiceUrl}/productos/{$id}/stock");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Listar productos por categoría
     */
    public function productosPorCategoria(Request $request, $categoria)
    {
        try {
            $response = Http::get("{$this->inventarioServiceUrl}/productos/categoria/{$categoria}");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de inventario: ' . $e->getMessage()
            ], 503);
        }
    }

    // ==================== VENTAS (Ventas Service) ====================

    /**
     * Listar todas las ventas
     */
    public function listarVentas(Request $request)
    {
        try {
            $queryParams = $request->query();
            $response = Http::get("{$this->ventasServiceUrl}/ventas", $queryParams);
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Obtener una venta por ID
     */
    public function obtenerVenta(Request $request, $id)
    {
        try {
            $response = Http::get("{$this->ventasServiceUrl}/ventas/{$id}");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Registrar una nueva venta
     */
    public function registrarVenta(Request $request)
    {
        try {
            // Agregar el ID del usuario autenticado
            $data = $request->all();
            $data['usuario_id'] = $request->user->sub;
            
            $response = Http::post("{$this->ventasServiceUrl}/ventas", $data);
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Consultar ventas por usuario
     */
    public function ventasPorUsuario(Request $request, $usuario_id = null)
    {
        try {
            // Si no se proporciona usuario_id, usar el del token
            if (!$usuario_id) {
                $usuario_id = $request->user->sub;
            }
            
            $queryParams = $request->query();
            $response = Http::get("{$this->ventasServiceUrl}/ventas/usuario/{$usuario_id}", $queryParams);
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Consultar ventas por fecha
     */
    public function ventasPorFecha(Request $request, $fecha)
    {
        try {
            $response = Http::get("{$this->ventasServiceUrl}/ventas/fecha/{$fecha}");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Consultar ventas por rango de fechas
     */
    public function ventasPorRangoFechas(Request $request)
    {
        try {
            $queryParams = $request->query();
            $response = Http::get("{$this->ventasServiceUrl}/ventas/rango-fechas", $queryParams);
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Cancelar una venta
     */
    public function cancelarVenta(Request $request, $id)
    {
        try {
            $response = Http::put("{$this->ventasServiceUrl}/ventas/{$id}/cancelar");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    /**
     * Estadísticas de ventas
     */
    public function estadisticasVentas(Request $request)
    {
        try {
            $response = Http::get("{$this->ventasServiceUrl}/ventas/stats/resumen");
            
            return response()->json($response->json(), $response->status());
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => 'Error al comunicarse con el servicio de ventas: ' . $e->getMessage()
            ], 503);
        }
    }

    // ==================== HEALTH CHECKS ====================

    /**
     * Health check del Gateway
     */
    public function healthCheck(Request $request)
    {
        $inventarioStatus = 'unknown';
        $ventasStatus = 'unknown';

        try {
            $inventarioResponse = Http::timeout(5)->get("{$this->inventarioServiceUrl}/health");
            $inventarioStatus = $inventarioResponse->successful() ? 'ok' : 'error';
        } catch (\Exception $e) {
            $inventarioStatus = 'unavailable';
        }

        try {
            $ventasResponse = Http::timeout(5)->get("{$this->ventasServiceUrl}/health");
            $ventasStatus = $ventasResponse->successful() ? 'ok' : 'error';
        } catch (\Exception $e) {
            $ventasStatus = 'unavailable';
        }

        return response()->json([
            'success' => true,
            'service' => 'api-gateway',
            'timestamp' => now()->toISOString(),
            'services' => [
                'inventario' => $inventarioStatus,
                'ventas' => $ventasStatus
            ]
        ], 200);
    }
}