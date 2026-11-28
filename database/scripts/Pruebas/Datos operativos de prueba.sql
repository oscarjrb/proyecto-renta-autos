USE aethelit_db;

-- 1. Usuarios y Empleados
INSERT INTO Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario) VALUES
(1, 'admin@rentacar.hn', 'hash_demo_admin_01', 1),
(2, 'gerencia@rentacar.hn', 'hash_demo_gerente_02', 1),
(3, 'asesor1@rentacar.hn', 'hash_demo_asesor_03', 1),
(4, 'inspector1@rentacar.hn', 'hash_demo_inspector_04', 1);

INSERT INTO Empleados (
	id_Usuario, id_Sucursal, id_Tipo_Empleado, id_Estado_Empleado,
	rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
	genero, telefono, correo
) VALUES
(1, 1, 1, 1, '08011990001011', 'Carlos', 'Alberto', 'Mejía', 'Flores', 'M', '9911-2233', 'admin@rentacar.hn'),
(2, 1, 1, 1, '08011992002022', 'Sofía', 'Elena', 'Pineda', 'Castro', 'F', '9922-3344', 'gerencia@rentacar.hn'),
(3, 1, 2, 1, '08011998003033', 'Daniel', NULL, 'Ramos', 'Lagos', 'M', '9933-4455', 'asesor1@rentacar.hn'),
(4, 2, 3, 1, '05011995004044', 'Valeria', 'María', 'Díaz', 'Cruz', 'F', '9944-5566', 'inspector1@rentacar.hn');

-- 2. Vehículos (en distintas categorías de entorno y estados)
INSERT INTO Vehiculos (
	id_Version, id_Sucursal_Actual, id_Estado,
	vin, placa, numero_Motor, color,
	kilometraje_Actual, nivel_Combustible_Actual, tarifa_Personalizada
) VALUES
(1, 1, 1, 'VINCOROLLA20230001', 'HAA1021', 'MOT-COR-1001', 'Blanco Perla', 24500.00, 100.00, NULL),
(2, 1, 2, 'VINHILUX20240002', 'HBB4092', 'MOT-HIL-2002', 'Gris Plata', 15200.00, 75.00, 1950.00),
(3, 2, 1, 'VINTUCSON20230003', 'HCC7783', 'MOT-TUC-3003', 'Negro', 18900.00, 100.00, NULL),
(4, 1, 3, 'VINSENTRA20220004', 'HDD3154', 'MOT-SEN-4004', 'Azul Marino', 31000.00, 50.00, NULL);

-- 3. Clientes, Licencias y Tarjetas
INSERT INTO Clientes (
	id_Usuario, id_Tipo_Cliente, id_Estado_Cliente,
	rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
	genero, telefono, correo, es_Exonerado, codigo_Constancia_Exonerado, codigo_Registro_SAG
) VALUES
(NULL, 1, 1, '08011999005055', 'José', 'Luis', 'Martínez', 'Zelaya', 'M', '9810-1122', 'jose.martinez@correo.hn', 0, NULL, NULL),
(NULL, 2, 1, '08011988006066', 'Andrea', 'Paola', 'Herrera', 'Núñez', 'F', '9820-2233', 'andrea.herrera@empresa.hn', 0, NULL, NULL),
(NULL, 3, 1, '05011994007077', 'Kevin', NULL, 'Alvarado', 'Bonilla', 'M', '9830-3344', 'kevin.alvarado@correo.hn', 0, NULL, NULL);

INSERT INTO Licencias (id_Cliente, numero_Licencia, fecha_Vencimiento) VALUES
(1, 'LIC-0801-2028-001', '2028-10-15'),
(2, 'LIC-0801-2029-002', '2029-05-20'),
(3, 'LIC-0501-2027-003', '2027-08-30');

INSERT INTO Detalles_Licencia (id_Licencia, id_Categoria_Licencia) VALUES
(1, 1),
(2, 1),
(2, 2),
(3, 1);

INSERT INTO Tarjetas_Cliente (
	id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta,
	token_Pasarela, ultimos_Digitos, es_Principal
) VALUES
(1, 1, 1, 1, 'tok_demo_visa_001', '4521', 1),
(2, 2, 2, 1, 'tok_demo_mc_002', '8890', 1),
(3, 3, 1, 2, 'tok_demo_deb_003', '1204', 1);

-- 4. Contratos (uno finalizado, uno activo, uno vencido para probar reportes)
INSERT INTO Contratos (
	id_Empleado, id_Cliente, id_Tarjeta, id_Vehiculo,
	id_Sucursal_Salida, id_Sucursal_Devolucion_Prevista, id_Sucursal_Devolucion_Real,
	fecha_Inicio, fecha_Fin_Estimada, fecha_Devolucion_Real,
	kilometraje_Salida, kilometraje_Llegada,
	monto_Subtotal, deposito_garantia, id_Estado_Contrato
) VALUES
(3, 1, 1, 1, 1, 1, 1, '2026-11-05 08:00:00', '2026-11-08 17:00:00', '2026-11-08 16:30:00', 24000.00, 24500.00, 3300.00, 3000.00, 2),
(3, 2, 2, 2, 1, 1, NULL, '2026-11-22 09:00:00', '2026-11-28 17:00:00', NULL, 14900.00, NULL, 11700.00, 7000.00, 1),
(3, 3, 3, 4, 1, 1, NULL, '2026-11-10 08:30:00', '2026-11-14 17:00:00', NULL, 30500.00, NULL, 3800.00, 3000.00, 3);

-- 5. Facturas, Detalles y Pagos (incluyendo un pago de penalización de prueba)
INSERT INTO Facturas (
	id_Empleado, id_Contrato, cai, numero_Factura,
	rango_Autorizado, fecha_Limite_Emision,
	subtotal_Gravado, subtotal_Exento, subtotal_Exonerado,
	porcentaje_Descuento_Aplicado, monto_Descuento, isv, total_Pagar,
	total_En_Letras, estado_Factura
) VALUES
(3, 1, 'CAI-DEMO-0001-2026', '000-001-01-00000001',
 '000-001-01-00000001 al 000-001-01-00000500', '2026-12-31',
 3300.00, 0.00, 0.00, 0.00, 0.00, 495.00, 3795.00,
 'Tres mil setecientos noventa y cinco lempiras exactos', 1),
(3, 2, 'CAI-DEMO-0001-2026', '000-001-01-00000002',
 '000-001-01-00000001 al 000-001-01-00000500', '2026-12-31',
 11700.00, 0.00, 0.00, 10.00, 1170.00, 1579.50, 12109.50,
 'Doce mil ciento nueve lempiras con 50/100', 1);

INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal) VALUES
(1, 'Alquiler diario Toyota Corolla LE (3 días)', 3, 1100.00, 3300.00),
(2, 'Alquiler diario Toyota Hilux SR 4x4 (6 días)', 6, 1950.00, 11700.00);

INSERT INTO Pagos (id_Factura, id_Tarjeta, id_Metodo_Pago, monto_Pagado, referencia_Transaccion) VALUES
(1, 1, 2, 3795.00, 'TXN-DEMO-9001'),
(2, 2, 2, 12109.50, 'TXN-DEMO-9002'),
(1, 1, 1, 500.00, 'PENALIZACION-DEMO-9003');

-- 6. Inspecciones (salida y retorno)
INSERT INTO Inspecciones (
	id_Contrato, id_Empleado, id_Tipo_Inspeccion,
	kilometraje, nivel_Combustible, observaciones
) VALUES
(1, 4, 1, 24000.00, 100.00, 'Entrega sin rayones ni testigos encendidos'),
(1, 4, 2, 24500.00, 100.00, 'Devuelto en buen estado general'),
(2, 4, 1, 14900.00, 100.00, 'Salida verificada con llanta de repuesto y herramientas');