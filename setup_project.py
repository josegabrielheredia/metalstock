import os

estructura = {
    "app.py": """from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def conectar_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = conectar_db()
    materiales = conn.execute("SELECT * FROM materiales").fetchall()
    conn.close()
    return render_template("index.html", materiales=materiales)

@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        nombre = request.form["nombre"]
        tipo = request.form["tipo"]
        cantidad = request.form["cantidad"]

        conn = conectar_db()
        conn.execute(
            "INSERT INTO materiales (nombre, tipo, cantidad) VALUES (?, ?, ?)",
            (nombre, tipo, cantidad),
        )
        conn.commit()
        conn.close()
        return redirect("/")

    return render_template("agregar.html")

if __name__ == "__main__":
    app.run(debug=True)
""",

    "requirements.txt": "flask\npytest\n",

    "templates/index.html": """<!DOCTYPE html>
<html>
<head>
    <title>MetalStock</title>
</head>
<body>
    <h1>Inventario MetalStock</h1>
    <a href="/agregar">Agregar Material</a>
    <ul>
        {% for material in materiales %}
            <li>
                {{ material.nombre }} - {{ material.tipo }} - Cantidad: {{ material.cantidad }}
            </li>
        {% endfor %}
    </ul>
</body>
</html>
""",

    "templates/agregar.html": """<!DOCTYPE html>
<html>
<head>
    <title>Agregar Material</title>
</head>
<body>
    <h1>Agregar Material</h1>
    <form method="POST">
        Nombre: <input type="text" name="nombre"><br>
        Tipo: <input type="text" name="tipo"><br>
        Cantidad: <input type="number" name="cantidad"><br>
        <button type="submit">Guardar</button>
    </form>
</body>
</html>
""",

    ".github/workflows/ci.yml": """name: CI Pipeline

on:
  push:
    branches: [ "main" ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Configurar Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Instalar dependencias
        run: |
          pip install -r requirements.txt

      - name: Verificar sintaxis
        run: |
          python -m py_compile app.py
"""
}

for ruta, contenido in estructura.items():
    directorio = os.path.dirname(ruta)
    if directorio and not os.path.exists(directorio):
        os.makedirs(directorio)

    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(contenido)

print("✅ Estructura de MetalStock creada correctamente.")