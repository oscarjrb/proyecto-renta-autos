# proyecto-renta-autos

Sistema de renta de autos (Aethelit) para el proyecto de Bases de Datos I.
Hecho con Flask (Python) y MySQL.

## Cómo levantarlo

1. Crear la base de datos ejecutando los scripts de `database/scripts/` **en este orden**:
   1. `aethelit base de datos.sql` (crea la base y las tablas)
   2. `CATALOGOS.sql` (departamentos, marcas, roles, estados, etc.)
   3. `INSERTS_DB.sql` (usuarios, empleados, clientes, vehículos y contratos de prueba)
   4. `VISTAS.sql` (vistas `vw_vehiculos_catalogo` y `vw_ingresos_contrato`)
2. Copiar `.env.example` como `.env` y poner los datos de conexión de su MySQL.
3. Crear el entorno virtual e instalar dependencias:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Ejecutar: `flask --app app run` y abrir http://127.0.0.1:5000

La documentación de la API (Swagger) queda en http://127.0.0.1:5000/apidoc/swagger

## Usuarios de prueba

Todos usan la contraseña **Demo1234** (en la base se guarda solo el hash).

| Correo | Rol |
|---|---|
| admin@rentacar.hn | Administrador |
| gerencia@rentacar.hn | Gerente |
| asesor1@rentacar.hn | Asesor |
| inspector1@rentacar.hn | Inspector |
| jose.martinez@correo.hn | Cliente |
| admin2@rentacar.hn, gabriela.canales@correo.hn | Usuarios inactivos (no pueden entrar) |

## Estructura

```
app/
  __init__.py          crea la app y registra los módulos
  core/                configuración, conexión a MySQL, sesión/roles y funciones de dinero
  templates/           barra de navegación compartida
  static/css/          estilos de la barra compartida
  features/
    modulo1/  acceso (login, registro, cerrar sesión)
    modulo2/  flota (catálogo público y administración de vehículos)
    modulo3/  clientes
    modulo4/  cotizaciones y contratos
    modulo5/  inspecciones
    modulo6/  facturación (depósito de garantía y factura SAR)
    modulo7/  reportes
database/
  scripts/      scripts SQL
  diccionario/  diccionario de datos
```

Cada módulo tiene `router.py` (rutas), `service.py` (consultas SQL), `schemas.py` (validación de datos),
`templates/` (HTML) y `static/` (CSS y JS).

## Permisos por rol

| Módulo | Admin | Gerente | Asesor | Inspector | Cliente |
|---|---|---|---|---|---|
| Catálogo | sí | sí | sí | sí | sí (también sin sesión) |
| Administración de flota | sí | sí | no | no | no |
| Clientes | sí | sí | sí | no | no |
| Cotizaciones | sí | sí | sí | sí | solo las suyas |
| Inspecciones | sí (editar/eliminar) | sí | sí | sí | no |
| Facturación | sí | sí | sí | sí | ver las suyas y pagar el depósito |
| Reportes | sí | sí | sí | sí | no |

## Estilos del catálogo (Tailwind)

`catalogo.css` ya está compilado, no hace falta Node para correr el proyecto.
Solo si cambian clases de Tailwind en el módulo 2: `npm install` y luego `npm run build`.
