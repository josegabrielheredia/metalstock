from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "metalstock_secret"

def conectar_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def login_requerido():
    if "usuario" not in session:
        return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = conectar_db()
        user = conn.execute(
            "SELECT * FROM usuarios WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["usuario"] = user["username"]
            session["rol"] = user["rol"]
            return redirect("/")
        else:
            return render_template("login.html", error="Credenciales incorrectas")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def index():
    if "usuario" not in session:
        return redirect("/login")

    buscar = request.args.get("buscar")
    conn = conectar_db()

    if buscar:
        materiales = conn.execute(
            "SELECT * FROM materiales WHERE nombre LIKE ?",
            ('%' + buscar + '%',)
        ).fetchall()
    else:
        materiales = conn.execute("SELECT * FROM materiales").fetchall()

    total_materiales = conn.execute("SELECT COUNT(*) FROM materiales").fetchone()[0]
    total_stock = conn.execute("SELECT SUM(cantidad) FROM materiales").fetchone()[0]
    conn.close()

    return render_template("index.html",
                           materiales=materiales,
                           total_materiales=total_materiales,
                           total_stock=total_stock if total_stock else 0,
                           usuario=session["usuario"],
                           rol=session["rol"])

@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if "usuario" not in session:
        return redirect("/login")

    if request.method == "POST":
        nombre = request.form["nombre"]
        tipo = request.form["tipo"]
        cantidad = request.form["cantidad"]

        conn = conectar_db()
        conn.execute(
            "INSERT INTO materiales (nombre, tipo, cantidad) VALUES (?, ?, ?)",
            (nombre, tipo, cantidad)
        )
        conn.commit()
        conn.close()
        return redirect("/")

    return render_template("agregar.html")

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar_db()

    if request.method == "POST":
        nombre = request.form["nombre"]
        tipo = request.form["tipo"]
        cantidad = request.form["cantidad"]

        conn.execute(
            "UPDATE materiales SET nombre=?, tipo=?, cantidad=? WHERE id=?",
            (nombre, tipo, cantidad, id)
        )
        conn.commit()
        conn.close()
        return redirect("/")

    material = conn.execute(
        "SELECT * FROM materiales WHERE id=?", (id,)
    ).fetchone()
    conn.close()

    return render_template("editar.html", material=material)

@app.route("/eliminar/<int:id>")
def eliminar(id):
    if "usuario" not in session or session["rol"] != "admin":
        return redirect("/")

    conn = conectar_db()
    conn.execute("DELETE FROM materiales WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/movimiento/<int:id>/<tipo>", methods=["POST"])
def movimiento(id, tipo):
    if "usuario" not in session:
        return redirect("/login")

    cantidad = int(request.form["cantidad"])
    conn = conectar_db()

    material = conn.execute(
        "SELECT cantidad FROM materiales WHERE id=?", (id,)
    ).fetchone()

    if tipo == "entrada":
        nueva_cantidad = material["cantidad"] + cantidad
    else:
        if material["cantidad"] < cantidad:
            conn.close()
            return "Stock insuficiente"
        nueva_cantidad = material["cantidad"] - cantidad

    conn.execute(
        "UPDATE materiales SET cantidad=? WHERE id=?",
        (nueva_cantidad, id)
    )

    conn.execute(
        "INSERT INTO movimientos (material_id, tipo_movimiento, cantidad) VALUES (?, ?, ?)",
        (id, tipo, cantidad)
    )

    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/historial")
def historial():
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar_db()
    movimientos = conn.execute("""
        SELECT movimientos.*, materiales.nombre
        FROM movimientos
        JOIN materiales ON movimientos.material_id = materiales.id
        ORDER BY fecha DESC
    """).fetchall()
    conn.close()

    return render_template("historial.html", movimientos=movimientos)

@app.route("/usuarios")
def usuarios():
    if "usuario" not in session or session["rol"] != "admin":
        return redirect("/")

    conn = conectar_db()
    lista = conn.execute("SELECT * FROM usuarios").fetchall()
    conn.close()
    return render_template("usuarios.html", usuarios=lista)

@app.route("/crear_usuario", methods=["POST"])
def crear_usuario():
    if "usuario" not in session or session["rol"] != "admin":
        return redirect("/")

    username = request.form["username"]
    password = request.form["password"]
    rol = request.form["rol"]

    conn = conectar_db()
    conn.execute(
        "INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
        (username, password, rol)
    )
    conn.commit()
    conn.close()

    return redirect("/usuarios")

@app.route("/eliminar_usuario/<int:id>")
def eliminar_usuario(id):
    if "usuario" not in session or session["rol"] != "admin":
        return redirect("/")

    conn = conectar_db()
    conn.execute("DELETE FROM usuarios WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/usuarios")

# 🔥 SIEMPRE AL FINAL
if __name__ == "__main__":
    app.run(debug=True)