USE aethelit_db;

-- 1. Ubicación
INSERT INTO Departamentos (nombre_Departamento) VALUES
('Francisco Morazán'),
('Cortés');

INSERT INTO Ciudades (id_Departamento, nombre_Ciudad) VALUES
(1, 'Tegucigalpa'),
(2, 'San Pedro Sula');

INSERT INTO Sucursales (id_Ciudad, nombre_Sucursal, direccion, telefono, capacidad_Maxima_Autos, autos_actuales) VALUES
(1, 'Sucursal Centro Tegucigalpa', 'Col. Palmira, Blvd. Morazán', '2232-1100', 25, 0),
(2, 'Sucursal Aeropuerto SPS', 'Blvd. del Sur, San Pedro Sula', '2550-2200', 20, 0);

-- 2. Catálogos de vehículos
INSERT INTO Marcas (nombre_Marca) VALUES
('Toyota'),
('Hyundai'),
('Nissan');

INSERT INTO Modelos (id_Marca, nombre_Modelo, tipo_Carroceria) VALUES
(1, 'Corolla', 'Sedán'),
(1, 'Hilux', 'Pickup'),
(2, 'Tucson', 'SUV'),
(3, 'Sentra', 'Sedán');

INSERT INTO Categorias_Presupuesto (nombre_Gama, descripcion, monto_garantia) VALUES
('Económica', 'Gama de entrada para uso diario', 3000.00),
('Ejecutiva', 'Gama intermedia y SUV', 5000.00),
('Carga / Todo Terreno', 'Pickups y trabajo pesado', 7000.00);

INSERT INTO Categorias_Vehiculo (nombre_Categoria_Vehiculo, descripcion) VALUES
('Urbano', 'Ideal para ciudad, tráfico diario y desplazamientos cortos'),
('Playa', 'Apto para zonas costeras, viajes recreativos y clima cálido'),
('Montaña', 'Recomendado para caminos irregulares, pendientes y zonas rurales'),
('Carretera', 'Cómodo para viajes largos interurbanos y autopistas');

INSERT INTO Tipos_Transmision (nombre_Transmision) VALUES
('Automática'),
('Manual');

INSERT INTO Tipos_Combustible (nombre_Combustible) VALUES
('Gasolina'),
('Diésel');

INSERT INTO Versiones (
	id_Modelo, id_Categoria_Presupuesto, id_Categoria_Vehiculo,
	nombre_Version, anio, id_Transmision, id_Combustible,
	numero_Puertas, capacidad_Pasajeros, tarifa_Diaria
) VALUES
(1, 1, 1, 'LE 1.8', 2023, 1, 1, 4, 5, 1100.00),
(2, 3, 3, 'SR 2.8 4x4', 2024, 2, 2, 4, 5, 1850.00),
(3, 2, 2, 'GLS 2.0', 2023, 1, 1, 5, 5, 1500.00),
(4, 1, 1, 'Sense 2.0', 2022, 1, 1, 4, 5, 950.00);

INSERT INTO Estados_Vehiculo (nombre_Estado) VALUES
('Disponible'),
('Alquilado'),
('En Inspección'),
('Mantenimiento');

-- 3. Seguridad de usuarios y empleados
INSERT INTO Roles (nombre_Rol) VALUES
('Administrador'),
('Gerente'),
('Asesor'),
('Inspector'),
('Cliente');

INSERT INTO Estados_Usuario (nombre_Estado) VALUES
('Activo'),
('Inactivo'),
('Bloqueado');

INSERT INTO Tipos_Empleado (nombre_Tipo_Empleado, descripcion) VALUES
('Gerente de Operaciones', 'Supervisa reportes y rentabilidad'),
('Asesor de Alquiler', 'Gestiona contratos y entregas'),
('Inspector Vehicular', 'Realiza inspecciones de salida y retorno');

INSERT INTO Estados_Empleado (nombre_Estado_Empleado, descripcion) VALUES
('Activo', 'Laborando actualmente'),
('Suspendido', 'Temporalmente inactivo');

-- 4. Clientes, licencias y tarjetas
INSERT INTO Tipos_Cliente (nombre_Tipo, descripcion, porcentaje_Descuento) VALUES
('Particular', 'Cliente individual estándar', 0.00),
('Corporativo', 'Cliente empresarial con convenio', 10.00),
('Frecuente', 'Cliente recurrente', 5.00);

INSERT INTO Estados_Cliente (nombre_Estado, descripcion) VALUES
('Activo', 'Habilitado para alquilar'),
('Restringido', 'Con observaciones o mora');

INSERT INTO Categorias_Licencia (nombre_Categoria, descripcion) VALUES
('Liviana', 'Vehículos livianos particulares'),
('Pesada', 'Vehículos de carga y pesados');

INSERT INTO Bancos_Emisores (nombre_Banco) VALUES
('BAC'),
('Ficohsa'),
('Atlántida');

INSERT INTO Marcas_Tarjeta (nombre_Marca_Tarjeta) VALUES
('Visa'),
('Mastercard');

INSERT INTO Tipos_Tarjeta (nombre_Tipo_Tarjeta, descripcion) VALUES
('Crédito', 'Tarjeta de crédito'),
('Débito', 'Tarjeta de débito');

-- 5. Contratos, pagos, inspecciones y adquisiciones
INSERT INTO Estados_Contrato (nombre_Estado_Contrato, descripcion) VALUES
('Borrador', 'Cotización / contrato pendiente de cobro de depósito de garantía'),
('Activo', 'Contrato vigente con depósito cobrado'),
('Finalizado', 'Vehículo devuelto y facturado'),
('Vencido', 'Pasó la fecha estimada de devolución'),
('Cancelado', 'Contrato anulado');

INSERT INTO Metodos_Pago (nombre_Metodo_Pago, descripcion) VALUES
('Efectivo', 'Pago en caja'),
('Tarjeta', 'Pago con tarjeta de crédito o débito'),
('Transferencia', 'Transferencia bancaria');

INSERT INTO Tipos_Inspeccion (nombre_Tipo_Inspeccion, descripcion) VALUES
('Salida', 'Inspección al entregar el vehículo'),
('Retorno', 'Inspección al recibir el vehículo');

INSERT INTO Tipos_Adquisicion (nombre_Tipo_Adquisicion, descripcion) VALUES
('Compra Directa', 'Compra a concesionario o proveedor'),
('Arrendamiento Financiero', 'Leasing vehicular'),
('Donación', 'Vehículo recibido sin costo o donado a la agencia');