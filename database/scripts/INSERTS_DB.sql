USE aethelit_db;

-- 1. Usuarios de Empleados (IDs 1 al 8)
-- Las contraseñas se guardan con hash (werkzeug, pbkdf2:sha256).
-- Contraseña de todos los usuarios de prueba: Demo1234
INSERT INTO Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario) VALUES
(1, 'admin@rentacar.hn', 'pbkdf2:sha256:1000000$HEW9DmPUjskcGDh0$2e4a14ea7328535d4454d010d74fe009868f4dff156aab0d8ec5dbab83c6ff6b', 1),
(2, 'gerencia@rentacar.hn', 'pbkdf2:sha256:1000000$q21B3NLAUFGok2w3$efc032968715ca57700167511ed66a0b5c7001995f899a02284b5b250935bcff', 1),
(3, 'asesor1@rentacar.hn', 'pbkdf2:sha256:1000000$XogBY41oSKz36t07$1f853f1159613f2fcc99df3e5823d0427d06b9c19a9e83dc03d45e6106141525', 1),
(4, 'inspector1@rentacar.hn', 'pbkdf2:sha256:1000000$baRiuuHsZddpwKPu$86b480de5fba21f20be7b54df139ba35bdc7a95e2f68ac581b49a4540eacdfa4', 1),
(4, 'inspector2@rentacar.hn', 'pbkdf2:sha256:1000000$qdfEPvUOx9zzjofv$55a7ef7ca80242a0b768c6f48491fe62c51b46b04ec3d45f57c33bf68aaeb619', 1),
(4, 'inspector3@rentacar.hn', 'pbkdf2:sha256:1000000$crILZYHzpRSWYCnK$1057998478b5d92cf46b4964354dcc689a6b7e6a643e9c098078d7c77260fc95', 1),
(3, 'asesor2@rentacar.hn', 'pbkdf2:sha256:1000000$ASGfXiAo06MBveNt$64d383a41dcba4d1a2265805954b3a91a48ec26f734ca073360903d2e61c1fe3', 1),
(1, 'admin2@rentacar.hn', 'pbkdf2:sha256:1000000$Rr40jcUm8fxDUkd6$17a0e2223155f96edc8763f226e967645ac0b7235a0584657f09214d5208e139', 2);

-- 1b. Usuarios de Clientes (id_Rol = 5) vinculados a los correos de prueba
INSERT INTO Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario) VALUES
(5, 'jose.martinez@correo.hn', 'pbkdf2:sha256:1000000$IKEIPjzXfDBMPwhD$10aca7b8568909c6e6aab9d5298430a30bc0992e17bbd44a5559665e0f5e9e22', 1),
(5, 'andrea.herrera@empresa.hn', 'pbkdf2:sha256:1000000$PwVgD8OBJwSOn9WC$eb9774fbce14c3e738a1d36931c7e121c78c362b6179176b24bb536e67869aeb', 1),
(5, 'kevin.alvarado@correo.hn', 'pbkdf2:sha256:1000000$Hf1g5RCnPmR5sAYK$b6d27549ae29d0c67c6489a226cdea878e5832f2e00b074039e6fce9e31b0a1f', 1),
(5, 'marcela.gomez@correo.hn', 'pbkdf2:sha256:1000000$B4eOqt931dPHDtCP$b4d4cae85bf7460f61bf56114e00d112027d5bab3465d5cea0330ad353e34b7e', 1),
(5, 'roberto.aguilar@empresa.hn', 'pbkdf2:sha256:1000000$l8y4xBp2vOwAVhOQ$c0866325ef47282d1f9e0afd0b62a5fadb6f1fb31cb14bd1e254ba114f3e7824', 1),
(5, 'gabriela.canales@correo.hn', 'pbkdf2:sha256:1000000$zLyQOE26gxcN23hK$8af1dc1cbd7d3be0a6961e1f1ad5fb22b477b538903125d1d484d99091c81dbf', 2);

-- 2. Empleados (vinculados a su id_Usuario por correo_Acceso)
INSERT INTO Empleados (
	id_Usuario, id_Sucursal, id_Tipo_Empleado, id_Estado_Empleado,
	rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
	genero, telefono, correo
) VALUES
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'admin@rentacar.hn' LIMIT 1), 1, 1, 1, '08011990001011', 'Carlos', 'Alberto', 'Mejía', 'Flores', 'M', '9911-2233', 'admin@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'gerencia@rentacar.hn' LIMIT 1), 1, 1, 1, '08011992002022', 'Sofía', 'Elena', 'Pineda', 'Castro', 'F', '9922-3344', 'gerencia@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'asesor1@rentacar.hn' LIMIT 1), 1, 2, 1, '08011998003033', 'Daniel', NULL, 'Ramos', 'Lagos', 'M', '9933-4455', 'asesor1@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'inspector1@rentacar.hn' LIMIT 1), 2, 3, 1, '05011995004044', 'Valeria', 'María', 'Díaz', 'Cruz', 'F', '9944-5566', 'inspector1@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'inspector2@rentacar.hn' LIMIT 1), 1, 3, 1, '08011996005088', 'Mateo', 'José', 'Castillo', 'Paz', 'M', '9955-6677', 'inspector2@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'inspector3@rentacar.hn' LIMIT 1), 2, 3, 1, '05011997006099', 'Lucía', 'Isabel', 'Mendoza', 'Reyes', 'F', '9966-7788', 'inspector3@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'asesor2@rentacar.hn' LIMIT 1), 2, 2, 1, '08011993007111', 'Diego', 'Andrés', 'Turcios', 'Valladares', 'M', '9977-8899', 'asesor2@rentacar.hn'),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'admin2@rentacar.hn' LIMIT 1), 1, 1, 2, '08011989008222', 'Fernanda', 'Sofía', 'Licona', 'Ortega', 'F', '9988-9900', 'admin2@rentacar.hn');

-- 3. Vehículos
INSERT INTO Vehiculos (
	id_Version, id_Sucursal_Actual, id_Estado,
	vin, placa, numero_Motor, color,
	kilometraje_Actual, nivel_Combustible_Actual, tarifa_Personalizada, imagen_Url
) VALUES
(1, 1, 1, 'VINCOROLLA20230001', 'HAA1021', 'MOT-COR-1001', 'Blanco Perla', 24500.00, 100.00, NULL, 'https://images.unsplash.com/photo-1744804166135-ee25510e4a51?q=80&w=1032&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(2, 1, 1, 'VINHILUX20240002', 'HBB4092', 'MOT-HIL-2002', 'Gris Plata', 15200.00, 75.00, 1950.00, 'https://images.unsplash.com/photo-1559416523-140ddc3d238c?q=80&w=851&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(3, 2, 1, 'VINTUCSON20230003', 'HCC7783', 'MOT-TUC-3003', 'Negro', 18900.00, 100.00, NULL, 'https://images.unsplash.com/photo-1575090536203-2a6193126514?q=80&w=871&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(4, 1, 3, 'VINSENTRA20220004', 'HDD3154', 'MOT-SEN-4004', 'Azul Marino', 31000.00, 50.00, NULL, 'https://images.unsplash.com/photo-1611312752514-9439fdba223d?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(1, 2, 1, 'VINCOROLLA20230005', 'HEE5510', 'MOT-COR-1005', 'Rojo Metálico', 12300.00, 100.00, 1150.00, null),
(2, 2, 1, 'VINHILUX20240006', 'HFF6620', 'MOT-HIL-2006', 'Blanco', 8400.00, 100.00, NULL, 'https://images.unsplash.com/photo-1758393605683-e28bb39d8917?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(3, 1, 4, 'VINTUCSON20230007', 'HGG7730', 'MOT-TUC-3007', 'Plateado', 42100.00, 25.00, NULL, 'https://images.unsplash.com/photo-1646029642262-022158ff5794?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D'),
(4, 2, 2, 'VINSENTRA20220008', 'HHH8840', 'MOT-SEN-4008', 'Gris Oscuro', 27600.00, 80.00, NULL, 'https://images.unsplash.com/photo-1581540222194-0def2dda95b8?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D');

-- 4. Clientes vinculados a su id_Usuario correspondiente (usando subconsulta por correo_Acceso)
INSERT INTO Clientes (
	id_Usuario, id_Tipo_Cliente, id_Estado_Cliente,
	rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
	genero, telefono, correo, es_Exonerado, codigo_Constancia_Exonerado, codigo_Registro_SAG
) VALUES
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'jose.martinez@correo.hn' LIMIT 1), 1, 1, '08011999005055', 'José', 'Luis', 'Martínez', 'Zelaya', 'M', '9810-1122', 'jose.martinez@correo.hn', 0, NULL, NULL),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'andrea.herrera@empresa.hn' LIMIT 1), 2, 1, '08011988006066', 'Andrea', 'Paola', 'Herrera', 'Núñez', 'F', '9820-2233', 'andrea.herrera@empresa.hn', 0, NULL, NULL),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'kevin.alvarado@correo.hn' LIMIT 1), 3, 1, '05011994007077', 'Kevin', NULL, 'Alvarado', 'Bonilla', 'M', '9830-3344', 'kevin.alvarado@correo.hn', 0, NULL, NULL),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'marcela.gomez@correo.hn' LIMIT 1), 1, 1, '08011991008088', 'Marcela', 'Beatriz', 'Gómez', 'Suazo', 'F', '9840-4455', 'marcela.gomez@correo.hn', 0, NULL, NULL),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'roberto.aguilar@empresa.hn' LIMIT 1), 2, 1, '05011987009099', 'Roberto', 'Carlos', 'Aguilar', 'Midence', 'M', '9850-5566', 'roberto.aguilar@empresa.hn', 0, NULL, NULL),
((SELECT id_Usuario FROM Usuarios WHERE correo_Acceso = 'gabriela.canales@correo.hn' LIMIT 1), 3, 2, '08011996010100', 'Gabriela', 'Nicole', 'Canales', 'Funes', 'F', '9860-6677', 'gabriela.canales@correo.hn', 0, NULL, NULL);

-- 5. Licencias y Tarjetas
INSERT INTO Licencias (id_Cliente, numero_Licencia, fecha_Vencimiento) VALUES
(1, 'LIC-0801-2028-001', '2028-10-15'),
(2, 'LIC-0801-2029-002', '2029-05-20'),
(3, 'LIC-0501-2027-003', '2027-08-30'),
(4, 'LIC-0801-2028-004', '2028-12-01'),
(5, 'LIC-0501-2030-005', '2030-03-18'),
(6, 'LIC-0801-2027-006', '2027-07-12');

INSERT INTO Detalles_Licencia (id_Licencia, id_Categoria_Licencia) VALUES
(1, 1),
(2, 1),
(2, 2),
(3, 1),
(4, 1),
(5, 1),
(5, 2),
(6, 1);

INSERT INTO Tarjetas_Cliente (
	id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta,
	token_Pasarela, ultimos_Digitos, es_Principal
) VALUES
(1, 1, 1, 1, 'tok_demo_visa_001', '4521', 1),
(2, 2, 2, 1, 'tok_demo_mc_002', '8890', 1),
(3, 3, 1, 2, 'tok_demo_deb_003', '1204', 1),
(4, 1, 2, 1, 'tok_demo_mc_004', '7319', 1),
(5, 2, 1, 1, 'tok_demo_visa_005', '6042', 1),
(6, 3, 2, 2, 'tok_demo_deb_006', '9915', 1);

-- 6. Contratos
INSERT INTO Contratos (
	id_Empleado, id_Cliente, id_Tarjeta, id_Vehiculo,
	id_Sucursal_Salida, id_Sucursal_Devolucion_Prevista, id_Sucursal_Devolucion_Real,
	fecha_Inicio, fecha_Fin_Estimada, fecha_Devolucion_Real,
	kilometraje_Salida, kilometraje_Llegada,
	monto_Subtotal, deposito_garantia, id_Estado_Contrato
) VALUES
(3, 1, 1, 1, 1, 1, 1, '2026-11-05 08:00:00', '2026-11-08 17:00:00', '2026-11-08 16:30:00', 24000.00, 24500.00, 3300.00, 3000.00, 3),
(3, 2, 2, 2, 1, 1, NULL, '2026-11-22 09:00:00', '2026-11-28 17:00:00', NULL, 14900.00, NULL, 11700.00, 7000.00, 1),
(3, 3, 3, 4, 1, 1, NULL, '2026-11-10 08:30:00', '2026-11-14 17:00:00', NULL, 30500.00, NULL, 3800.00, 3000.00, 4),
(7, 4, 4, 5, 2, 2, 2, '2026-11-01 09:00:00', '2026-11-04 17:00:00', '2026-11-04 16:15:00', 11900.00, 12300.00, 3450.00, 3000.00, 3),
(7, 5, 5, 8, 2, 2, NULL, '2026-11-25 10:00:00', '2026-12-01 17:00:00', NULL, 27400.00, NULL, 5700.00, 3000.00, 2),
(3, 6, 6, 3, 1, 2, NULL, '2026-11-12 08:00:00', '2026-11-15 17:00:00', NULL, 18900.00, NULL, 4500.00, 5000.00, 5);

-- 7. Facturas, Detalles y Pagos (solo contratos finalizados #1 y #4 tienen factura SAR)
INSERT INTO Facturas (
	id_Empleado, id_Contrato, cai, numero_Factura,
	rango_Autorizado, fecha_Limite_Emision,
	subtotal_Gravado, subtotal_Exento, subtotal_Exonerado,
	porcentaje_Descuento_Aplicado, monto_Descuento, isv, total_Pagar,
	total_En_Letras, estado_Factura
) VALUES
(3, 1, 'CAI-DEMO-0001-2026', '000-001-01-00000001',
 '000-001-01-00000001 al 000-001-01-00000500', '2026-12-31',
 3300.00, 500.00, 0.00, 0.00, 0.00, 495.00, 4295.00,
 'CUATRO MIL DOSCIENTOS NOVENTA Y CINCO LEMPIRAS CON 00/100', 1),
(7, 4, 'CAI-DEMO-0001-2026', '000-001-01-00000002',
 '000-001-01-00000001 al 000-001-01-00000500', '2026-12-31',
 3450.00, 0.00, 0.00, 0.00, 0.00, 517.50, 3967.50,
 'TRES MIL NOVECIENTOS SESENTA Y SIETE LEMPIRAS CON 50/100', 1);

INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal) VALUES
(1, 'Alquiler diario Toyota Corolla LE (3 días)', 3, 1100.00, 3300.00),
(1, 'Multas (Devolución con daños menores)', 1, 500.00, 500.00),
(2, 'Alquiler diario Toyota Corolla LE (3 días)', 3, 1150.00, 3450.00);

INSERT INTO Pagos (id_Factura, id_Tarjeta, id_Metodo_Pago, monto_Pagado, referencia_Transaccion) VALUES
(1, 1, 2, 4295.00, 'TXN-DEMO-9001'),
(2, 4, 3, 3967.50, 'TRF-DEMO-9004');

-- 8. Inspecciones
INSERT INTO Inspecciones (
	id_Contrato, id_Empleado, id_Tipo_Inspeccion,
	kilometraje, nivel_Combustible, observaciones
) VALUES
(1, 4, 1, 24000.00, 100.00, 'Entrega sin rayones ni testigos encendidos'),
(1, 4, 2, 24500.00, 100.00, 'Devuelto en buen estado general'),
(2, 5, 1, 14900.00, 100.00, 'Salida verificada con llanta de repuesto y herramientas'),
(4, 6, 1, 11900.00, 100.00, 'Revisión previa en sucursal aeropuerto sin novedades'),
(4, 6, 2, 12300.00, 95.00, 'Retorno con leve variación de combustible'),
(5, 5, 1, 27400.00, 100.00, 'Salida registrada por inspector en turno');