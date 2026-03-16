# Sistema de Ventas con Arquitectura de Microservicios

## Descripción General

Este proyecto implementa un sistema de registro de ventas para una tienda utilizando una arquitectura basada en microservicios. El sistema está compuesto por tres componentes principales:

1. **API Gateway** (Laravel) - Punto de entrada único para todas las solicitudes del cliente
2. **Microservicio de Inventario** (Flask + Firebase) - Gestión de productos e inventario
3. **Microservicio de Ventas** (Express + MongoDB) - Registro y consulta de ventas

---

## Arquitectura del Sistema

```
                    ┌─────────────────────────────────────┐
                    │         CLIENTE (Frontend)          │
                    └─────────────────────────────────────┘
                                      │
                                      │ HTTP Requests
                                      ▼
                    ┌─────────────────────────────────────┐
                    │         API GATEWAY (Laravel)       │
                    │         Puerto: 8000                │
                    │  ┌─────────────────────────────┐    │
                    │  │ - Autenticación JWT         │    │
                    │  │ - Validación de Tokens      │    │
                    │  │ - Routing de Endpoints      │    │
                    │  │ - Comunicación con MS       │    │
                    │  └─────────────────────────────┘    │
                    │         Base de datos: SQLite       │
                    └─────────────────────────────────────┘
                           │                    │
              ┌────────────┘                    └────────────┐
              │                                              │
              ▼                                              ▼
┌──────────────────────────────┐          ┌──────────────────────────────┐
│  MICROSERVICIO INVENTARIO    │          │    MICROSERVICIO VENTAS      │
│  (Flask + Firebase)          │          │    (Express + MongoDB)       │
│  Puerto: 5001                │          │    Puerto: 5002              │
│                              │          │                              │
│  - Registro de productos     │          │  - Registro de ventas        │
│  - Consulta de productos     │◄────────►│  - Consulta de ventas        │
│  - Verificación de stock     │          │  - Ventas por fecha          │
│  - Actualización inventario  │          │  - Ventas por usuario        │
│                              │          │                              │
│  Base de datos: Firebase     │          │  Base de datos: MongoDB      │
│  (Firestore)                 │          │                              │
└──────────────────────────────┘          └──────────────────────────────┘
```

---

## Tecnologías Utilizadas

| Componente | Tecnología | Base de Datos |
|------------|------------|---------------|
| API Gateway | Laravel 12 (PHP) | SQLite |
| Autenticación | JWT (firebase/php-jwt) | - |
| Microservicio Inventario | Flask (Python) | Firebase Firestore |
| Microservicio Ventas | Express (Node.js) | MongoDB |

---

## Estructura del Proyecto

```
Taller1Software/
├── api-gateway/                    # API Gateway - Laravel
│   ├── app/
│   │   └── Http/
│   │       ├── Controllers/
│   │       │   ├── AuthController.php      # Autenticación JWT
│   │       │   └── GatewayController.php   # Proxy a microservicios
│   │       └── Middleware/
│   │           └── JwtMiddleware.php       # Validación de tokens
│   ├── bootstrap/
│   │   └── app.php
│   ├── config/
│   ├── routes/
│   │   └── api.php                         # Rutas del Gateway
│   └── .env                                # Configuración
│
├── microservicio-inventario/       # Microservicio Flask
│   ├── app.py                       # Aplicación principal
│   ├── requirements.txt             # Dependencias Python
│   └── firebase-credentials.json    # Credenciales Firebase (a configurar)
│
├── microservicio-ventas/           # Microservicio Express
│   ├── app.js                       # Aplicación principal
│   ├── package.json                 # Dependencias Node.js
│   └── .env                         # Configuración
│
└── docs/                           # Documentación
    └── README.md                   # Este archivo
```

---

## 🚀 Instalación y Configuración

### Prerrequisitos

- PHP 8.1+
- Python 3.8+
- Node.js 18+
- MongoDB
- Cuenta de Firebase con proyecto creado

### 1. API Gateway (Laravel)

```bash
cd api-gateway
composer install
php artisan serve
```

### 2. Microservicio Inventario (Flask)

```bash
cd microservicio-inventario
pip install -r requirements.txt

# Configurar Firebase:
# 1. Ir a Firebase Console > Project Settings > Service Accounts
# 2. Generar nueva clave privada
# 3. Guardar como firebase-credentials.json en la carpeta

python app.py
```

### 3. Microservicio Ventas (Express)

```bash
cd microservicio-ventas
npm install

# Configurar MongoDB en .env
# MONGODB_URI=mongodb://localhost:27017/ventas_db

npm start
```

---

## Endpoints Documentados

### Base URL del Gateway: `http://localhost:8000/api`

### Autenticación

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Registrar nuevo usuario | No |
| POST | `/auth/login` | Iniciar sesión | No |
| GET | `/auth/me` | Obtener usuario actual | Sí |
| POST | `/auth/logout` | Cerrar sesión | Sí |
| POST | `/auth/refresh` | Refrescar token | Sí |
| GET | `/auth/validate` | Validar token | Sí |

#### Registrar Usuario
```http
POST /api/auth/register
Content-Type: application/json

{
    "name": "Juan Pérez",
    "email": "juan@example.com",
    "password": "password123",
    "password_confirmation": "password123"
}
```

**Respuesta:**
```json
{
    "success": true,
    "message": "Usuario registrado exitosamente",
    "data": {
        "user": {
            "id": 1,
            "name": "Juan Pérez",
            "email": "juan@example.com"
        },
        "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
        "token_type": "Bearer",
        "expires_in": 86400
    }
}
```

#### Iniciar Sesión
```http
POST /api/auth/login
Content-Type: application/json

{
    "email": "juan@example.com",
    "password": "password123"
}
```

---

### Productos (Inventario)

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/productos` | Listar todos los productos | Sí |
| POST | `/productos` | Registrar nuevo producto | Sí |
| GET | `/productos/{id}` | Obtener producto por ID | Sí |
| PUT | `/productos/{id}` | Actualizar producto | Sí |
| DELETE | `/productos/{id}` | Eliminar producto | Sí |
| GET | `/productos/{id}/stock` | Verificar stock | Sí |
| GET | `/productos/categoria/{categoria}` | Productos por categoría | Sí |

#### Registrar Producto
```http
POST /api/productos
Authorization: Bearer {token}
Content-Type: application/json

{
    "nombre": "Laptop HP",
    "descripcion": "Laptop HP 15.6 pulgadas",
    "precio": 1500.00,
    "stock": 10,
    "categoria": "computadoras"
}
```

**Respuesta:**
```json
{
    "success": true,
    "message": "Producto registrado exitosamente",
    "data": {
        "id": "abc123",
        "nombre": "Laptop HP",
        "descripcion": "Laptop HP 15.6 pulgadas",
        "precio": 1500.00,
        "stock": 10,
        "categoria": "computadoras",
        "activo": true,
        "created_at": "2024-01-15T10:30:00",
        "updated_at": "2024-01-15T10:30:00"
    }
}
```

---

### Ventas

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/ventas` | Listar todas las ventas | Sí |
| POST | `/ventas` | Registrar nueva venta | Sí |
| GET | `/ventas/{id}` | Obtener venta por ID | Sí |
| GET | `/ventas/mis-ventas` | Ventas del usuario actual | Sí |
| GET | `/ventas/usuario/{id}` | Ventas por usuario | Sí |
| GET | `/ventas/fecha/{fecha}` | Ventas por fecha | Sí |
| GET | `/ventas/rango-fechas` | Ventas por rango | Sí |
| PUT | `/ventas/{id}/cancelar` | Cancelar venta | Sí |
| GET | `/ventas/stats/resumen` | Estadísticas | Sí |

#### Registrar Venta
```http
POST /api/ventas
Authorization: Bearer {token}
Content-Type: application/json

{
    "productos": [
        {
            "producto_id": "abc123",
            "nombre": "Laptop HP",
            "cantidad": 2,
            "precio_unitario": 1500.00
        },
        {
            "producto_id": "def456",
            "nombre": "Mouse Logitech",
            "cantidad": 3,
            "precio_unitario": 25.00
        }
    ],
    "metodo_pago": "tarjeta"
}
```

**Respuesta:**
```json
{
    "success": true,
    "message": "Venta registrada exitosamente",
    "data": {
        "_id": "67a1b2c3d4e5f6",
        "usuario_id": "1",
        "productos": [
            {
                "producto_id": "abc123",
                "nombre": "Laptop HP",
                "cantidad": 2,
                "precio_unitario": 1500.00,
                "subtotal": 3000.00
            },
            {
                "producto_id": "def456",
                "nombre": "Mouse Logitech",
                "cantidad": 3,
                "precio_unitario": 25.00,
                "subtotal": 75.00
            }
        ],
        "total": 3075.00,
        "estado": "completada",
        "metodo_pago": "tarjeta",
        "fecha_venta": "2024-01-15T10:35:00.000Z"
    }
}
```

---

## Flujo de Registro de una Venta

El siguiente diagrama muestra el proceso completo para registrar una venta:

```
┌──────────┐      ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│  Cliente │      │ API Gateway │      │  Inventario │      │   Ventas    │
└────┬─────┘      └──────┬──────┘      └──────┬──────┘      └──────┬──────┘
     │                   │                    │                    │
     │  POST /ventas     │                    │                    │
     │  + Bearer Token   │                    │                    │
     │──────────────────►│                    │                    │
     │                   │                    │                    │
     │                   │ 1. Validar JWT     │                    │
     │                   │ ────────────────►  │                    │
     │                   │    (JwtMiddleware) │                    │
     │                   │                    │                    │
     │                   │ 2. Verificar Stock │                    │
     │                   │───────────────────►│                    │
     │                   │                    │                    │
     │                   │   Stock OK/Error   │                    │
     │                   │◄───────────────────│                    │
     │                   │                    │                    │
     │                   │ 3. Registrar Venta │                    │
     │                   │────────────────────────────────────────►│
     │                   │                    │                    │
     │                   │                    │ 4. Actualizar Stock│
     │                   │                    │◄───────────────────│
     │                   │                    │                    │
     │                   │                    │   Stock Actualizado│
     │                   │                    │───────────────────►│
     │                   │                    │                    │
     │                   │   Venta Registrada │                    │
     │                   │◄────────────────────────────────────────│
     │                   │                    │                    │
     │   Respuesta       │                    │                    │
     │◄──────────────────│                    │                    │
     │                   │                    │                    │
     ▼                   ▼                    ▼                    ▼
```

### Pasos Detallados:

1. **Validación JWT**: El Gateway valida el token JWT del usuario
   - Si es inválido: retorna error 401
   - Si es válido: continúa el proceso

2. **Verificación de Stock**: Se consulta al microservicio de inventario
   - Para cada producto en la venta, se verifica disponibilidad
   - Si no hay stock: se retorna error con detalles
   - Si hay stock: continúa el proceso

3. **Registro de Venta**: Se registra en el microservicio de ventas
   - Se crea el documento de venta en MongoDB
   - Se asocia al usuario autenticado

4. **Actualización de Inventario**: Se actualiza el stock
   - Se descuenta la cantidad vendida de cada producto
   - Transacción atómica en Firebase

---

## Seguridad

### JWT Token

El sistema utiliza JWT (JSON Web Token) para la autenticación:

- **Algoritmo**: HS256
- **Duración**: 24 horas
- **Payload**: `sub` (user_id), `email`, `name`, `exp`

### Headers Requeridos

```http
Authorization: Bearer {token}
Content-Type: application/json
```

### Ejemplo de Token Decodificado

```json
{
    "iss": "http://localhost",
    "sub": 1,
    "email": "juan@example.com",
    "name": "Juan Pérez",
    "iat": 1705312800,
    "exp": 1705399200
}
```

---

## Health Checks

### Gateway
```http
GET /api/health
```
```json
{
    "success": true,
    "service": "api-gateway",
    "timestamp": "2024-01-15T10:30:00Z",
    "services": {
        "inventario": "ok",
        "ventas": "ok"
    }
}
```

### Microservicio Inventario
```http
GET http://localhost:5001/health
```

### Microservicio Ventas
```http
GET http://localhost:5002/health
```

---

## Manejo de Errores

### Códigos de Estado HTTP

| Código | Descripción |
|--------|-------------|
| 200 | OK - Solicitud exitosa |
| 201 | Created - Recurso creado |
| 400 | Bad Request - Datos inválidos |
| 401 | Unauthorized - Token inválido/expirado |
| 404 | Not Found - Recurso no encontrado |
| 500 | Internal Server Error |
| 503 | Service Unavailable - Microservicio no disponible |

### Formato de Error

```json
{
    "success": false,
    "error": "Descripción del error"
}
```

---

## Ejemplos de Uso con cURL

### Registrar Usuario
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@test.com","password":"password123","password_confirmation":"password123"}'
```

### Iniciar Sesión
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"password123"}'
```

### Listar Productos
```bash
curl -X GET http://localhost:8000/api/productos \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Registrar Venta
```bash
curl -X POST http://localhost:8000/api/ventas \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "productos": [
      {"producto_id":"abc123","nombre":"Laptop","cantidad":1,"precio_unitario":1500}
    ],
    "metodo_pago":"efectivo"
  }'
```

---

## Notas de Configuración

### Firebase (Inventario)

1. Crear proyecto en [Firebase Console](https://console.firebase.google.com)
2. Habilitar Firestore Database
3. Ir a Project Settings > Service Accounts
4. Generar nueva clave privada
5. Guardar el archivo JSON como `firebase-credentials.json`

### MongoDB (Ventas)

Asegurar que MongoDB esté corriendo:
```bash
# Linux/Mac
mongod --dbpath /path/to/data

# Windows
net start MongoDB
```

### Variables de Entorno

#### API Gateway (.env)
```
JWT_SECRET=tu_clave_secreta_jwt
INVENTARIO_SERVICE_URL=http://localhost:5001
VENTAS_SERVICE_URL=http://localhost:5002
```

#### Microservicio Ventas (.env)
```
MONGODB_URI=mongodb://localhost:27017/ventas_db
INVENTARIO_SERVICE_URL=http://localhost:5001
PORT=5002
```

---

## Autor

Sistema de Ventas - Arquitectura de Microservicios
Taller 1 de Software
Daniel Eduardo Mejía Suaza
---
