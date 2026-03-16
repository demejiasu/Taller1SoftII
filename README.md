# 🛒 Sistema de Ventas - Arquitectura de Microservicios

Sistema de registro de ventas para una tienda con arquitectura basada en microservicios.

## Componentes

| Componente | Tecnología | Puerto | Base de Datos |
|------------|------------|--------|---------------|
| **API Gateway** | Laravel 12 (PHP) | 8000 | SQLite |
| **Microservicio Inventario** | Flask (Python) | 5001 | Firebase Firestore |
| **Microservicio Ventas** | Express (Node.js) | 5002 | MongoDB |

## Inicio Rápido

### 1. API Gateway (Laravel)e
```bash
cd api-gateway
composer install
php artisan serve
```

### 2. Microservicio Inventario (Flask)
```bash
cd microservicio-inventario
pip install -r requirements.txt
# Configurar firebase-credentials.json
python app.py
```

### 3. Microservicio Ventas (Express)
```bash
cd microservicio-ventas
npm install
npm start
```

## Documentación Completa

Ver [docs/README.md](docs/README.md) para:
- Arquitectura detallada del sistema
- Documentación de endpoints
- Flujo de registro de ventas
- Diagramas del sistema
- Ejemplos de uso

## Autenticación

El sistema utiliza JWT (JSON Web Token) para autenticación:
- Todos los endpoints protegidos requieren header: `Authorization: Bearer {token}`
- Los endpoints de registro y login son públicos

## Estructura

```
Taller1Software/
├── api-gateway/              # API Gateway - Laravel
├── microservicio-inventario/ # Flask + Firebase
├── microservicio-ventas/     # Express + MongoDB
└── docs/                     # Documentación
```

---
*Taller 1 de Software - Arquitectura de Microservicios*