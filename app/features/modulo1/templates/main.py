import hashlib
import html
from urllib.parse import quote

import pymysql
import pymysql.cursors
import uvicorn
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "rentacar",
    "port": 3306,
    "cursorclass": pymysql.cursors.DictCursor,
}


def consultar_usuarios_rentacar():
    try:
        connection = pymysql.connect(**DB_CONFIG)
        query = """
        SELECT 
            u.id_Usuario,
            u.id_Rol,
            u.id_Estado_Usuario,
            u.correo_Acceso,
            r.nombre_Rol AS rol,
            eu.nombre_Estado AS estado,
            COALESCE(e.primer_Nombre, c.primer_Nombre, '') AS primer_nombre,
            COALESCE(e.primer_Apellido, c.primer_Apellido, '') AS primer_apellido,
            COALESCE(
                CONCAT(e.primer_Nombre, ' ', e.primer_Apellido),
                CONCAT(c.primer_Nombre, ' ', c.primer_Apellido),
                'Usuario del Sistema'
            ) AS nombre_completo,
            COALESCE(e.telefono, c.telefono, '') AS telefono,
            COALESCE(e.rtn, '') AS rtn,
            COALESCE(e.genero, 'M') AS genero,
            COALESCE(e.id_Sucursal, 1) AS id_Sucursal,
            COALESCE(e.id_Tipo_Empleado, 1) AS id_Tipo_Empleado,
            COALESCE(e.id_Estado_Empleado, 1) AS id_Estado_Empleado,
            CASE 
                WHEN e.id_Empleado IS NOT NULL THEN 'Empleado'
                WHEN c.id_Cliente IS NOT NULL THEN 'Cliente'
                ELSE 'Acceso Sistema'
            END AS tipo_persona
        FROM Usuarios u
        INNER JOIN Roles r ON u.id_Rol = r.id_Rol
        INNER JOIN Estados_Usuario eu ON u.id_Estado_Usuario = eu.id_Estado_Usuario
        LEFT JOIN Empleados e ON u.id_Usuario = e.id_Usuario
        LEFT JOIN Clientes c ON u.id_Usuario = c.id_Usuario
        ORDER BY u.id_Usuario ASC;
        """
        with connection.cursor() as cursor:
            cursor.execute(query)
            usuarios = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) AS total FROM Vehiculos")
            total_vehiculos = cursor.fetchone().get("total", 0)

            cursor.execute("SELECT COUNT(*) AS total FROM Sucursales")
            total_sucursales = cursor.fetchone().get("total", 0)

        connection.close()
        return usuarios, {"vehiculos": total_vehiculos, "sucursales": total_sucursales}, True
    except Exception:
        return [], {"vehiculos": 0, "sucursales": 0}, False


def obtener_catalogos_usuarios():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute("SELECT id_Rol, nombre_Rol FROM Roles ORDER BY id_Rol ASC")
            roles = cur.fetchall()
            cur.execute("SELECT id_Estado_Usuario, nombre_Estado FROM Estados_Usuario ORDER BY id_Estado_Usuario ASC")
            estados = cur.fetchall()
            cur.execute("SELECT id_Sucursal, nombre_Sucursal FROM Sucursales ORDER BY id_Sucursal ASC")
            sucursales = cur.fetchall()
            cur.execute("SELECT id_Tipo_Empleado, nombre_Tipo_Empleado FROM Tipos_Empleado ORDER BY id_Tipo_Empleado ASC")
            tipos_emp = cur.fetchall()
            cur.execute("SELECT id_Estado_Empleado, nombre_Estado_Empleado FROM Estados_Empleado ORDER BY id_Estado_Empleado ASC")
            estados_emp = cur.fetchall()
        conn.close()
        return {
            "roles": roles,
            "estados": estados,
            "sucursales": sucursales,
            "tipos_emp": tipos_emp,
            "estados_emp": estados_emp,
        }
    except Exception:
        return {"roles": [], "estados": [], "sucursales": [], "tipos_emp": [], "estados_emp": []}


APPLE_STYLE = """
:root {
    --bg-canvas: #09090b;
    --surface-glass: rgba(255, 255, 255, 0.05);
    --surface-hover: rgba(255, 255, 255, 0.08);
    --border: rgba(255, 255, 255, 0.12);
    --border-focus: rgba(255, 255, 255, 0.35);
    --text-primary: #f5f5f7;
    --text-secondary: #86868b;
    --accent-blue: #2997ff;
    --accent-green: #30d158;
    --accent-red: #ff453a;
    --font: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", sans-serif;
    --spring: cubic-bezier(0.16, 1, 0.3, 1);
}

* { box-sizing: border-box; margin: 0; padding: 0; font-family: var(--font); -webkit-font-smoothing: antialiased; }
body {
    background-color: var(--bg-canvas);
    color: var(--text-primary);
    min-height: 100vh;
    padding: 24px 20px;
}

.navbar {
    max-width: 1150px;
    margin: 0 auto 30px;
    padding: 12px 24px;
    background: var(--surface-glass);
    backdrop-filter: blur(40px) saturate(190%);
    border: 1px solid var(--border);
    border-radius: 980px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.brand {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 600;
    font-size: 15px;
    letter-spacing: -0.01em;
}

.brand-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-blue);
    box-shadow: 0 0 10px var(--accent-blue);
}

.nav-links { display: flex; gap: 8px; align-items: center; }
.nav-link {
    text-decoration: none;
    color: var(--text-secondary);
    font-size: 13.5px;
    font-weight: 500;
    padding: 8px 16px;
    border-radius: 980px;
    transition: all 0.2s ease;
}
.nav-link:hover, .nav-link.active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
}
.nav-link.logout { color: var(--accent-red); }

.btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #ffffff;
    color: #000;
    font-size: 14px;
    font-weight: 600;
    padding: 10px 20px;
    border-radius: 980px;
    border: none;
    text-decoration: none;
    cursor: pointer;
    transition: transform 0.15s var(--spring);
}
.btn:active { transform: scale(0.97); }
.btn-secondary {
    background: rgba(255, 255, 255, 0.07);
    color: #ffffff;
    border: 1px solid var(--border);
}
.btn-secondary:hover { background: rgba(255, 255, 255, 0.12); }
"""

USERS_MODAL_STYLE = """
.modal-backdrop {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.72);
    backdrop-filter: blur(8px);
    align-items: center;
    justify-content: center;
    z-index: 1000;
    padding: 20px;
}
.modal-card {
    width: 100%;
    max-width: 580px;
    max-height: 90vh;
    overflow-y: auto;
    background: #141417;
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 28px;
    box-shadow: 0 30px 60px rgba(0, 0, 0, 0.6);
}
.form-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}
.form-full { grid-column: 1 / -1; }
.modal-card label {
    display: block;
    font-size: 12.5px;
    color: var(--text-secondary);
    margin: 6px 0;
}
.modal-card input, .modal-card select {
    width: 100%;
    background: rgba(255, 255, 255, 0.05);
    color: #ffffff;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 10px 13px;
    font-size: 14px;
    outline: none;
}
.modal-card input:focus, .modal-card select:focus {
    border-color: var(--border-focus);
}
.modal-card select option {
    background: #141417;
    color: #ffffff;
}
.btn-sm {
    padding: 6px 12px;
    font-size: 12px;
    border-radius: 980px;
    border: none;
    cursor: pointer;
    font-weight: 600;
}
.btn-edit { background: rgba(41, 151, 255, 0.18); color: #2997ff; }
.btn-edit:hover { background: rgba(41, 151, 255, 0.28); }
.btn-del { background: rgba(255, 69, 58, 0.18); color: #ff453a; }
.btn-del:hover { background: rgba(255, 69, 58, 0.28); }
"""

USERS_MODAL_SCRIPT = """
<script>
function toggleCamposPersona() {
    const tipo = document.getElementById('f_tipo_persona').value;
    const bloqueDatos = document.getElementById('bloqueDatosPersona');
    const bloqueEmp = document.getElementById('bloqueEmpleado');
    const camposBasicos = ['f_nombre', 'f_apellido', 'f_telefono'];
    const camposEmp = ['f_rtn', 'f_genero', 'f_sucursal', 'f_tipo_emp', 'f_estado_emp'];

    if (tipo === 'Acceso Sistema') {
        bloqueDatos.style.display = 'none';
        bloqueEmp.style.display = 'none';
        camposBasicos.forEach(id => document.getElementById(id).required = false);
        camposEmp.forEach(id => document.getElementById(id).required = false);
    } else if (tipo === 'Cliente') {
        bloqueDatos.style.display = 'grid';
        bloqueEmp.style.display = 'none';
        camposBasicos.forEach(id => document.getElementById(id).required = true);
        camposEmp.forEach(id => document.getElementById(id).required = false);
    } else {
        bloqueDatos.style.display = 'grid';
        bloqueEmp.style.display = 'grid';
        camposBasicos.forEach(id => document.getElementById(id).required = true);
        camposEmp.forEach(id => document.getElementById(id).required = true);
    }
}

function abrirModalCrear() {
    document.getElementById('modalTitle').textContent = 'Nuevo Usuario';
    document.getElementById('userForm').action = '/usuarios/crear';
    document.getElementById('f_correo').value = '';
    document.getElementById('f_rol').selectedIndex = 0;
    document.getElementById('f_estado').selectedIndex = 0;
    document.getElementById('f_pass').value = '';
    document.getElementById('f_pass').required = true;
    document.getElementById('passHint').textContent = '(Obligatoria)';

    const selTipo = document.getElementById('f_tipo_persona');
    selTipo.value = 'Empleado';
    selTipo.disabled = false;
    document.getElementById('optCliente').style.display = 'none';
    document.getElementById('f_tipo_hidden').value = 'Empleado';

    document.getElementById('f_nombre').value = '';
    document.getElementById('f_apellido').value = '';
    document.getElementById('f_telefono').value = '';
    document.getElementById('f_rtn').value = '';
    document.getElementById('f_genero').value = 'M';
    document.getElementById('f_sucursal').selectedIndex = 0;
    document.getElementById('f_tipo_emp').selectedIndex = 0;
    document.getElementById('f_estado_emp').selectedIndex = 0;

    toggleCamposPersona();
    document.getElementById('userModal').style.display = 'flex';
}

function abrirModalEditar(btn) {
    const id = btn.dataset.id;
    const tipo = btn.dataset.tipo;

    document.getElementById('modalTitle').textContent = 'Editar Usuario #' + id;
    document.getElementById('userForm').action = '/usuarios/editar/' + id;
    document.getElementById('f_correo').value = btn.dataset.correo;
    document.getElementById('f_rol').value = btn.dataset.rol;
    document.getElementById('f_estado').value = btn.dataset.estado;
    document.getElementById('f_pass').value = '';
    document.getElementById('f_pass').required = false;
    document.getElementById('passHint').textContent = '(Dejar vacío para no cambiarla)';

    const selTipo = document.getElementById('f_tipo_persona');
    document.getElementById('optCliente').style.display = (tipo === 'Cliente') ? 'block' : 'none';
    selTipo.value = tipo;
    selTipo.disabled = (tipo === 'Cliente');
    document.getElementById('f_tipo_hidden').value = tipo;

    document.getElementById('f_nombre').value = btn.dataset.nombre;
    document.getElementById('f_apellido').value = btn.dataset.apellido;
    document.getElementById('f_telefono').value = btn.dataset.telefono;
    document.getElementById('f_rtn').value = btn.dataset.rtn;
    document.getElementById('f_genero').value = btn.dataset.genero || 'M';
    document.getElementById('f_sucursal').value = btn.dataset.sucursal;
    document.getElementById('f_tipo_emp').value = btn.dataset.tipoemp;
    document.getElementById('f_estado_emp').value = btn.dataset.estadoemp;

    toggleCamposPersona();
    document.getElementById('userModal').style.display = 'flex';
}

function sincronizarTipo() {
    document.getElementById('f_tipo_hidden').value = document.getElementById('f_tipo_persona').value;
    toggleCamposPersona();
}

function cerrarModal() {
    document.getElementById('userModal').style.display = 'none';
}

window.addEventListener('click', function(e) {
    const modal = document.getElementById('userModal');
    if (e.target === modal) {
        cerrarModal();
    }
});
</script>
"""


def render_login_view(error: str = ""):
    error_box = f"""
    <div style="background: rgba(255, 69, 58, 0.12); border: 1px solid rgba(255, 69, 58, 0.3); color: #ff6961; padding: 12px; border-radius: 12px; font-size: 13px; margin-bottom: 20px;">
        {html.escape(error)}
    </div>
    """ if error else ""

    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Iniciar Sesión</title>
        <style>
            {APPLE_STYLE}
            body {{ display: flex; align-items: center; justify-content: center; }}
            .card {{
                width: 100%; max-width: 410px;
                background: var(--surface-glass);
                backdrop-filter: blur(40px) saturate(190%);
                border: 1px solid var(--border);
                border-radius: 28px;
                padding: 42px 36px;
                box-shadow: 0 30px 60px rgba(0,0,0,0.5);
            }}
            h1 {{ font-size: 28px; font-weight: 600; letter-spacing: -0.03em; margin-bottom: 24px; }}
            label {{ display: block; font-size: 13px; color: var(--text-secondary); margin-bottom: 8px; }}
            input {{
                width: 100%; background: rgba(255, 255, 255, 0.04);
                border: 1px solid var(--border); border-radius: 14px;
                padding: 13px 16px; font-size: 15px; color: #fff; outline: none; margin-bottom: 20px;
            }}
            input:focus {{ border-color: var(--border-focus); box-shadow: 0 0 0 3px rgba(255,255,255,0.1); }}
        </style>
    </head>
    <body>
        <div class="card">
            <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.1em; color: var(--accent-blue); margin-bottom: 12px; font-weight: 600;">
                Sistema rentaCar
            </div>
            <h1>Iniciar Sesión</h1>
            {error_box}
            <form action="/login" method="post">
                <label>Correo de Acceso</label>
                <input type="text" name="username" placeholder="usuario@gmail.com" required>

                <label>Contraseña</label>
                <input type="password" name="password" placeholder="••••••••" required>

                <button type="submit" class="btn" style="width: 100%; justify-content: center; padding: 14px;">
                    Entrar al Sistema
                </button>
            </form>
        </div>
    </body>
    </html>
    """


def render_dashboard_view(metrics):
    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>rentaCar Panel</title>
        <style>
            {APPLE_STYLE}
            .container {{ max-width: 1150px; margin: 0 auto; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 18px; margin-bottom: 30px; }}
            .kpi-card {{
                background: var(--surface-glass); backdrop-filter: blur(30px);
                border: 1px solid var(--border); border-radius: 22px; padding: 24px;
            }}
            .kpi-title {{ font-size: 13px; color: var(--text-secondary); font-weight: 500; margin-bottom: 6px; }}
            .kpi-val {{ font-size: 34px; font-weight: 600; letter-spacing: -0.03em; }}
            .kpi-badge {{ font-size: 12px; color: var(--accent-green); background: rgba(48,209,88,0.12); padding: 3px 10px; border-radius: 980px; display: inline-block; margin-top: 8px; font-weight: 600; }}

            .banner {{
                background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
                border: 1px solid var(--border); border-radius: 24px; padding: 32px;
                display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 20px;
            }}
        </style>
    </head>
    <body>
        <nav class="navbar">
            <div class="brand"> rentaCar</div>
            <div class="nav-links">
                <a href="/dashboard" class="nav-link active">Dashboard</a>
                <a href="/usuarios" class="nav-link">Usuarios</a>
                <a href="/" class="nav-link logout">Salir</a>
            </div>
        </nav>

        <div class="container">
            <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 30px;">
                <div>
                    <h1 style="font-size: 32px; font-weight: 600; letter-spacing: -0.03em;">Panel de Control</h1>
                    <p style="color: var(--text-secondary); font-size: 14px;">Métricas <code>rentaCar</code></p>
                </div>
                <a href="/usuarios" class="btn btn-secondary">Ver Usuarios Registrados →</a>
            </div>

            <div class="grid">
                <div class="kpi-card">
                    <div class="kpi-title">Vehículos Registrados</div>
                    <div class="kpi-val">{metrics.get('vehiculos', 0)}</div>
                    <span class="kpi-badge">Flota Activa</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-title">Sucursales Operativas</div>
                    <div class="kpi-val">{metrics.get('sucursales', 0)}</div>
                    <span class="kpi-badge">Ciudades</span>
                </div>
                
            </div>

            <div class="banner">
                <div>
                    <h3 style="font-size: 20px; font-weight: 600; margin-bottom: 6px;">rentaCar</h3>
                    <p style="color: var(--text-secondary); font-size: 14px;">Gestión de Usuarios y Accesos</p>
                </div>
                <a href="/usuarios" class="btn">Usuarios</a>
            </div>
        </div>
    </body>
    </html>
    """


def render_users_view(usuarios, db_online: bool, catalogos: dict, msg: str = "", err: str = ""):
    alert_html = ""
    if not db_online:
        alert_html += """
        <div style="background: rgba(255, 214, 10, 0.12); border: 1px solid rgba(255, 214, 10, 0.3); color: #ffd60a; padding: 14px 20px; border-radius: 16px; margin-bottom: 18px; font-size: 13px;">
            Sin conexión con la base de datos.
        </div>"""
    if msg:
        alert_html += f"""
        <div style="background: rgba(48, 209, 88, 0.12); border: 1px solid rgba(48, 209, 88, 0.3); color: #30d158; padding: 14px 20px; border-radius: 16px; margin-bottom: 18px; font-size: 13px;">
            {html.escape(msg)}
        </div>"""
    if err:
        alert_html += f"""
        <div style="background: rgba(255, 69, 58, 0.12); border: 1px solid rgba(255, 69, 58, 0.3); color: #ff6961; padding: 14px 20px; border-radius: 16px; margin-bottom: 18px; font-size: 13px;">
            {html.escape(err)}
        </div>"""

    opts_roles = "".join(
        f'<option value="{r["id_Rol"]}">{html.escape(str(r["nombre_Rol"]))}</option>'
        for r in catalogos.get("roles", [])
    )
    opts_estados = "".join(
        f'<option value="{e["id_Estado_Usuario"]}">{html.escape(str(e["nombre_Estado"]))}</option>'
        for e in catalogos.get("estados", [])
    )
    opts_sucursales = "".join(
        f'<option value="{s["id_Sucursal"]}">{html.escape(str(s["nombre_Sucursal"]))}</option>'
        for s in catalogos.get("sucursales", [])
    )
    opts_tipos_emp = "".join(
        f'<option value="{t["id_Tipo_Empleado"]}">{html.escape(str(t["nombre_Tipo_Empleado"]))}</option>'
        for t in catalogos.get("tipos_emp", [])
    )
    opts_estados_emp = "".join(
        f'<option value="{ee["id_Estado_Empleado"]}">{html.escape(str(ee["nombre_Estado_Empleado"]))}</option>'
        for ee in catalogos.get("estados_emp", [])
    )

    filas = ""
    if not usuarios:
        filas = """
        <tr>
            <td colspan="7" style="text-align: center; padding: 48px 20px; color: var(--text-secondary);">
                <div style="font-size: 15px; font-weight: 600; color: #fff;">No hay usuarios registrados</div>
            </td>
        </tr>"""
    else:
        for u in usuarios:
            uid = u.get("id_Usuario")
            estado = str(u.get("estado", "Activo"))
            badge_color = (
                "rgba(48,209,88,0.12); color: #30d158;"
                if estado == "Activo"
                else "rgba(255,69,58,0.12); color: #ff6961;"
            )
            tipo_persona = str(u.get("tipo_persona", "Acceso Sistema"))
            chip_tipo = (
                "background: rgba(41,151,255,0.15); color: #2997ff;"
                if tipo_persona == "Empleado"
                else "background: rgba(255,255,255,0.07); color: #fff;"
            )
            correo_esc = html.escape(str(u.get("correo_Acceso", "")), quote=True)
            tel_display = u.get("telefono") or "N/D"

            filas += f"""
            <tr>
                <td style="font-weight: 600; color: var(--text-secondary);">#{uid}</td>
                <td>
                    <div style="font-weight: 600; color: #fff;">{html.escape(str(u.get('nombre_completo', '')))}</div>
                    <div style="font-size: 12px; color: var(--text-secondary);">{correo_esc}</div>
                </td>
                <td><span style="font-size: 12px; padding: 4px 10px; border-radius: 6px; {chip_tipo}">{html.escape(tipo_persona)}</span></td>
                <td style="color: #fff; font-size: 13px;">{html.escape(str(u.get('rol', '')))}</td>
                <td><span style="font-size: 12px; padding: 4px 12px; border-radius: 980px; {badge_color}">● {html.escape(estado)}</span></td>
                <td style="color: var(--text-secondary); font-size: 13px;">{html.escape(str(tel_display))}</td>
                <td>
                    <div style="display: flex; gap: 8px;">
                        <button type="button" class="btn-sm btn-edit"
                            data-id="{uid}"
                            data-correo="{correo_esc}"
                            data-rol="{u.get('id_Rol', '')}"
                            data-estado="{u.get('id_Estado_Usuario', '')}"
                            data-tipo="{html.escape(tipo_persona, quote=True)}"
                            data-nombre="{html.escape(str(u.get('primer_nombre', '')), quote=True)}"
                            data-apellido="{html.escape(str(u.get('primer_apellido', '')), quote=True)}"
                            data-telefono="{html.escape(str(u.get('telefono', '')), quote=True)}"
                            data-rtn="{html.escape(str(u.get('rtn', '')), quote=True)}"
                            data-genero="{html.escape(str(u.get('genero', 'M')), quote=True)}"
                            data-sucursal="{u.get('id_Sucursal', 1)}"
                            data-tipoemp="{u.get('id_Tipo_Empleado', 1)}"
                            data-estadoemp="{u.get('id_Estado_Empleado', 1)}"
                            onclick="abrirModalEditar(this)">Editar</button>
                        <form action="/usuarios/eliminar/{uid}" method="post" onsubmit="return confirm('¿Eliminar al usuario #{uid}?');">
                            <button type="submit" class="btn-sm btn-del">Eliminar</button>
                        </form>
                    </div>
                </td>
            </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Usuarios</title>
        <style>
            {APPLE_STYLE}
            {USERS_MODAL_STYLE}
            .container {{ max-width: 1150px; margin: 0 auto; }}
            .table-card {{
                background: var(--surface-glass); backdrop-filter: blur(40px);
                border: 1px solid var(--border); border-radius: 24px; overflow: hidden;
            }}
            table {{ width: 100%; border-collapse: collapse; text-align: left; }}
            th {{
                background: rgba(255, 255, 255, 0.03); padding: 16px 20px;
                color: var(--text-secondary); font-size: 12px; text-transform: uppercase;
                letter-spacing: 0.05em; border-bottom: 1px solid var(--border);
            }}
            td {{ padding: 18px 20px; border-bottom: 1px solid rgba(255, 255, 255, 0.05); vertical-align: middle; }}
            tbody tr:hover {{ background: var(--surface-hover); }}
        </style>
    </head>
    <body>
        <nav class="navbar">
            <div class="brand"> rentaCar</div>
            <div class="nav-links">
                <a href="/dashboard" class="nav-link">Dashboard</a>
                <a href="/usuarios" class="nav-link active">Usuarios</a>
                <a href="/" class="nav-link logout">Salir</a>
            </div>
        </nav>

        <div class="container">
            {alert_html}
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; gap: 12px; flex-wrap: wrap;">
                <div>
                    <h1 style="font-size: 28px; font-weight: 600; letter-spacing: -0.02em;">Usuarios</h1>
                </div>
                <div style="display: flex; gap: 10px;">
                    <button type="button" class="btn" onclick="abrirModalCrear()">+ Nuevo Usuario</button>
                    <a href="/dashboard" class="btn btn-secondary">← Volver al Dashboard</a>
                </div>
            </div>

            <div class="table-card">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Usuario / Correo</th>
                            <th>Tipo</th>
                            <th>Rol</th>
                            <th>Estado</th>
                            <th>Teléfono</th>
                            <th>Acciones</th>
                        </tr>
                    </thead>
                    <tbody>{filas}</tbody>
                </table>
            </div>
        </div>

        <div id="userModal" class="modal-backdrop">
            <div class="modal-card">
                <h2 id="modalTitle" style="font-size: 20px; margin-bottom: 16px;">Nuevo Usuario</h2>
                <form id="userForm" action="/usuarios/crear" method="post">
                    <input type="hidden" id="f_tipo_hidden" name="tipo_persona" value="Empleado">

                    <div class="form-grid">
                        <div class="form-full">
                            <label>Tipo de Registro</label>
                            <select id="f_tipo_persona" onchange="sincronizarTipo()">
                                <option value="Empleado">Empleado</option>
                                <option value="Acceso Sistema">Solo Acceso Sistema</option>
                                <option id="optCliente" value="Cliente" style="display:none;">Cliente</option>
                            </select>
                        </div>

                        <div class="form-full">
                            <label>Correo de Acceso</label>
                            <input id="f_correo" type="email" name="correo" required placeholder="usuario@gmail.com">
                        </div>

                        <div>
                            <label>Rol</label>
                            <select id="f_rol" name="id_rol" required>{opts_roles}</select>
                        </div>

                        <div>
                            <label>Estado de Usuario</label>
                            <select id="f_estado" name="id_estado" required>{opts_estados}</select>
                        </div>

                        <div class="form-full">
                            <label>Contraseña <span id="passHint" style="font-size: 11px;"></span></label>
                            <input id="f_pass" type="password" name="password" placeholder="••••••••">
                        </div>
                    </div>

                    <div id="bloqueDatosPersona" class="form-grid" style="margin-top: 8px;">
                        <div>
                            <label>Primer Nombre</label>
                            <input id="f_nombre" type="text" name="primer_nombre" placeholder="Carlos">
                        </div>
                        <div>
                            <label>Primer Apellido</label>
                            <input id="f_apellido" type="text" name="primer_apellido" placeholder="Mendoza">
                        </div>
                        <div class="form-full">
                            <label>Teléfono</label>
                            <input id="f_telefono" type="text" name="telefono" placeholder="+504 9988-7766">
                        </div>
                    </div>

                    <div id="bloqueEmpleado" class="form-grid" style="margin-top: 8px;">
                        <div>
                            <label>RTN</label>
                            <input id="f_rtn" type="text" name="rtn" placeholder="08011990123456">
                        </div>
                        <div>
                            <label>Género</label>
                            <select id="f_genero" name="genero">
                                <option value="M">Masculino</option>
                                <option value="F">Femenino</option>
                            </select>
                        </div>
                        <div class="form-full">
                            <label>Sucursal</label>
                            <select id="f_sucursal" name="id_sucursal">{opts_sucursales}</select>
                        </div>
                        <div>
                            <label>Cargo / Tipo Empleado</label>
                            <select id="f_tipo_emp" name="id_tipo_emp">{opts_tipos_emp}</select>
                        </div>
                        <div>
                            <label>Estado Empleado</label>
                            <select id="f_estado_emp" name="id_estado_emp">{opts_estados_emp}</select>
                        </div>
                    </div>

                    <div style="display: flex; gap: 10px; justify-content: flex-end; margin-top: 22px;">
                        <button type="button" class="btn btn-secondary" onclick="cerrarModal()">Cancelar</button>
                        <button type="submit" class="btn">Guardar</button>
                    </div>
                </form>
            </div>
        </div>
        {USERS_MODAL_SCRIPT}
    </body>
    </html>
    """


async def show_login(request):
    return HTMLResponse(render_login_view())


async def process_login(request):
    form = await request.form()
    correo = form.get("username", "").strip()
    password = form.get("password", "").strip()

    if not correo or not password:
        return HTMLResponse(render_login_view(error="Por favor ingresa tu correo y contraseña."), status_code=400)

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            query = """
            SELECT u.id_Usuario, u.correo_Acceso, u.contrasena_Hash, eu.nombre_Estado AS estado
            FROM Usuarios u
            INNER JOIN Estados_Usuario eu ON u.id_Estado_Usuario = eu.id_Estado_Usuario
            WHERE u.correo_Acceso = %s
            """
            cur.execute(query, (correo,))
            user_row = cur.fetchone()
        conn.close()

        if user_row:
            if user_row.get("estado") != "Activo":
                return HTMLResponse(render_login_view(error="La cuenta existe pero no se encuentra activa."), status_code=403)

            hash_guardado = user_row.get("contrasena_Hash") or ""
            pass_sha256 = hashlib.sha256(password.encode("utf-8")).hexdigest()

            if hash_guardado == password or hash_guardado.lower() == pass_sha256.lower():
                return RedirectResponse(url="/dashboard", status_code=303)
    except Exception as e:
        return HTMLResponse(render_login_view(error=f"Error de conexión con la base de datos: {e}"), status_code=500)

    return HTMLResponse(render_login_view(error="Correo o contraseña incorrectos."), status_code=401)


async def show_dashboard(request):
    _, metrics, _ = consultar_usuarios_rentacar()
    return HTMLResponse(render_dashboard_view(metrics))


async def show_usuarios(request):
    usuarios, _, db_online = consultar_usuarios_rentacar()
    catalogos = obtener_catalogos_usuarios()
    msg = request.query_params.get("msg", "")
    err = request.query_params.get("err", "")
    return HTMLResponse(render_users_view(usuarios, db_online, catalogos, msg, err))


async def crear_usuario(request):
    form = await request.form()
    tipo_persona = form.get("tipo_persona", "Empleado")
    correo = form.get("correo", "").strip()
    password = form.get("password", "").strip()
    id_rol = form.get("id_rol")
    id_estado = form.get("id_estado")

    if not correo or not password or not id_rol or not id_estado:
        return RedirectResponse(url=f"/usuarios?err={quote('Correo, contraseña, rol y estado son obligatorios.')}", status_code=303)

    pass_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    conn = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario)
                VALUES (%s, %s, %s, %s)
                """,
                (id_rol, correo, pass_hash, id_estado),
            )
            nuevo_id_usuario = cur.lastrowid

            if tipo_persona == "Empleado":
                primer_nombre = form.get("primer_nombre", "").strip()
                primer_apellido = form.get("primer_apellido", "").strip()
                telefono = form.get("telefono", "").strip()
                rtn = form.get("rtn", "").strip()
                genero = form.get("genero", "M").strip()
                id_sucursal = form.get("id_sucursal")
                id_tipo_emp = form.get("id_tipo_emp")
                id_estado_emp = form.get("id_estado_emp")

                if not primer_nombre or not primer_apellido or not telefono or not rtn:
                    conn.rollback()
                    return RedirectResponse(
                        url=f"/usuarios?err={quote('Para Empleado debes llenar nombre, apellido, teléfono y RTN.')}",
                        status_code=303,
                    )

                cur.execute(
                    """
                    INSERT INTO Empleados (
                        id_Usuario, id_Sucursal, id_Tipo_Empleado, id_Estado_Empleado,
                        rtn, primer_Nombre, primer_Apellido, genero, telefono, correo
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        nuevo_id_usuario, id_sucursal, id_tipo_emp, id_estado_emp,
                        rtn, primer_nombre, primer_apellido, genero, telefono, correo,
                    ),
                )

        conn.commit()
        return RedirectResponse(url=f"/usuarios?msg={quote('Usuario creado correctamente.')}", status_code=303)
    except pymysql.err.IntegrityError as e:
        if conn:
            conn.rollback()
        return RedirectResponse(url=f"/usuarios?err={quote(f'Dato duplicado o inválido: {e}')}", status_code=303)
    except Exception as e:
        if conn:
            conn.rollback()
        return RedirectResponse(url=f"/usuarios?err={quote(f'No se pudo crear: {e}')}", status_code=303)
    finally:
        if conn:
            conn.close()


async def editar_usuario(request):
    id_usuario = request.path_params["id_usuario"]
    form = await request.form()
    tipo_persona = form.get("tipo_persona", "Acceso Sistema")
    correo = form.get("correo", "").strip()
    password = form.get("password", "").strip()
    id_rol = form.get("id_rol")
    id_estado = form.get("id_estado")

    if not correo or not id_rol or not id_estado:
        return RedirectResponse(url=f"/usuarios?err={quote('Correo, rol y estado son obligatorios.')}", status_code=303)

    conn = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            if password:
                pass_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
                cur.execute(
                    """
                    UPDATE Usuarios
                    SET correo_Acceso = %s, id_Rol = %s, id_Estado_Usuario = %s, contrasena_Hash = %s
                    WHERE id_Usuario = %s
                    """,
                    (correo, id_rol, id_estado, pass_hash, id_usuario),
                )
            else:
                cur.execute(
                    """
                    UPDATE Usuarios
                    SET correo_Acceso = %s, id_Rol = %s, id_Estado_Usuario = %s
                    WHERE id_Usuario = %s
                    """,
                    (correo, id_rol, id_estado, id_usuario),
                )

            primer_nombre = form.get("primer_nombre", "").strip()
            primer_apellido = form.get("primer_apellido", "").strip()
            telefono = form.get("telefono", "").strip()

            cur.execute("SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s", (id_usuario,))
            emp = cur.fetchone()
            cur.execute("SELECT id_Cliente FROM Clientes WHERE id_Usuario = %s", (id_usuario,))
            cli = cur.fetchone()

            if tipo_persona == "Empleado":
                rtn = form.get("rtn", "").strip()
                genero = form.get("genero", "M").strip()
                id_sucursal = form.get("id_sucursal")
                id_tipo_emp = form.get("id_tipo_emp")
                id_estado_emp = form.get("id_estado_emp")

                if emp:
                    cur.execute(
                        """
                        UPDATE Empleados
                        SET id_Sucursal = %s, id_Tipo_Empleado = %s, id_Estado_Empleado = %s,
                            rtn = %s, primer_Nombre = %s, primer_Apellido = %s,
                            genero = %s, telefono = %s, correo = %s
                        WHERE id_Usuario = %s
                        """,
                        (
                            id_sucursal, id_tipo_emp, id_estado_emp,
                            rtn, primer_nombre, primer_apellido,
                            genero, telefono, correo, id_usuario,
                        ),
                    )
                else:
                    cur.execute(
                        """
                        INSERT INTO Empleados (
                            id_Usuario, id_Sucursal, id_Tipo_Empleado, id_Estado_Empleado,
                            rtn, primer_Nombre, primer_Apellido, genero, telefono, correo
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            id_usuario, id_sucursal, id_tipo_emp, id_estado_emp,
                            rtn, primer_nombre, primer_apellido, genero, telefono, correo,
                        ),
                    )
            elif tipo_persona == "Cliente" and cli:
                cur.execute(
                    """
                    UPDATE Clientes
                    SET primer_Nombre = %s, primer_Apellido = %s, telefono = %s
                    WHERE id_Usuario = %s
                    """,
                    (primer_nombre, primer_apellido, telefono, id_usuario),
                )

        conn.commit()
        return RedirectResponse(url=f"/usuarios?msg={quote('Usuario actualizado correctamente.')}", status_code=303)
    except pymysql.err.IntegrityError as e:
        if conn:
            conn.rollback()
        return RedirectResponse(url=f"/usuarios?err={quote(f'Dato duplicado o inválido: {e}')}", status_code=303)
    except Exception as e:
        if conn:
            conn.rollback()
        return RedirectResponse(url=f"/usuarios?err={quote(f'No se pudo actualizar: {e}')}", status_code=303)
    finally:
        if conn:
            conn.close()


async def eliminar_usuario(request):
    id_usuario = request.path_params["id_usuario"]
    conn = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Empleados WHERE id_Usuario = %s", (id_usuario,))
            cur.execute("DELETE FROM Usuarios WHERE id_Usuario = %s", (id_usuario,))
        conn.commit()
        return RedirectResponse(url=f"/usuarios?msg={quote('Usuario eliminado.')}", status_code=303)
    except pymysql.err.IntegrityError:
        if conn:
            conn.rollback()
        return RedirectResponse(
            url=f"/usuarios?err={quote('No se puede eliminar porque tiene registros asociados (Cliente, Contratos o Reservas). Edítalo y cámbialo a Inactivo.')}",
            status_code=303,
        )
    except Exception as e:
        if conn:
            conn.rollback()
        return RedirectResponse(url=f"/usuarios?err={quote(f'Error al eliminar: {e}')}", status_code=303)
    finally:
        if conn:
            conn.close()


routes = [
    Route("/", endpoint=show_login, methods=["GET"]),
    Route("/login", endpoint=process_login, methods=["POST"]),
    Route("/dashboard", endpoint=show_dashboard, methods=["GET"]),
    Route("/usuarios", endpoint=show_usuarios, methods=["GET"]),
    Route("/usuarios/crear", endpoint=crear_usuario, methods=["POST"]),
    Route("/usuarios/editar/{id_usuario:int}", endpoint=editar_usuario, methods=["POST"]),
    Route("/usuarios/eliminar/{id_usuario:int}", endpoint=eliminar_usuario, methods=["POST"]),
]

app = Starlette(debug=True, routes=routes)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)