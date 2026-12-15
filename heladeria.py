from flask import Flask, request, redirect, render_template_string
import mysql.connector
import os

app = Flask(__name__)

# 1. CONEXIÓN A MYSQL (Funciona en XAMPP y luego en Docker)
def conectar_bd():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "heladeria")
    )

# 2. PANTALLA VISUAL (HTML simple)
PAGINA_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Heladería CRUD</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 750px; margin: 30px auto; background: #f4f4f9; }
        h1 { text-align: center; color: #333; }
        .caja { background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }
        input, select, button { padding: 8px; margin: 4px; border: 1px solid #ccc; border-radius: 4px; }
        button { background: #28a745; color: white; border: none; cursor: pointer; }
        table { width: 100%; border-collapse: collapse; background: white; }
        th, td { padding: 10px; border: 1px solid #ddd; text-align: center; }
        th { background: #007bff; color: white; }
        .btn-editar { background: #ffc107; color: black; }
        .btn-borrar { background: #dc3545; color: white; text-decoration: none; padding: 7px 10px; border-radius: 4px; font-size: 13px; }
    </style>
</head>
<body>
    <h1>🍦 Gestión de Heladería</h1>
    
    <!-- FORMULARIO PARA CREAR -->
    <div class="caja">
        <form action="/agregar" method="POST">
            <input type="text" name="sabor" placeholder="Sabor" required>
            <select name="presentacion">
                <option value="Cono">Cono</option>
                <option value="Vaso">Vaso</option>
            </select>
            <input type="number" step="0.01" name="precio" placeholder="Precio (Bs)" required>
            <input type="number" name="stock" placeholder="Stock" required>
            <button type="submit">➕ Agregar</button>
        </form>
    </div>

    <!-- TABLA PARA LEER, EDITAR Y ELIMINAR -->
    <table>
        <tr>
            <th>ID</th>
            <th>Sabor</th>
            <th>Presentación</th>
            <th>Precio (Bs)</th>
            <th>Stock</th>
            <th>Acciones</th>
        </tr>
        {% for h in helados %}
        <tr>
            <form action="/editar/{{ h[0] }}" method="POST">
                <td>{{ h[0] }}</td>
                <td><input type="text" name="sabor" value="{{ h[1] }}" size="12"></td>
                <td><input type="text" name="presentacion" value="{{ h[2] }}" size="8"></td>
                <td><input type="number" step="0.01" name="precio" value="{{ h[3] }}" style="width:70px"></td>
                <td><input type="number" name="stock" value="{{ h[4] }}" style="width:60px"></td>
                <td>
                    <button type="submit" class="btn-editar">💾 Guardar</button>
                    <a href="/eliminar/{{ h[0] }}" class="btn-borrar">🗑️</a>
                </td>
            </form>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

# 3. RUTAS DEL CRUD (Leer, Crear, Actualizar, Eliminar)
@app.route("/")
def inicio():
    bd = conectar_bd()
    cursor = bd.cursor()
    cursor.execute("SELECT * FROM helados")
    lista_helados = cursor.fetchall()
    cursor.close()
    bd.close()
    return render_template_string(PAGINA_HTML, helados=lista_helados)

@app.route("/agregar", methods=["POST"])
def agregar():
    bd = conectar_bd()
    cursor = bd.cursor()
    sql = "INSERT INTO helados (sabor, presentacion, precio, stock) VALUES (%s, %s, %s, %s)"
    datos = (request.form["sabor"], request.form["presentacion"], request.form["precio"], request.form["stock"])
    cursor.execute(sql, datos)
    bd.commit()
    cursor.close()
    bd.close()
    return redirect("/")

@app.route("/editar/<int:id>", methods=["POST"])
def editar(id):
    bd = conectar_bd()
    cursor = bd.cursor()
    sql = "UPDATE helados SET sabor=%s, presentacion=%s, precio=%s, stock=%s WHERE id=%s"
    datos = (request.form["sabor"], request.form["presentacion"], request.form["precio"], request.form["stock"], id)
    cursor.execute(sql, datos)
    bd.commit()
    cursor.close()
    bd.close()
    return redirect("/")

@app.route("/eliminar/<int:id>")
def eliminar(id):
    bd = conectar_bd()
    cursor = bd.cursor()
    cursor.execute("DELETE FROM helados WHERE id=%s", (id,))
    bd.commit()
    cursor.close()
    bd.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
