from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
    send_from_directory,
)
import sqlite3
import hashlib
import random
import string
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
IMAGE_DIR = os.path.join(BASE_DIR, "images")

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change_this_secret")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )""")

    c.execute("""CREATE TABLE IF NOT EXISTS products (
            id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
            name_produto TEXT NOT NULL,
            tipo_produto TEXT,
            categoria_produto TEXT,
            observacao_produto TEXT,
            estoque_minimo INTEGER,
            data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
        )""")

    c.execute("""CREATE TABLE IF NOT EXISTS movements (
            id_mov INTEGER PRIMARY KEY AUTOINCREMENT,
            id_produto INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            observacao TEXT,
            usuario TEXT,
            data_mov DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(id_produto) REFERENCES products(id_produto)
        )""")

    c.execute("""CREATE TABLE IF NOT EXISTS recibos (
            id_recibo INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_recibo TEXT,
            produto TEXT,
            quantidade INTEGER,
            usuario TEXT,
            recebedor TEXT,
            observacao TEXT,
            data TEXT
        )""")

    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def generate_random_password(length: int = 10) -> str:
    characters = string.ascii_letters + string.digits + "!@#$%"
    return "".join(random.choice(characters) for _ in range(length))


def login_user(identifier: str, password: str) -> bool:
    hashed = hash_password(password)
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM users WHERE (lower(username)=? OR lower(email)=?) AND password=?",
        (identifier.strip().lower(), identifier.strip().lower(), hashed),
    )
    user = c.fetchone()
    conn.close()
    return user is not None


def register_user(username: str, email: str, password: str):
    conn = get_db_connection()
    c = conn.cursor()
    try:
        hashed = hash_password(password)
        c.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username.strip(), email.strip().lower(), hashed),
        )
        conn.commit()
        return True, "Cadastro realizado com sucesso!"
    except sqlite3.IntegrityError:
        return False, "Usuário ou email já cadastrado."
    finally:
        conn.close()


def reset_password(email: str):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE lower(email)=?", (email.strip().lower(),))
    user = c.fetchone()
    if not user:
        conn.close()
        return False, "Email não encontrado."

    new_pass = generate_random_password()
    hashed = hash_password(new_pass)
    c.execute(
        "UPDATE users SET password=? WHERE lower(email)=?",
        (hashed, email.strip().lower()),
    )
    conn.commit()
    conn.close()

    return True, new_pass


def get_estoque(id_produto: int) -> int:
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN tipo = 'entrada' THEN quantidade ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN tipo = 'saida' THEN quantidade ELSE 0 END), 0)
        FROM movements WHERE id_produto = ?
        """,
        (id_produto,),
    )
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped_view(**kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


@app.route("/images/<path:filename>")
def images(filename):
    return send_from_directory(IMAGE_DIR, filename)


@app.route("/")
def index():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        if login_user(identifier, password):
            session["logged_in"] = True
            session["username"] = identifier.strip()
            flash("Login realizado com sucesso.", "success")
            return redirect(url_for("dashboard"))
        flash("Usuário/Email ou senha incorretos.", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("Todos os campos são obrigatórios.", "warning")
        elif password != confirm_password:
            flash("As senhas não coincidem.", "warning")
        elif len(password) < 8:
            flash("A senha deve ter no mínimo 8 caracteres.", "warning")
        else:
            success, message = register_user(username, email, password)
            flash(message, "success" if success else "danger")
            if success:
                return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/reset", methods=["GET", "POST"])
def reset():
    if request.method == "POST":
        email = request.form.get("email", "")
        if not email:
            flash("Informe o email cadastrado.", "warning")
        else:
            success, result = reset_password(email)
            if success:
                flash(
                    "Senha redefinida com sucesso. Use a nova senha abaixo e altere-a depois.",
                    "success",
                )
                flash(f"Nova senha temporária: {result}", "info")
            else:
                flash(result, "danger")

    return render_template("reset_password.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Você saiu da sessão.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM products")
    products_count = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM movements")
    movements_count = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users")
    users_count = c.fetchone()[0]
    conn.close()

    return render_template(
        "dashboard.html",
        products_count=products_count,
        movements_count=movements_count,
        users_count=users_count,
    )


@app.route("/products", methods=["GET", "POST"])
@login_required
def products():
    conn = get_db_connection()
    c = conn.cursor()
    if request.method == "POST":
        name_produto = request.form.get("name_produto", "")
        tipo_produto = request.form.get("tipo_produto", "")
        categoria_produto = request.form.get("categoria_produto", "")
        estoque_minimo = request.form.get("estoque_minimo", "0")
        observacao_produto = request.form.get("observacao_produto", "")

        if not name_produto or not tipo_produto or not categoria_produto:
            flash("Preencha nome, tipo e categoria do produto.", "warning")
        else:
            try:
                estoque_minimo = int(estoque_minimo)
            except ValueError:
                estoque_minimo = 0
            c.execute(
                """
                INSERT INTO products
                    (name_produto, tipo_produto, categoria_produto, observacao_produto, estoque_minimo)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    name_produto.strip(),
                    tipo_produto,
                    categoria_produto,
                    observacao_produto.strip(),
                    estoque_minimo,
                ),
            )
            conn.commit()
            flash("Produto cadastrado com sucesso.", "success")
            return redirect(url_for("products"))

    c.execute(
        "SELECT id_produto, name_produto, tipo_produto, categoria_produto, estoque_minimo, observacao_produto FROM products ORDER BY id_produto ASC"
    )
    products_list = c.fetchall()
    conn.close()
    return render_template("products.html", products=products_list)


@app.route("/products/delete/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id_produto = ?", (product_id,))
    conn.commit()
    conn.close()
    flash("Produto excluído com sucesso.", "success")
    return redirect(url_for("products"))


@app.route("/estoque", methods=["GET", "POST"])
@login_required
def estoque():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id_produto, name_produto FROM products ORDER BY name_produto ASC")
    products = c.fetchall()
    selected_product_id = None
    current_stock = 0

    if request.method == "POST":
        action = request.form.get("action")
        product_id = request.form.get("product_id")
        quantidade = request.form.get("quantidade", "0")
        observacao = request.form.get("observacao", "")
        recebedor = request.form.get("recebedor", "")

        if not product_id:
            flash("Selecione um produto.", "warning")
        else:
            selected_product_id = int(product_id)
            current_stock = get_estoque(selected_product_id)
            try:
                quantidade = int(quantidade)
            except ValueError:
                quantidade = 0

            if quantidade <= 0:
                flash("Quantidade deve ser maior que zero.", "warning")
            elif action == "entrada":
                c.execute(
                    "INSERT INTO movements (id_produto, tipo, quantidade, observacao, usuario) VALUES (?, ?, ?, ?, ?)",
                    (
                        selected_product_id,
                        "entrada",
                        quantidade,
                        observacao.strip(),
                        session.get("username", "admin"),
                    ),
                )
                conn.commit()
                flash("Entrada registrada com sucesso.", "success")
                return redirect(url_for("estoque"))
            elif action == "saida":
                if quantidade > current_stock:
                    flash("Estoque insuficiente.", "danger")
                elif not recebedor:
                    flash("Informe o recebedor.", "warning")
                else:
                    c.execute(
                        "INSERT INTO movements (id_produto, tipo, quantidade, observacao, usuario) VALUES (?, ?, ?, ?, ?)",
                        (
                            selected_product_id,
                            "saida",
                            quantidade,
                            observacao.strip(),
                            session.get("username", "admin"),
                        ),
                    )
                    c.execute(
                        "SELECT name_produto FROM products WHERE id_produto = ?",
                        (selected_product_id,),
                    )
                    product_name = c.fetchone()[0]
                    numero_recibo = f"REC-{random.randint(100000, 999999)}"
                    c.execute(
                        "INSERT INTO recibos (numero_recibo, produto, quantidade, usuario, recebedor, observacao, data) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))",
                        (
                            numero_recibo,
                            product_name,
                            quantidade,
                            session.get("username", "admin"),
                            recebedor.strip(),
                            observacao.strip(),
                        ),
                    )
                    conn.commit()
                    flash(
                        f"Saída registrada e recibo {numero_recibo} criado.", "success"
                    )
                    return redirect(url_for("estoque"))
            else:
                flash("Ação inválida.", "danger")

    if products:
        selected_product_id = selected_product_id or products[0]["id_produto"]
        current_stock = get_estoque(selected_product_id)

    conn.close()
    return render_template(
        "estoque.html",
        products=products,
        current_stock=current_stock,
        selected_product_id=selected_product_id,
    )


@app.route("/recibos")
@login_required
def recibos():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM recibos ORDER BY data DESC")
    recibos_list = c.fetchall()
    conn.close()
    return render_template("recibos.html", recibos=recibos_list)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
