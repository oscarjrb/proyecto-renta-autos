-- Rocio
DROP DATABASE IF EXISTS rentaCar;
CREATE DATABASE rentaCar;
USE rentaCar;

-- Tabla: Departamentos
create table Departamentos(
	id_Departamento int auto_increment primary key,
	nombre_Departamento varchar(50) unique not null
);

-- Tabla: Ciudades
create table Ciudades(
	id_Ciudad int auto_increment primary key,
	id_Departamento int not null,
	nombre_Ciudad varchar(50) not null,
	constraint FK_CIUDADES_DEPARTAMENTOS foreign key (id_Departamento) references Departamentos(id_Departamento)
	on delete restrict on update cascade,
	unique (id_Departamento, nombre_Ciudad)
);

-- Tabla: Sucursales
create table Sucursales(
	id_Sucursal int auto_increment primary key,
	id_Ciudad int not null,
	nombre_Sucursal varchar(50) unique not null,
	direccion text not null,
	telefono varchar(30) not null,
	capacidad_Maxima_Autos int not null,
	autos_actuales int not null default 0,
	constraint CHK_Sucursales_capacidad_Maxima_Autos check (capacidad_Maxima_Autos > 0),
	constraint CHK_Sucursales_autos_actuales check (autos_actuales >= 0 and autos_actuales <= capacidad_Maxima_Autos),
	constraint FK_SUCURSALES_CIUDADES foreign key (id_Ciudad) references Ciudades(id_Ciudad)
	on delete restrict on update cascade
);

-- Tabla: Marcas
create table Marcas(
	id_Marca int auto_increment primary key,
	nombre_Marca varchar(50) unique not null
);

-- Tabla: Modelos
create table Modelos(
	id_Modelo int auto_increment primary key,
	id_Marca int not null,
	nombre_Modelo varchar(50) not null,
	tipo_Carroceria varchar(50) not null,
	constraint FK_MODELOS_MARCAS foreign key (id_Marca) references Marcas(id_Marca)
	on delete restrict on update cascade,
	unique (id_Marca, nombre_Modelo)
);

-- Tabla: Categorias_Presupuesto
create table Categorias_Presupuesto(
	id_Categoria_Presupuesto int auto_increment primary key,
	nombre_Gama varchar(50) unique not null,
	descripcion text null,
	monto_garantia decimal(10,2) not null,
	constraint CHK_Categorias_Presupuesto_monto_garantia check (monto_garantia >= 0)
);

-- Tabla: Categorias_Vehiculo 
create table Categorias_Vehiculo(
	id_Categoria_Vehiculo int auto_increment primary key,
	nombre_Categoria_Vehiculo varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Tipos_Transmision
create table Tipos_Transmision(
	id_Transmision int auto_increment primary key,
	nombre_Transmision varchar(50) unique not null
);

-- Tabla: Tipos_Combustible
create table Tipos_Combustible(
	id_Combustible int auto_increment primary key,
	nombre_Combustible varchar(50) unique not null
);

-- Tabla: Versiones
create table Versiones(
	id_Version int auto_increment primary key,
	id_Modelo int not null,
	id_Categoria_Presupuesto int not null,
	id_Categoria_Vehiculo int not null,
	nombre_Version varchar(50) not null,
	anio year not null,
	id_Transmision int not null,
	id_Combustible int not null,
	numero_Puertas int not null,
	capacidad_Pasajeros int not null,
	tarifa_Diaria decimal(10,2) not null,
	constraint CHK_Versiones_anio check (anio between 1990 and 2100),
	constraint CHK_Versiones_numero_Puertas check (numero_Puertas > 0),
	constraint CHK_Versiones_capacidad_Pasajeros check (capacidad_Pasajeros > 0),
	constraint CHK_Versiones_tarifa_Diaria check (tarifa_Diaria > 0),
	constraint FK_VERSIONES_MODELOS foreign key (id_Modelo) references Modelos(id_Modelo)
	on delete restrict on update cascade,
	constraint FK_VERSIONES_CATEGORIASPRESUPUESTO foreign key (id_Categoria_Presupuesto) references Categorias_Presupuesto(id_Categoria_Presupuesto)
	on delete restrict on update cascade,
	constraint FK_VERSIONES_CATEGORIASVEHICULO foreign key (id_Categoria_Vehiculo) references Categorias_Vehiculo(id_Categoria_Vehiculo)
	on delete restrict on update cascade,
	constraint FK_VERSIONES_TRANSMISIONES foreign key (id_Transmision) references Tipos_Transmision(id_Transmision)
	on delete restrict on update cascade,
	constraint FK_VERSIONES_COMBUSTIBLES foreign key (id_Combustible) references Tipos_Combustible(id_Combustible)
	on delete restrict on update cascade,
	unique (id_Modelo, nombre_Version, anio)
);

-- Tabla: Estados_Vehiculo
create table Estados_Vehiculo(
	id_Estado int auto_increment primary key,
	nombre_Estado varchar(50) unique not null
);

-- Tabla: Vehiculos
create table Vehiculos(
	id_Vehiculo int auto_increment primary key,
	id_Version int not null,
	id_Sucursal_Actual int not null,
	id_Estado int not null,
	vin varchar(20) unique not null,
	placa varchar(15) unique not null,
	numero_Motor varchar(50) unique not null,
	color varchar(50) not null,
	kilometraje_Actual decimal(10,2) not null default 0,
	nivel_Combustible_Actual decimal(5,2) not null default 100,
	tarifa_Personalizada decimal(10,2),
	constraint CHK_Vehiculos_kilometraje_Actual check (kilometraje_Actual >= 0),
	constraint CHK_Vehiculos_nivel_Combustible_Actual check (nivel_Combustible_Actual between 0 and 100),
	constraint CHK_Vehiculos_tarifa_Personalizada check (tarifa_Personalizada is null or tarifa_Personalizada > 0),
	constraint FK_VEHICULOS_VERSIONES foreign key (id_Version) references Versiones(id_Version)
	on delete restrict on update cascade,
	constraint FK_VEHICULOS_SUCURSALES foreign key (id_Sucursal_Actual) references Sucursales(id_Sucursal)
	on delete restrict on update cascade,
	constraint FK_VEHICULOS_ESTADOSVEHICULO foreign key (id_Estado) references Estados_Vehiculo(id_Estado)
	on delete restrict on update cascade
);

-- Tabla: Roles
create table Roles(
	id_Rol int auto_increment primary key,
	nombre_Rol varchar(50) unique not null
);

-- Tabla: Estados_Usuario
create table Estados_Usuario(
	id_Estado_Usuario int auto_increment primary key,
	nombre_Estado varchar(50) unique not null
);

-- Tabla: Usuarios
create table Usuarios(
	id_Usuario int auto_increment primary key,
	id_Rol int not null,
	correo_Acceso varchar(150) unique not null,
	contrasena_Hash varchar(255) not null,
	id_Estado_Usuario int not null,
	constraint FK_USUARIOS_ROLES foreign key (id_Rol) references Roles(id_Rol)
	on delete restrict on update cascade,
	constraint FK_USUARIOS_ESTADOSUSUARIO foreign key (id_Estado_Usuario) references Estados_Usuario(id_Estado_Usuario)
	on delete restrict on update cascade
);

-- Tabla: Tipos_Empleado
create table Tipos_Empleado(
	id_Tipo_Empleado int auto_increment primary key,
	nombre_Tipo_Empleado varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Estados_Empleado
create table Estados_Empleado(
	id_Estado_Empleado int auto_increment primary key,
	nombre_Estado_Empleado varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Empleados
create table Empleados(
	id_Empleado int auto_increment primary key,
	id_Usuario int unique not null,
	id_Sucursal int null,
	id_Tipo_Empleado int not null,
	id_Estado_Empleado int not null,
	rtn varchar(14) unique not null,
	primer_Nombre varchar(100) not null,
	segundo_Nombre varchar(100) null,
	primer_Apellido varchar(100) not null,
	segundo_Apellido varchar(100) null,
    genero varchar(1) not null,
	telefono varchar(30) not null,
	correo varchar(150) unique not null,
    constraint CHK_Empleados_genero check (genero in ('F', 'M')),
	constraint FK_EMPLEADOS_USUARIOS foreign key (id_Usuario) references Usuarios(id_Usuario)
	on delete restrict on update cascade,
	constraint FK_EMPLEADOS_SUCURSALES foreign key (id_Sucursal) references Sucursales(id_Sucursal)
	on delete restrict on update cascade,
	constraint FK_EMPLEADOS_TIPOSEMPLEADO foreign key (id_Tipo_Empleado) references Tipos_Empleado(id_Tipo_Empleado)
	on delete restrict on update cascade,
	constraint FK_EMPLEADOS_ESTADOSEMPLEADO foreign key (id_Estado_Empleado) references Estados_Empleado(id_Estado_Empleado)
	on delete restrict on update cascade
);

-- Tabla: Tipos_Adquisicion
create table Tipos_Adquisicion(
	id_Tipo_Adquisicion int auto_increment primary key,
	nombre_Tipo_Adquisicion varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Proveedores
create table Proveedores(
	id_Proveedor int auto_increment primary key,
	nombre_Proveedor varchar(150) unique not null,
	rtn_Proveedor varchar(14) unique not null,
	telefono varchar(30) not null,
	correo varchar(150) null,
	direccion text not null
);

-- Tabla: Adquisiciones
create table Adquisiciones(
	id_Adquisicion int auto_increment primary key,
	id_Tipo_Adquisicion int not null,
	id_Proveedor int null,
	id_Empleado int not null,
	fecha_Adquisicion date not null,
	numero_Factura varchar(30) unique null,
	cai_Proveedor varchar(50) null,
	subtotal decimal(12,2) not null,
	isv decimal(12,2) not null,
	total_Adquisicion decimal(12,2) not null,
	constraint CHK_Adquisiciones_subtotal check (subtotal >= 0),
	constraint CHK_Adquisiciones_isv check (isv >= 0),
	constraint CHK_Adquisiciones_total_Adquisicion check (total_Adquisicion >= 0),
	constraint CHK_Adquisiciones_total_calculado check (total_Adquisicion = subtotal + isv),
	constraint FK_ADQUISICIONES_TIPOSADQUISICION foreign key (id_Tipo_Adquisicion) references Tipos_Adquisicion(id_Tipo_Adquisicion)
	on delete restrict on update cascade,
	constraint FK_ADQUISICIONES_PROVEEDORES foreign key (id_Proveedor) references Proveedores(id_Proveedor)
	on delete restrict on update cascade,
	constraint FK_ADQUISICIONES_EMPLEADOS foreign key (id_Empleado) references Empleados(id_Empleado)
	on delete restrict on update cascade
);

-- Tabla: Detalles_Adquisicion
create table Detalles_Adquisicion(
	id_Detalle_Adquisicion int auto_increment primary key,
	id_Adquisicion int not null,
	id_Vehiculo int unique not null,
	costo_Unitario decimal(10,2) not null,
	constraint CHK_Detalles_Adquisicion_costo_Unitario check (costo_Unitario >= 0),
	constraint FK_DETALLESADQUISICION_ADQUISICIONES foreign key (id_Adquisicion) references Adquisiciones(id_Adquisicion)
	on delete restrict on update cascade,
	constraint FK_DETALLESADQUISICION_VEHICULOS foreign key (id_Vehiculo) references Vehiculos(id_Vehiculo)
	on delete restrict on update cascade
);

-- Tabla: Tipos_Cliente
create table Tipos_Cliente(
	id_Tipo_Cliente int auto_increment primary key,
	nombre_Tipo varchar(50) unique not null,
	descripcion text null,
	porcentaje_Descuento decimal(5,2) not null default 0,
	constraint CHK_Tipos_Cliente_porcentaje_Descuento check (porcentaje_Descuento between 0 and 100)
);

-- Tabla: Estados_Cliente
create table Estados_Cliente(
	id_Estado_Cliente int auto_increment primary key,
	nombre_Estado varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Categorias_Licencia
create table Categorias_Licencia(
	id_Categoria_Licencia int auto_increment primary key,
	nombre_Categoria varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Clientes
create table Clientes(
	id_Cliente int auto_increment primary key,
	id_Usuario int unique null,
	id_Tipo_Cliente int not null,
	id_Estado_Cliente int not null,
	rtn varchar(14) unique not null,
	primer_Nombre varchar(100) not null,
	segundo_Nombre varchar(100) null,
	primer_Apellido varchar(100) not null,
	segundo_Apellido varchar(100) null,
    genero varchar(1) not null,
	telefono varchar(30) not null,
	correo varchar(150) unique not null,
	es_Exonerado boolean not null default 0,
	codigo_Constancia_Exonerado varchar(50) null,
	codigo_Registro_SAG varchar(50) null,
    constraint CHK_Clientes_genero check (genero in ('F', 'M')),
	constraint CHK_Clientes_exoneracion check (es_Exonerado = 0 or codigo_Constancia_Exonerado is not null),
	constraint FK_CLIENTES_USUARIOS foreign key (id_Usuario) references Usuarios(id_Usuario)
	on delete restrict on update cascade,
	constraint FK_CLIENTES_TIPOSCLIENTE foreign key (id_Tipo_Cliente) references Tipos_Cliente(id_Tipo_Cliente)
	on delete restrict on update cascade,
	constraint FK_CLIENTES_ESTADOSCLIENTE foreign key (id_Estado_Cliente) references Estados_Cliente(id_Estado_Cliente)
	on delete restrict on update cascade
);

-- Tabla: Licencias
create table Licencias(
	id_Licencia int auto_increment primary key,
	id_Cliente int not null,
	numero_Licencia varchar(50) unique not null,
	fecha_Vencimiento date not null,
	constraint FK_LICENCIAS_CLIENTES foreign key (id_Cliente) references Clientes(id_Cliente)
	on delete restrict on update cascade
);

-- Tabla: Detalles_Licencia
create table Detalles_Licencia(
	id_Detalle_Licencia int auto_increment primary key,
	id_Licencia int not null,
	id_Categoria_Licencia int not null,
	constraint FK_DETALLESLICENCIA_LICENCIAS foreign key (id_Licencia) references Licencias(id_Licencia)
	on delete cascade on update cascade,
	constraint FK_DETALLESLICENCIA_CATEGORIASLICENCIA foreign key (id_Categoria_Licencia) references Categorias_Licencia(id_Categoria_Licencia)
	on delete restrict on update cascade,
	unique (id_Licencia, id_Categoria_Licencia)
);

-- Tabla: Bancos_Emisores
create table Bancos_Emisores(
	id_Banco int auto_increment primary key,
	nombre_Banco varchar(50) unique not null
);

-- Tabla: Marcas_Tarjeta
create table Marcas_Tarjeta(
	id_Marca_Tarjeta int auto_increment primary key,
	nombre_Marca_Tarjeta varchar(50) unique not null
);

-- Tabla: Tipos_Tarjeta
create table Tipos_Tarjeta(
	id_Tipo_Tarjeta int auto_increment primary key,
	nombre_Tipo_Tarjeta varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Tarjetas_Cliente
create table Tarjetas_Cliente(
	id_Tarjeta int auto_increment primary key,
	id_Cliente int not null,
	id_Banco int not null,
	id_Marca_Tarjeta int not null,
	id_Tipo_Tarjeta int not null,
	token_Pasarela varchar(255) unique not null,
	ultimos_Digitos varchar(4) not null,
	es_Principal boolean not null default 1,
	constraint CHK_Tarjetas_Cliente_ultimos_Digitos check (ultimos_Digitos regexp '^[0-9]{4}$'),
	constraint FK_TARJETASCLIENTE_CLIENTES foreign key (id_Cliente) references Clientes(id_Cliente)
	on delete restrict on update cascade,
	constraint FK_TARJETASCLIENTE_BANCOSEMISORES foreign key (id_Banco) references Bancos_Emisores(id_Banco)
	on delete restrict on update cascade,
	constraint FK_TARJETASCLIENTE_MARCASTARJETA foreign key (id_Marca_Tarjeta) references Marcas_Tarjeta(id_Marca_Tarjeta)
	on delete restrict on update cascade,
	constraint FK_TARJETASCLIENTE_TIPOSTARJETA foreign key (id_Tipo_Tarjeta) references Tipos_Tarjeta(id_Tipo_Tarjeta)
	on delete restrict on update cascade
);

-- Tabla: Estados_Contrato
create table Estados_Contrato(
	id_Estado_Contrato int auto_increment primary key,
	nombre_Estado_Contrato varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Contratos
create table Contratos(
	id_Contrato int auto_increment primary key,
	id_Empleado int not null,
	id_Cliente int not null,
	id_Tarjeta int null,
	id_Vehiculo int not null,
	id_Sucursal_Salida int not null,
	id_Sucursal_Devolucion_Prevista int not null,
	id_Sucursal_Devolucion_Real int null,
	fecha_Inicio datetime not null,
	fecha_Fin_Estimada datetime not null,
	fecha_Devolucion_Real datetime null,
	kilometraje_Salida decimal(10,2) not null,
	kilometraje_Llegada decimal(10,2) null,
	monto_Subtotal decimal(10,2) not null,
	deposito_garantia decimal(10,2) not null,
	id_Estado_Contrato int not null,
	fecha_Creacion_Contrato datetime not null default current_timestamp,
	constraint CHK_Contratos_kilometraje_Salida check (kilometraje_Salida >= 0),
	constraint CHK_Contratos_monto_Subtotal check (monto_Subtotal >= 0),
	constraint CHK_Contratos_deposito_garantia check (deposito_garantia >= 0),
	constraint CHK_Contratos_fecha_Fin_Estimada check (fecha_Fin_Estimada > fecha_Inicio),
	constraint CHK_Contratos_fecha_Devolucion_Real check (fecha_Devolucion_Real is null or fecha_Devolucion_Real >= fecha_Inicio),
	constraint CHK_Contratos_kilometraje_Llegada check (kilometraje_Llegada is null or kilometraje_Llegada >= kilometraje_Salida),
	constraint FK_CONTRATOS_EMPLEADOS foreign key (id_Empleado) references Empleados(id_Empleado)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_CLIENTES foreign key (id_Cliente) references Clientes(id_Cliente)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_TARJETASCLIENTE foreign key (id_Tarjeta) references Tarjetas_Cliente(id_Tarjeta)
	on delete set null on update cascade,
	constraint FK_CONTRATOS_VEHICULOS foreign key (id_Vehiculo) references Vehiculos(id_Vehiculo)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_SUCURSALES_SALIDA foreign key (id_Sucursal_Salida) references Sucursales(id_Sucursal)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_SUCURSALES_DEVOLUCION_PREVISTA foreign key (id_Sucursal_Devolucion_Prevista) references Sucursales(id_Sucursal)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_SUCURSALES_DEVOLUCION_REAL foreign key (id_Sucursal_Devolucion_Real) references Sucursales(id_Sucursal)
	on delete restrict on update cascade,
	constraint FK_CONTRATOS_ESTADOSCONTRATO foreign key (id_Estado_Contrato) references Estados_Contrato(id_Estado_Contrato)
	on delete restrict on update cascade
);

-- Tabla: Facturas
create table Facturas(
	id_Factura int auto_increment primary key,
	id_Empleado int not null,
	id_Contrato int not null,
	cai varchar(40) not null,
	numero_Factura varchar(30) unique not null,
	fecha_Emision datetime not null default current_timestamp,
	rango_Autorizado varchar(100) not null,
	fecha_Limite_Emision date not null,
	subtotal_Gravado decimal(10,2) not null,
	subtotal_Exento decimal(10,2) not null,
	subtotal_Exonerado decimal(10,2) not null,
	porcentaje_Descuento_Aplicado decimal(5,2) not null default 0,
	monto_Descuento decimal(10,2) not null default 0,
	isv decimal(10,2) not null,
	total_Pagar decimal(10,2) not null,
	total_En_Letras varchar(255) not null,
	estado_Factura boolean not null default 1,
	constraint CHK_Facturas_subtotal_Gravado check (subtotal_Gravado >= 0),
	constraint CHK_Facturas_subtotal_Exento check (subtotal_Exento >= 0),
	constraint CHK_Facturas_subtotal_Exonerado check (subtotal_Exonerado >= 0),
	constraint CHK_Facturas_porcentaje_Descuento_Aplicado check (porcentaje_Descuento_Aplicado between 0 and 100),
	constraint CHK_Facturas_monto_Descuento check (monto_Descuento >= 0),
	constraint CHK_Facturas_isv check (isv >= 0),
	constraint CHK_Facturas_total_Pagar check (total_Pagar >= 0),
	constraint FK_FACTURAS_EMPLEADOS foreign key (id_Empleado) references Empleados(id_Empleado)
	on delete restrict on update cascade,
	constraint FK_FACTURAS_CONTRATOS foreign key (id_Contrato) references Contratos(id_Contrato)
	on delete restrict on update cascade
);

-- Tabla: Detalles_Factura
create table Detalles_Factura(
	id_Detalle_Factura int auto_increment primary key,
	id_Factura int not null,
	item varchar(150) not null,
	cantidad int not null,
	precio_Unitario decimal(10,2) not null,
	subtotal decimal(10,2) not null,
	constraint CHK_Detalles_Factura_cantidad check (cantidad > 0),
	constraint CHK_Detalles_Factura_precio_Unitario check (precio_Unitario >= 0),
	constraint CHK_Detalles_Factura_subtotal check (subtotal >= 0),
	constraint FK_DETALLESFACTURA_FACTURAS foreign key (id_Factura) references Facturas(id_Factura)
	on delete restrict on update cascade
);


-- Tabla: Metodos_Pago
create table Metodos_Pago(
	id_Metodo_Pago int auto_increment primary key,
	nombre_Metodo_Pago varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Pagos
create table Pagos(
	id_Pago int auto_increment primary key,
	id_Factura int not null,
	id_Tarjeta int null,
	id_Metodo_Pago int not null,
	monto_Pagado decimal(10,2) not null,
	referencia_Transaccion varchar(100) null,
	fecha_Pago datetime not null default current_timestamp,
	constraint CHK_Pagos_monto_Pagado check (monto_Pagado > 0),
	constraint FK_PAGOS_FACTURAS foreign key (id_Factura) references Facturas(id_Factura)
	on delete restrict on update cascade,
	constraint FK_PAGOS_TARJETASCLIENTE foreign key (id_Tarjeta) references Tarjetas_Cliente(id_Tarjeta)
	on delete set null on update cascade,
	constraint FK_PAGOS_METODOSPAGO foreign key (id_Metodo_Pago) references Metodos_Pago(id_Metodo_Pago)
	on delete restrict on update cascade
);

-- Tabla: Tipos_Inspeccion
create table Tipos_Inspeccion(
	id_Tipo_Inspeccion int auto_increment primary key,
	nombre_Tipo_Inspeccion varchar(50) unique not null,
	descripcion text null
);

-- Tabla: Inspecciones
create table Inspecciones(
	id_Inspeccion int auto_increment primary key,
	id_Contrato int not null,
	id_Empleado int not null,
	id_Tipo_Inspeccion int not null,
	kilometraje decimal(10,2) not null,
	nivel_Combustible decimal(5,2) not null,
	observaciones text null,
	fecha_Hora_Inspeccion datetime not null default current_timestamp,
	constraint CHK_Inspecciones_kilometraje check (kilometraje >= 0),
	constraint CHK_Inspecciones_nivel_Combustible check (nivel_Combustible between 0 and 100),
	constraint FK_INSPECCIONES_CONTRATOS foreign key (id_Contrato) references Contratos(id_Contrato)
	on delete restrict on update cascade,
	constraint FK_INSPECCIONES_EMPLEADOS foreign key (id_Empleado) references Empleados(id_Empleado)
	on delete restrict on update cascade,
	constraint FK_INSPECCIONES_TIPOSINSPECCION foreign key (id_Tipo_Inspeccion) references Tipos_Inspeccion(id_Tipo_Inspeccion)
	on delete restrict on update cascade,
	unique (id_Contrato, id_Tipo_Inspeccion)
);

-- modulo 6

CREATE TABLE Finiquitos_Garantia(
    id_Finiquito INT AUTO_INCREMENT PRIMARY KEY,
    id_Contrato INT NOT NULL UNIQUE,
    id_Empleado INT NOT NULL,
    fecha_Finiquito DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    monto_Deposito DECIMAL(10,2) NOT NULL,
    total_Deducciones DECIMAL(10,2) NOT NULL DEFAULT 0,
    monto_Devolucion DECIMAL(10,2) NOT NULL,
    estado_Finiquito VARCHAR(30) NOT NULL,
    observaciones TEXT NULL,

    CONSTRAINT CHK_Finiquito_Deposito
    CHECK (monto_Deposito >= 0),
    CONSTRAINT CHK_Finiquito_Deducciones
    CHECK (total_Deducciones >= 0),
    CONSTRAINT CHK_Finiquito_Devolucion
    CHECK (monto_Devolucion >= 0),
    CONSTRAINT CHK_Finiquito_Calculo
    CHECK (monto_Devolucion + total_Deducciones = monto_Deposito),
    CONSTRAINT FK_FINIQUITO_CONTRATOS
    FOREIGN KEY (id_Contrato)
    REFERENCES Contratos(id_Contrato),
    CONSTRAINT FK_FINIQUITO_EMPLEADOS
    FOREIGN KEY (id_Empleado)
    REFERENCES Empleados(id_Empleado)
);

CREATE TABLE Detalles_Finiquito(
    id_Detalle_Finiquito INT AUTO_INCREMENT PRIMARY KEY,
    id_Finiquito INT NOT NULL,
    concepto VARCHAR(100) NOT NULL,
    descripcion TEXT NULL,
    monto_Deduccion DECIMAL(10,2) NOT NULL,

    CONSTRAINT CHK_Detalle_Finiquito_Monto
    CHECK (monto_Deduccion > 0),
    CONSTRAINT FK_DETALLES_FINIQUITO
    FOREIGN KEY (id_Finiquito)
    REFERENCES Finiquitos_Garantia(id_Finiquito)
);

SHOW TABLES;

DESCRIBE Finiquitos_Garantia;
DESCRIBE Detalles_Finiquito;


INSERT INTO Facturas (
    id_Empleado,id_Contrato,cai,numero_Factura,rango_Autorizado,
    fecha_Limite_Emision,subtotal_Gravado,subtotal_Exento,subtotal_Exonerado,
    porcentaje_Descuento_Aplicado,monto_Descuento,isv,total_Pagar,total_En_Letras
)
VALUES (
    1,1,'CAI_AUTORIZADO','000-001-01-00000001','RANGO_AUTORIZADO',
    '2026-12-31',1000.00,0.00,0.00,0.00,0.00,150.00,1150.00,
    'MIL CIENTO CINCUENTA LEMPIRAS'
);

INSERT INTO Detalles_Factura (
    id_Factura,
    item,
    cantidad,
    precio_Unitario,
    subtotal
)
VALUES
(1, 'Alquiler de vehículo', 2, 500.00, 1000.00);

SELECT *
FROM Detalles_Factura
WHERE id_Factura = 1;

INSERT INTO Pagos (
    id_Factura,
    id_Tarjeta,
    id_Metodo_Pago,
    monto_Pagado,
    referencia_Transaccion
)
VALUES (
    1,
    NULL,
    1,
    1150.00,
    'TRANSACCION-001'
);

SELECT
    id_Contrato,
    deposito_garantia
FROM Contratos
WHERE id_Contrato = 1;

SET @deposito = 5000.00;
SET @deducciones = 1000.00;
SET @devolucion = @deposito - @deducciones;

INSERT INTO Finiquitos_Garantia (
    id_Contrato,
    id_Empleado,
    monto_Deposito,
    total_Deducciones,
    monto_Devolucion,
    estado_Finiquito,
    observaciones
)
VALUES (
    1,
    1,
    @deposito,
    @deducciones,
    @devolucion,
    'Registrado',
    'Liquidacion de garantia del contrato'
);

SET @id_finiquito = LAST_INSERT_ID();

INSERT INTO Detalles_Finiquito (
    id_Finiquito,
    concepto,
    descripcion,
    monto_Deduccion
)
VALUES
(
    @id_finiquito,
    'Daños al vehículo',
    'Cargo por daños detectados en la devolucion',
    800.00
),
(
    @id_finiquito,
    'Limpieza',
    'Cargo por limpieza especial',
    200.00
);

SELECT
    f.id_Finiquito,
    f.id_Contrato,
    f.fecha_Finiquito,
    f.monto_Deposito,
    f.total_Deducciones,
    f.monto_Devolucion,
    f.estado_Finiquito
FROM Finiquitos_Garantia f;


SELECT
    f.id_Finiquito,
    d.concepto,
    d.descripcion,
    d.monto_Deduccion
FROM Finiquitos_Garantia f
INNER JOIN Detalles_Finiquito d
    ON f.id_Finiquito = d.id_Finiquito;
    
    
    SELECT
    f.id_Factura,
    f.numero_Factura,
    f.fecha_Emision,
    f.total_Pagar,
    p.monto_Pagado,
    p.fecha_Pago
FROM Facturas f
LEFT JOIN Pagos p
    ON f.id_Factura = p.id_Factura;