USE rentaCar;

insert into Departamentos (nombre_Departamento) values
('Francisco Morazán'),
('Cortés'),
('Atlántida'),
('Comayagua'),
('Choluteca');

insert into Marcas (nombre_Marca) values
('Toyota'),
('Hyundai'),
('Kia'),
('Nissan'),
('Ford');

insert into Categorias_Presupuesto (nombre_Gama, descripcion, monto_garantia) values
('Económica', 'Vehículos compactos de bajo consumo para uso diario', 3000.00),
('Intermedia', 'Sedanes y SUV ligeros con mayor confort y espacio', 5000.00),
('Ejecutiva', 'Vehículos de gama alta y mayor equipamiento', 8000.00),
('Todoterreno', 'Unidades 4x4 preparadas para rutas exigentes', 7000.00),
('Comercial', 'Vehículos utilitarios para carga o transporte grupal', 6000.00);

insert into Categorias_Terreno (nombre_Terreno, descripcion) values
('Pavimento', 'Apto para calles pavimentadas y carreteras urbanas'),
('Mixto', 'Apto para ciudad y caminos de terracería en buen estado'),
('Off-Road', 'Apto para terrenos irregulares, pendientes y zonas rurales');

insert into Tipos_Transmision (nombre_Transmision) values
('Manual'),
('Automática'),
('CVT');

insert into Tipos_Combustible (nombre_Combustible) values
('Gasolina'),
('Diésel'),
('Híbrido'),
('Eléctrico');

insert into Estados_Vehiculo (nombre_Estado) values
('Disponible'),
('En Renta'),
('Mantenimiento'),
('Reservado'),
('Inactivo');

insert into Roles (nombre_Rol) values
('Super Admin'),
('Admin'),
('Empleado'),
('Cliente');

insert into Estados_Usuario (nombre_Estado) values
('Activo'),
('Inactivo'),
('Bloqueado'),
('Pendiente');

insert into Tipos_Empleado (nombre_Tipo_Empleado, descripcion) values
('Administrador', 'Gestión general de operaciones y personal'),
('Agente de Renta', 'Atención al cliente, contratos y entrega de unidades'),
('Inspector', 'Revisión física y registro de condiciones del vehículo'),
('Contador', 'Control de facturación, pagos y registros fiscales');

insert into Estados_Empleado (nombre_Estado_Empleado, descripcion) values
('Activo', 'Empleado laborando con normalidad'),
('Vacaciones', 'Ausente por período vacacional'),
('Suspendido', 'Temporalmente inhabilitado de funciones'),
('Inactivo', 'Baja laboral o contrato finalizado');

insert into Tipos_Adquisicion (nombre_Tipo_Adquisicion, descripcion) values
('Compra Directa', 'Adquisición de contado o crédito a concesionario o proveedor'),
('Arrendamiento Financiero', 'Incorporación de flota mediante leasing'),
('Subasta', 'Compra de unidades en subasta autorizada');

insert into Proveedores (nombre_Proveedor, rtn_Proveedor, telefono, correo, direccion) values
('Corporación Flores Automotriz', '08019001123456', '+504 2235-1020', 'ventas@floresauto.hn', 'Bulevar Suyapa, Tegucigalpa'),
('Grupo Q Honduras', '05019002654321', '+504 2550-4410', 'flotas@grupoqhonduras.hn', 'Bulevar del Norte, San Pedro Sula'),
('Importadora del Valle', '08019003987654', '+504 2232-7788', 'contacto@importadoravalle.hn', 'Colonia Palmira, Tegucigalpa'),
('Auto Repuestos y Flotas del Norte', '05019004112233', '+504 2552-8899', 'administracion@flotasnorte.hn', 'Barrio Los Andes, San Pedro Sula'),
('Centro Automotriz Atlántida', '01019005556677', '+504 2443-2211', 'ventas@autoceiba.hn', 'Avenida San Isidro, La Ceiba');

insert into Tipos_Cliente (nombre_Tipo, descripcion, porcentaje_Descuento) values
('Particular', 'Cliente individual sin convenio corporativo', 0.00),
('Corporativo', 'Empresa con convenio o volumen recurrente de renta', 10.00),
('Frecuente', 'Cliente habitual con historial de alquileres', 5.00),
('Diplomático / Exonerado', 'Entidad o persona con exoneración fiscal vigente', 0.00);

insert into Estados_Cliente (nombre_Estado, descripcion) values
('Activo', 'Habilitado para realizar contratos de renta'),
('Suspendido', 'Restringido temporalmente por incidencia o revisión'),
('Lista Negra', 'Inhabilitado por incumplimiento grave o daños'),
('Inactivo', 'Sin actividad reciente');

insert into Categorias_Licencia (nombre_Categoria, descripcion) values
('Liviana Particular', 'Autoriza conducción de automóviles y camionetas livianas'),
('Liviana Comercial', 'Autoriza vehículos livianos para transporte o carga ligera'),
('Pesada', 'Autoriza vehículos de mayor tonelaje o capacidad');

insert into Bancos_Emisores (nombre_Banco) values
('Banco Atlántida'),
('BAC Credomatic'),
('Ficohsa'),
('Banco de Occidente'),
('Banpaís');

insert into Marcas_Tarjeta (nombre_Marca_Tarjeta) values
('Visa'),
('Mastercard'),
('American Express');

insert into Tipos_Tarjeta (nombre_Tipo_Tarjeta, descripcion) values
('Crédito', 'Tarjeta con línea de crédito rotativa'),
('Débito', 'Tarjeta vinculada directamente a cuenta de ahorros o cheques');

insert into Estados_Contrato (nombre_Estado_Contrato, descripcion) values
('Borrador', 'Contrato en preparación antes de la entrega'),
('Activo', 'Vehículo entregado y contrato en curso'),
('Finalizado', 'Vehículo devuelto y contrato cerrado'),
('Cancelado', 'Contrato anulado antes de iniciar'),
('Vencido', 'Plazo estimado superado sin devolución registrada');

insert into Servicios_Adicionales (nombre_Servicio_Adicional, descripcion, costo_Diario, estado_Servicio_Adicional) values
('Seguro Cobertura Total', 'Cobertura ampliada contra daños y colisión', 450.00, 1),
('GPS Rastreo', 'Dispositivo de localización satelital en tiempo real', 180.00, 1),
('Silla para Bebé', 'Asiento de seguridad infantil homologado', 120.00, 1),
('Conductor Adicional', 'Registro de un segundo conductor autorizado', 200.00, 1),
('Wi-Fi Portátil', 'Router móvil con datos para viaje', 150.00, 1);

insert into Metodos_Pago (nombre_Metodo_Pago, descripcion) values
('Efectivo', 'Pago en moneda local en caja'),
('Tarjeta de Crédito', 'Cargo procesado mediante pasarela o POS con tarjeta de crédito'),
('Tarjeta de Débito', 'Cargo procesado mediante pasarela o POS con tarjeta de débito'),
('Transferencia Bancaria', 'Transferencia interbancaria o ACH verificada');

insert into Tipos_Inspeccion (nombre_Tipo_Inspeccion, descripcion) values
('Entrega', 'Inspección inicial al entregar el vehículo al cliente'),
('Devolución', 'Inspección final al recibir el vehículo al concluir la renta');

insert into Ciudades (id_Departamento, nombre_Ciudad) values
(1, 'Tegucigalpa'),
(2, 'San Pedro Sula'),
(2, 'Choloma'),
(3, 'La Ceiba'),
(4, 'Comayagua');

insert into Sucursales (id_Ciudad, nombre_Sucursal, direccion, telefono, capacidad_Maxima_Autos, autos_actuales) values
(1, 'Sucursal Morazán', 'Bulevar Morazán, Frente a Centro Comercial, Tegucigalpa', '+504 2221-3344', 35, 3),
(2, 'Sucursal Aeropuerto SPS', 'Carretera al Aeropuerto Ramón Villeda Morales, San Pedro Sula', '+504 2557-9010', 40, 1),
(3, 'Sucursal Choloma', 'Bulevar del Norte Km 18, Choloma', '+504 2669-1122', 20, 0),
(4, 'Sucursal La Ceiba', 'Bulevar 15 de Septiembre, La Ceiba', '+504 2440-5566', 25, 1),
(5, 'Sucursal Comayagua', 'Salida hacia Tegucigalpa, Barrio Torondón, Comayagua', '+504 2772-4433', 20, 0);

insert into Modelos (id_Marca, nombre_Modelo, tipo_Carroceria) values
(1, 'Yaris', 'Sedán'),
(1, 'Hilux', 'Pickup'),
(2, 'Tucson', 'SUV'),
(3, 'Rio', 'Sedán'),
(5, 'Ranger', 'Pickup');

insert into Versiones (id_Modelo, id_Categoria_Presupuesto, id_Categoria_Terreno, nombre_Version, anio, id_Transmision, id_Combustible, numero_Puertas, capacidad_Pasajeros, tarifa_Diaria) values
(1, 1, 1, 'XLE', 2024, 2, 1, 4, 5, 1150.00),
(2, 4, 3, 'SR 4x4', 2025, 1, 2, 4, 5, 2200.00),
(3, 2, 2, 'GLS', 2024, 2, 1, 5, 5, 1650.00),
(4, 1, 1, 'LX', 2023, 1, 1, 4, 5, 1050.00),
(5, 4, 3, 'XLT 4x4', 2025, 2, 2, 4, 5, 2100.00);

insert into Vehiculos (id_Version, id_Sucursal_Actual, id_Estado, vin, placa, numero_Motor, color, kilometraje_Actual, nivel_Combustible_Actual, tarifa_Personalizada) values
(1, 1, 1, '3TMCZ5AN1RM100001', 'HAA1021', 'MOT-YAR-2024-01', 'Blanco Perla', 14250.00, 100.00, null),
(2, 1, 1, '8AJHA3CD5R1200002', 'HAB4490', 'MOT-HIL-2025-02', 'Gris Metálico', 8400.00, 100.00, 2350.00),
(3, 1, 2, 'KM8J33A46RU300003', 'HAC7712', 'MOT-TUC-2024-03', 'Negro', 19800.00, 75.00, null),
(4, 2, 1, '3KPA24AD5PE400004', 'HBA3098', 'MOT-RIO-2023-04', 'Plata', 26500.00, 100.00, null),
(5, 4, 3, '1FTER4FH8RL500005', 'HCA8821', 'MOT-RAN-2025-05', 'Azul Oscuro', 11200.00, 50.00, null);

insert into Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario) values
(1, 'superadmin@aethelit.hn', '$2b$12$9x8c7v6b5n4m3l2k1j0h9g8f7d6s5a4p3o2i1u0y9t8r7e6w5q4z', 1),
(2, 'admin.morazan@aethelit.hn', '$2b$12$1a2s3d4f5g6h7j8k9l0z1x2c3v4b5n6m7q8w9e0r1t2y3u4i5o6p', 1),
(3, 'agente.renta1@aethelit.hn', '$2b$12$7p6o5i4u3y2t1r0e9w8q7z6x5c4v3b2n1m0l9k8j7h6g5f4d3s2a1', 1),
(3, 'inspector1@aethelit.hn', '$2b$12$2w3e4r5t6y7u8i9o0p1l2k3j4h5g6f7d8s9a0z1x2c3v4b5n6m7q8', 1),
(4, 'carlos.mendoza@correo.hn', '$2b$12$5t6y7u8i9o0p9o8i7u6y5t4r3e2w1q2w3e4r5t6y7u8i9o0p1a2s3', 1);

insert into Empleados (id_Usuario, id_Sucursal, id_Tipo_Empleado, id_Estado_Empleado, rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido, telefono, correo) values
(1, null, 1, 1, '08011990001122', 'Luis', 'Alberto', 'Pineda', 'Castro', '+504 9910-1101', 'luis.pineda@aethelit.hn'),
(2, 1, 1, 1, '08011994002233', 'María', 'Fernanda', 'Zelaya', 'Mejía', '+504 9820-2202', 'maria.zelaya@aethelit.hn'),
(3, 1, 2, 1, '08011998003344', 'Diego', 'Josué', 'Lagos', 'Valladares', '+504 9730-3303', 'diego.lagos@aethelit.hn'),
(4, 2, 3, 1, '05011996004455', 'Sofía', 'Elena', 'Reyes', 'Dubón', '+504 9640-4404', 'sofia.reyes@aethelit.hn');

insert into Adquisiciones (id_Tipo_Adquisicion, id_Proveedor, id_Empleado, fecha_Adquisicion, numero_Factura, cai_Proveedor, subtotal, isv, total_Adquisicion) values
(1, 1, 1, '2026-01-15', '001-001-01-00001021', 'CAI-FLORES-2026-001A', 420000.00, 63000.00, 483000.00),
(1, 2, 1, '2026-02-10', '001-002-01-00004510', 'CAI-GRUPOQ-2026-009B', 780000.00, 117000.00, 897000.00),
(1, 3, 2, '2026-03-05', '001-001-01-00008890', 'CAI-IMPVL-2026-004C', 560000.00, 84000.00, 644000.00),
(2, 4, 1, '2026-04-18', '001-003-01-00001205', 'CAI-FLOTN-2026-007D', 390000.00, 58500.00, 448500.00),
(1, 5, 2, '2026-05-22', '001-001-01-00003319', 'CAI-AUTOZ-2026-002E', 740000.00, 111000.00, 851000.00);

insert into Detalles_Adquisicion (id_Adquisicion, id_Vehiculo, costo_Unitario) values
(1, 1, 420000.00),
(2, 2, 780000.00),
(3, 3, 560000.00),
(4, 4, 390000.00),
(5, 5, 740000.00);

insert into Clientes (id_Usuario, id_Tipo_Cliente, id_Estado_Cliente, rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido, telefono, correo, es_Exonerado, codigo_Constancia_Exonerado, codigo_Registro_SAG) values
(5, 1, 1, '08011992055110', 'Carlos', 'Eduardo', 'Mendoza', 'Aguilar', '+504 9955-1010', 'carlos.mendoza@correo.hn', 0, null, null),
(null, 2, 1, '08019008776655', 'Valeria', 'Nicole', 'Herrera', 'Cálix', '+504 9844-2020', 'valeria.herrera@empresa.hn', 0, null, null),
(null, 3, 1, '08011989033221', 'Jorge', 'Antonio', 'Bueso', 'Turcios', '+504 9711-3030', 'jorge.bueso@correo.hn', 0, null, null),
(null, 4, 1, '08019009119988', 'Andrea', 'Beatriz', 'Fúnez', 'Osorto', '+504 9622-4040', 'andrea.funez@institucion.hn', 1, 'CONST-EXON-2026-019', 'SAG-HN-4421'),
(null, 1, 1, '03011995066778', 'Kevin', 'Alejandro', 'Núñez', 'Galeas', '+504 9588-5050', 'kevin.nunez@correo.hn', 0, null, null);

insert into Licencias (id_Cliente, numero_Licencia, fecha_Vencimiento) values
(1, '0801-1992-05511', '2028-06-30'),
(2, '0801-1991-07766', '2027-11-15'),
(3, '0801-1989-03322', '2029-03-20'),
(4, '0801-1988-09988', '2028-09-10'),
(5, '0301-1995-06677', '2027-08-25');

insert into Detalles_Licencia (id_Licencia, id_Categoria_Licencia) values
(1, 1),
(2, 1),
(3, 1),
(3, 2),
(4, 1);

insert into Tarjetas_Cliente (id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta, token_Pasarela, ultimos_Digitos, es_Principal) values
(1, 1, 1, 1, 'tok_live_aethelit_001', '4821', 1),
(2, 2, 2, 1, 'tok_live_aethelit_002', '9034', 1),
(3, 3, 1, 2, 'tok_live_aethelit_003', '1176', 1),
(4, 4, 2, 1, 'tok_live_aethelit_004', '6543', 1),
(5, 5, 1, 2, 'tok_live_aethelit_005', '3390', 1);

insert into Contratos (id_Empleado, id_Cliente, id_Tarjeta, id_Vehiculo, id_Sucursal_Salida, id_Sucursal_Devolucion_Prevista, id_Sucursal_Devolucion_Real, fecha_Inicio, fecha_Fin_Estimada, fecha_Devolucion_Real, kilometraje_Salida, kilometraje_Llegada, monto_Subtotal, deposito_garantia, id_Estado_Contrato) values
(3, 1, 1, 1, 1, 1, 1, '2026-10-01 09:00:00', '2026-10-04 09:00:00', '2026-10-04 08:45:00', 13800.00, 14250.00, 3450.00, 3000.00, 3),
(3, 2, 2, 3, 1, 1, null, '2026-11-16 10:30:00', '2026-11-20 10:30:00', null, 19450.00, null, 6600.00, 5000.00, 2),
(3, 3, 3, 4, 2, 2, 2, '2026-10-12 08:00:00', '2026-10-15 08:00:00', '2026-10-15 08:15:00', 25900.00, 26500.00, 3150.00, 3000.00, 3),
(2, 4, 4, 2, 1, 1, 1, '2026-10-20 14:00:00', '2026-10-22 14:00:00', '2026-10-22 13:30:00', 8050.00, 8400.00, 4400.00, 7000.00, 3),
(3, 5, 5, 1, 1, 1, null, '2026-11-18 11:00:00', '2026-11-21 11:00:00', null, 14250.00, null, 3450.00, 3000.00, 1);

insert into Contratos_Servicios (id_Contrato, id_Servicio_Adicional, cantidad, costo_Aplicado) values
(1, 2, 3, 540.00),
(2, 1, 4, 1800.00),
(2, 4, 4, 800.00),
(3, 3, 3, 360.00),
(4, 2, 2, 360.00);

insert into Facturas (id_Empleado, id_Contrato, cai, numero_Factura, fecha_Emision, rango_Autorizado, fecha_Limite_Emision, subtotal_Gravado, subtotal_Exento, subtotal_Exonerado, porcentaje_Descuento_Aplicado, monto_Descuento, isv, total_Pagar, total_En_Letras, estado_Factura) values
(3, 1, '1A2B3C-4D5E6F-7G8H9I-J0K1L2-M3N4O5-P6', '000-001-01-00000001', '2026-10-04 09:00:00', '000-001-01-00000001 al 000-001-01-00001000', '2026-12-31', 3990.00, 0.00, 0.00, 0.00, 0.00, 598.50, 4588.50, 'CUATRO MIL QUINIENTOS OCHENTA Y OCHO LEMPIRAS CON 50/100', 1),
(3, 2, '1A2B3C-4D5E6F-7G8H9I-J0K1L2-M3N4O5-P6', '000-001-01-00000002', '2026-11-16 10:40:00', '000-001-01-00000001 al 000-001-01-00001000', '2026-12-31', 9200.00, 0.00, 0.00, 10.00, 920.00, 1242.00, 9522.00, 'NUEVE MIL QUINIENTOS VEINTIDOS LEMPIRAS CON 00/100', 1),
(3, 3, '1A2B3C-4D5E6F-7G8H9I-J0K1L2-M3N4O5-P6', '000-001-01-00000003', '2026-10-15 08:25:00', '000-001-01-00000001 al 000-001-01-00001000', '2026-12-31', 3510.00, 0.00, 0.00, 5.00, 175.50, 500.18, 3834.68, 'TRES MIL OCHOCIENTOS TREINTA Y CUATRO LEMPIRAS CON 68/100', 1),
(2, 4, '1A2B3C-4D5E6F-7G8H9I-J0K1L2-M3N4O5-P6', '000-001-01-00000004', '2026-10-22 13:45:00', '000-001-01-00000001 al 000-001-01-00001000', '2026-12-31', 0.00, 0.00, 4760.00, 0.00, 0.00, 0.00, 4760.00, 'CUATRO MIL SETECIENTOS SESENTA LEMPIRAS CON 00/100', 1),
(3, 5, '1A2B3C-4D5E6F-7G8H9I-J0K1L2-M3N4O5-P6', '000-001-01-00000005', '2026-11-18 11:10:00', '000-001-01-00000001 al 000-001-01-00001000', '2026-12-31', 3450.00, 0.00, 0.00, 0.00, 0.00, 517.50, 3967.50, 'TRES MIL NOVECIENTOS SESENTA Y SIETE LEMPIRAS CON 50/100', 1);

insert into Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal) values
(1, 'Renta Toyota Yaris XLE 2024 (3 días)', 3, 1150.00, 3450.00),
(1, 'GPS Rastreo (3 días)', 3, 180.00, 540.00),
(2, 'Renta Hyundai Tucson GLS 2024 (4 días)', 4, 1650.00, 6600.00),
(2, 'Seguro Cobertura Total (4 días)', 4, 450.00, 1800.00),
(2, 'Conductor Adicional (4 días)', 4, 200.00, 800.00);

insert into Pagos (id_Factura, id_Tarjeta, id_Metodo_Pago, monto_Pagado, referencia_Transaccion, fecha_Pago) values
(1, 1, 2, 4588.50, 'TXN-POS-884101', '2026-10-04 09:05:00'),
(2, 2, 2, 9522.00, 'TXN-POS-884102', '2026-11-16 10:45:00'),
(3, 3, 3, 3834.68, 'TXN-DEB-884103', '2026-10-15 08:30:00'),
(4, null, 4, 4760.00, 'TRF-ACH-992014', '2026-10-22 14:00:00'),
(5, null, 1, 3967.50, null, '2026-11-18 11:15:00');

insert into Inspecciones (id_Contrato, id_Empleado, id_Tipo_Inspeccion, kilometraje, nivel_Combustible, observaciones, fecha_Hora_Inspeccion) values
(1, 4, 1, 13800.00, 100.00, 'Sin rayones ni abolladuras, llantas en buen estado', '2026-10-01 08:50:00'),
(1, 4, 2, 14250.00, 100.00, 'Devuelto en las mismas condiciones de entrega', '2026-10-04 08:45:00'),
(2, 4, 1, 19450.00, 100.00, 'Pequeño desgaste leve en alfombra trasera', '2026-11-16 10:20:00'),
(3, 4, 1, 25900.00, 100.00, 'Revisión completa aprobada al salir', '2026-10-12 07:50:00'),
(3, 4, 2, 26500.00, 75.00, 'Devuelto con tres cuartos de tanque y sin daños', '2026-10-15 08:15:00');


select * from Roles;