from starlette.applications import Starlette
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route
import uvicorn
try:
    import pymysql
    import pymysql.cursors
except ImportError:
    pymysql = None

DB_CONFIG = {
    "host": "localhost",
    "user": "root",       
    "password": "0309.Rocio",        
    "database": "rentacar", 
    "port": 3306,
    "cursorclass": pymysql.cursors.DictCursor if pymysql else None
}

def consultar_usuarios_rentacar():
    try:
        connection = pymysql.connect(**DB_CONFIG)
        query = """
        SELECT 
            u.id_Usuario,
            u.correo_Acceso,
            r.nombre_Rol AS rol,
            eu.nombre_Estado AS estado,
            COALESCE(
                CONCAT(e.primer_Nombre, ' ', e.primer_Apellido),
                CONCAT(c.primer_Nombre, ' ', c.primer_Apellido),
                'Usuario del Sistema'
            ) AS nombre_completo,
            COALESCE(e.telefono, c.telefono, 'N/D') AS telefono,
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
            
            # Contar métricas rápidas de tu base de datos
            cursor.execute("SELECT COUNT(*) AS total FROM Vehiculos")
            total_vehiculos = cursor.fetchone().get("total", 0)
            
            cursor.execute("SELECT COUNT(*) AS total FROM Sucursales")
            total_sucursales = cursor.fetchone().get("total", 0)
            
        connection.close()
        return usuarios, {"vehiculos": total_vehiculos, "sucursales": total_sucursales}, True
    except Exception as err:
        return [], {"vehiculos": 0, "sucursales": 0}, False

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


def render_login_view(error: str = ""):
    error_box = f'''
    <div style="background: rgba(255, 69, 58, 0.12); border: 1px solid rgba(255, 69, 58, 0.3); color: #ff6961; padding: 12px; border-radius: 12px; font-size: 13px; margin-bottom: 20px;">
        {error}
    </div>
    ''' if error else ""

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
            h1 {{ font-size: 28px; font-weight: 600; letter-spacing: -0.03em; margin-bottom: 6px; }}
            .sub {{ font-size: 14px; color: var(--text-secondary); margin-bottom: 26px; }}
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
        <title>rentaCar Planel</title>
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
                    <span class="kpi-badge">Vehiculos Activa</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-title">Sucursales Operativas</div>
                    <div class="kpi-val">{metrics.get('sucursales', 0)}</div>
                    <span class="kpi-badge">Ciudades</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-title">Contratos de Renta</div>
                    <div class="kpi-val">18</div>
                    <span class="kpi-badge">En Curso</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-title">Disponibilidad</div>
                    <div class="kpi-val">94.8%</div>
                    <span class="kpi-badge">Óptimo</span>
                </div>
            </div>

            <div class="banner">
                <div>
                    <div style="font-size: 12px; color: var(--accent-blue); font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">
                       
                    </div>
                    <h3 style="font-size: 20px; font-weight: 600; margin-bottom: 6px;">rentaCar</h3>
                    <p style="color: var(--text-secondary); font-size: 14px;">Gestiones</p>
                </div>
                <a href="/usuarios" class="btn">Usuarios</a>
            </div>
        </div>
    </body>
    </html>
    """

def render_users_view(usuarios, db_online: bool):
    alert_html = "" if db_online else """
    <div style="background: rgba(255, 214, 10, 0.12); border: 1px solid rgba(255, 214, 10, 0.3); color: #ffd60a; padding: 14px 20px; border-radius: 16px; margin-bottom: 24px; font-size: 13px;">
       
    </div>
    """

    filas = ""
    if not usuarios:
        filas = """
        <tr>
            <td colspan="6" style="text-align: center; padding: 48px 20px; color: var(--text-secondary);">
                <div style="font-size: 28px; margin-bottom: 8px;">👥</div>
                <div style="font-size: 15px; font-weight: 600; color: #fff; margin-bottom: 4px;">No hay usuarios registrados</div>
                
            </td>
        </tr>
        """
    else:
        for u in usuarios:
            estado = u.get("estado", "Activo")
            badge_color = "rgba(48,209,88,0.12); color: #30d158;" if estado == "Activo" else "rgba(255,255,255,0.08); color: #86868b;"

            tipo_persona = u.get("tipo_persona", "Sistema")
            chip_tipo = "background: rgba(41,151,255,0.15); color: #2997ff;" if tipo_persona == "Empleado" else "background: rgba(255,255,255,0.07); color: #fff;"

            filas += f"""
            <tr>
                <td style="font-weight: 600; color: var(--text-secondary);">#{u.get('id_Usuario')}</td>
                <td>
                    <div style="font-weight: 600; color: #fff;">{u.get('nombre_completo')}</div>
                    <div style="font-size: 12px; color: var(--text-secondary);">{u.get('correo_Acceso')}</div>
                </td>
                <td><span style="font-size: 12px; padding: 4px 10px; border-radius: 6px; {chip_tipo}">{tipo_persona}</span></td>
                <td style="color: #fff; font-size: 13px;">{u.get('rol')}</td>
                <td><span style="font-size: 12px; padding: 4px 12px; border-radius: 980px; {badge_color}">● {estado}</span></td>
                <td style="color: var(--text-secondary); font-size: 13px;">{u.get('telefono')}</td>
            </tr>
            """

    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Usuarios</title>
        <style>
            {APPLE_STYLE}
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
            <div class="brand">rentaCar</div>
            <div class="nav-links">
                <a href="/dashboard" class="nav-link">Dashboard</a>
                <a href="/usuarios" class="nav-link active">Usuarios</a>
                <a href="/" class="nav-link logout">Salir</a>
            </div>
        </nav>

        <div class="container">
            {alert_html}
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
                <div>
                    <h1 style="font-size: 28px; font-weight: 600; letter-spacing: -0.02em;">Usuarios</h1>
                    
                </div>
                <a href="/dashboard" class="btn btn-secondary">← Volver al Dashboard</a>
            </div>

            <div class="table-card">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Correo</th>
                            <th>Tipo</th>
                            <th>Rol</th>
                            <th>Estado</th>
                            <th>Teléfono</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filas}
                    </tbody>
                </table>
            </div>
        </div>
    </body>
    </html>
    """

async def show_login(request):
    return HTMLResponse(render_login_view())

import hashlib

async def process_login(request):
    form = await request.form()
    correo = form.get("username", "").strip()
    password = form.get("password", "").strip()

    if not correo or not password:
        return HTMLResponse(render_login_view(error="Por favor ingresa tu correo y contraseña."), status_code=400)

    if pymysql:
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

                if user_row:
                    if user_row.get("estado") != "Activo":
                        conn.close()
                        return HTMLResponse(render_login_view(error="La cuenta existe pero no se encuentra activa."), status_code=403)

                    hash_guardado = user_row.get("contrasena_Hash", "")
                    pass_sha256 = hashlib.sha256(password.encode("utf-8")).hexdigest()

                    if hash_guardado == password or hash_guardado.lower() == pass_sha256.lower():
                        conn.close()
                        return RedirectResponse(url="/dashboard", status_code=303)
            conn.close()
        except Exception as e:
            return HTMLResponse(render_login_view(error=f"Error de conexión con la base de datos: {e}"), status_code=500)

    return HTMLResponse(render_login_view(error="Correo o contraseña incorrectos."), status_code=401)

async def show_dashboard(request):
    _, metrics, _ = consultar_usuarios_rentacar()
    return HTMLResponse(render_dashboard_view(metrics))

async def show_usuarios(request):
    usuarios, _, db_online = consultar_usuarios_rentacar()
    return HTMLResponse(render_users_view(usuarios, db_online))

routes = [
    Route("/", endpoint=show_login, methods=["GET"]),
    Route("/login", endpoint=process_login, methods=["POST"]),
    Route("/dashboard", endpoint=show_dashboard, methods=["GET"]),
    Route("/usuarios", endpoint=show_usuarios, methods=["GET"]),
]

app = Starlette(debug=True, routes=routes)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)