from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from typing import Any

from flask import Flask, flash, g, redirect, render_template, request, send_file, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix


COMPANY_NAME = "GO INNOVATION"
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "training_manager.db")

TRAINING_DATA = {
    "formation digitales": [
        "marketing digital",
        "e-commerce / vente en ligne",
        "creation site web et application",
        "programmation",
    ],
    "espace Co-working": [
        "espace convivial pour les entrepreneurs",
    ],
    "bureaux privatisables": [
        "pour organiser des reunions dans les meilleures conditions",
    ],
}

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-me-go-innovation-secret")
app.config["DATABASE"] = DATABASE_PATH
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PREFERRED_URL_SCHEME"] = "https"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error: Exception | None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        role TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS trainings (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        duration TEXT NOT NULL,
        cost TEXT NOT NULL,
        capacity INTEGER NOT NULL,
        assigned_trainer TEXT NOT NULL,
        UNIQUE(title, description)
    );

    CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY,
        training_title TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        room TEXT NOT NULL,
        trainer TEXT NOT NULL,
        presence_count INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS registrations (
        id TEXT PRIMARY KEY,
        user_name TEXT NOT NULL,
        user_email TEXT NOT NULL,
        user_role TEXT NOT NULL,
        training_title TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL,
        payment_status TEXT NOT NULL,
        registration_number TEXT NOT NULL,
        story_points INTEGER NOT NULL,
        acceptance_criteria TEXT NOT NULL,
        created_by_role TEXT NOT NULL,
        score TEXT NOT NULL DEFAULT '',
        feedback TEXT NOT NULL DEFAULT ''
    );
    """
    db = get_db()
    db.executescript(schema)
    db.commit()


def _next_id(prefix: str, table_name: str) -> str:
    db = get_db()
    row = db.execute(f"SELECT id FROM {table_name} ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return f"{prefix}001" if prefix != "R" else "R0001"
    current = row["id"]
    num = int(current[1:]) + 1
    return f"{prefix}{num:03}" if prefix != "R" else f"R{num:04}"


def is_password_hashed(password_value: str) -> bool:
    return password_value.startswith(("pbkdf2:", "scrypt:"))


def hash_password(raw_password: str) -> str:
    return generate_password_hash(raw_password)


def verify_and_upgrade_password(user: sqlite3.Row, raw_password: str) -> bool:
    stored = user["password"]
    db = get_db()
    if is_password_hashed(stored):
        return check_password_hash(stored, raw_password)
    # Legacy migration path: allow old plaintext once, then replace with hash.
    if stored == raw_password:
        db.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(raw_password), user["id"]))
        db.commit()
        return True
    return False


def seed_initial_data() -> None:
    db = get_db()
    user_count = db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    if user_count == 0:
        db.executemany(
            "INSERT INTO users (id, role, name, email, password) VALUES (?, ?, ?, ?, ?)",
            [
                ("U001", "Admin", "Admin Principal", "admin@goinnovation.local", "admin123"),
                ("U002", "Formateur", "Formateur Demo", "formateur@goinnovation.local", "formateur123"),
                ("U003", "Apprenant", "Apprenant Demo", "apprenant@goinnovation.local", "apprenant123"),
            ],
        )

    training_count = db.execute("SELECT COUNT(*) AS c FROM trainings").fetchone()["c"]
    if training_count == 0:
        counter = 1
        for title, descriptions in TRAINING_DATA.items():
            db.execute(
                """
                INSERT INTO trainings (id, title, description, duration, cost, capacity, assigned_trainer)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (f"F{counter:03}", title, descriptions[0], "2 jours", "120000", 25, "Formateur Demo"),
            )
            counter += 1

    sessions_count = db.execute("SELECT COUNT(*) AS c FROM sessions").fetchone()["c"]
    if sessions_count == 0:
        db.execute(
            """
            INSERT INTO sessions (id, training_title, date, time, room, trainer, presence_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("S001", "formation digitales", "2026-04-20", "09:00", "Salle A", "Formateur Demo", 0),
        )

    db.commit()
    users = db.execute("SELECT id, password FROM users").fetchall()
    for user in users:
        if not is_password_hashed(user["password"]):
            db.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(user["password"]), user["id"]))
    db.commit()


def current_user() -> sqlite3.Row | None:
    uid = session.get("user_id")
    if not uid:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def require_role(role: str) -> bool:
    user = current_user()
    return bool(user and user["role"] == role)


def fetch_dashboard_data() -> dict[str, Any]:
    db = get_db()
    users = db.execute("SELECT * FROM users ORDER BY id").fetchall()
    trainings = db.execute("SELECT * FROM trainings ORDER BY id").fetchall()
    sessions_data = db.execute("SELECT * FROM sessions ORDER BY id").fetchall()
    search = request.args.get("search", "").strip().lower()
    status_filter = request.args.get("status", "").strip()
    payment_filter = request.args.get("payment", "").strip()
    training_filter = request.args.get("training", "").strip()
    learner_email_filter = request.args.get("learner_email", "").strip().lower()
    registrations = db.execute("SELECT * FROM registrations ORDER BY id").fetchall()
    filtered_registrations = registrations
    if search:
        filtered_registrations = [
            r
            for r in filtered_registrations
            if search in r["id"].lower()
            or search in r["user_name"].lower()
            or search in r["user_email"].lower()
            or search in r["training_title"].lower()
            or search in r["description"].lower()
        ]
    if status_filter:
        filtered_registrations = [r for r in filtered_registrations if r["status"] == status_filter]
    if payment_filter:
        filtered_registrations = [r for r in filtered_registrations if r["payment_status"] == payment_filter]
    if training_filter:
        filtered_registrations = [r for r in filtered_registrations if r["training_title"] == training_filter]
    if learner_email_filter:
        filtered_registrations = [r for r in filtered_registrations if r["user_email"].lower() == learner_email_filter]

    trainer_names = [u["name"] for u in users if u["role"] == "Formateur"] or ["Formateur Demo"]

    valid_registrations = [r for r in registrations if r["status"] == "Validee"]
    feedback_registration_options = [
        f"{r['id']} - {r['user_name']} - {r['training_title']}" for r in valid_registrations
    ]
    total_registrations = len(registrations)
    kpi = {
        "users": len(users),
        "trainings": len(trainings),
        "sessions": len(sessions_data),
        "registrations_total": total_registrations,
        "registrations_pending": sum(1 for r in registrations if r["status"] == "En attente"),
        "registrations_approved": sum(1 for r in registrations if r["status"] == "Validee"),
        "registrations_refused": sum(1 for r in registrations if r["status"] == "Refusee"),
        "payment_paid": sum(1 for r in registrations if r["payment_status"] == "paye"),
        "payment_unpaid": sum(1 for r in registrations if r["payment_status"] == "non paye"),
    }
    paid_ratio = int((kpi["payment_paid"] / total_registrations) * 100) if total_registrations else 0
    approval_ratio = int((kpi["registrations_approved"] / total_registrations) * 100) if total_registrations else 0
    return {
        "users": users,
        "trainings": trainings,
        "sessions": sessions_data,
        "registrations": registrations,
        "filtered_registrations": filtered_registrations,
        "trainer_names": trainer_names,
        "feedback_registration_options": feedback_registration_options,
        "today": datetime.today().strftime("%Y-%m-%d"),
        "company_name": COMPANY_NAME,
        "training_data": TRAINING_DATA,
        "kpi": kpi,
        "paid_ratio": paid_ratio,
        "approval_ratio": approval_ratio,
        "filters": {
            "search": search,
            "status": status_filter,
            "payment": payment_filter,
            "training": training_filter,
            "learner_email": learner_email_filter,
        },
    }


@app.route("/")
def index():
    data = fetch_dashboard_data()
    user = current_user()
    selected_role = request.args.get("role") or (user["role"] if user else "Admin")
    data["selected_role"] = selected_role
    data["current_user"] = user
    data["base_url"] = request.url_root.rstrip("/")
    return render_template("index.html", **data)


@app.get("/robots.txt")
def robots_txt():
    content = "User-agent: *\nAllow: /\nSitemap: /sitemap.xml\n"
    return app.response_class(content, mimetype="text/plain")


@app.get("/sitemap.xml")
def sitemap_xml():
    base = request.url_root.rstrip("/")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{base}/</loc></url>"
        "</urlset>"
    )
    return app.response_class(xml, mimetype="application/xml")


@app.post("/login")
def login():
    role = request.form.get("role", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    if not all([role, email, password]):
        flash("Veuillez renseigner role, email et mot de passe.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE lower(email) = ? AND role = ?", (email, role)).fetchone()
    if not user or not verify_and_upgrade_password(user, password):
        flash("Identifiants invalides pour ce role.", "danger")
        return redirect(url_for("index", role="Admin"))
    session["user_id"] = user["id"]
    flash(f"Bienvenue {user['name']} ({user['role']}).", "success")
    return redirect(url_for("index", role=user["role"]))


@app.post("/logout")
def logout():
    session.pop("user_id", None)
    flash("Vous etes deconnecte.", "info")
    return redirect(url_for("index", role="Admin"))


@app.post("/password/reset")
def reset_password():
    role = request.form.get("role", "").strip()
    email = request.form.get("email", "").strip().lower()
    new_password = request.form.get("new_password", "").strip()
    if not all([role, email, new_password]):
        flash("Veuillez remplir role, email et nouveau mot de passe.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE role = ? AND lower(email) = ?", (role, email)).fetchone()
    if not user:
        flash("Aucun utilisateur correspondant.", "danger")
        return redirect(url_for("index", role="Admin"))
    db.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(new_password), user["id"]))
    db.commit()
    flash("Mot de passe reinitialise avec succes.", "success")
    return redirect(url_for("index", role="Admin"))


@app.post("/password/change")
def change_password():
    user = current_user()
    if not user:
        flash("Connectez-vous pour changer votre mot de passe.", "warning")
        return redirect(url_for("index", role="Admin"))
    current_password = request.form.get("current_password", "").strip()
    new_password = request.form.get("new_password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()
    if not all([current_password, new_password, confirm_password]):
        flash("Veuillez renseigner tous les champs.", "warning")
        return redirect(url_for("index", role=user["role"]))
    if not verify_and_upgrade_password(user, current_password):
        flash("Mot de passe actuel incorrect.", "danger")
        return redirect(url_for("index", role=user["role"]))
    if new_password != confirm_password:
        flash("La confirmation ne correspond pas au nouveau mot de passe.", "danger")
        return redirect(url_for("index", role=user["role"]))
    db = get_db()
    db.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(new_password), user["id"]))
    db.commit()
    flash("Mot de passe modifie avec succes.", "success")
    return redirect(url_for("index", role=user["role"]))


@app.post("/admin/users/create")
def create_user():
    if not require_role("Admin"):
        flash("Seul un admin peut creer des comptes.", "warning")
        return redirect(url_for("index", role="Admin"))
    role = request.form.get("role", "").strip()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    if not name or not email:
        flash("Veuillez renseigner le nom et l'email.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE lower(email) = ?", (email,)).fetchone():
        flash("Un utilisateur avec cet email existe deja.", "danger")
        return redirect(url_for("index", role="Admin"))
    password = (name.split()[0].lower() + "123") if name else "welcome123"
    user_id = _next_id("U", "users")
    db.execute(
        "INSERT INTO users (id, role, name, email, password) VALUES (?, ?, ?, ?, ?)",
        (user_id, role, name, email, hash_password(password)),
    )
    db.commit()
    flash(f"Compte {role} cree. Mot de passe temporaire: {password}", "success")
    return redirect(url_for("index", role="Admin"))


@app.post("/admin/trainings/save")
def save_training():
    if not require_role("Admin"):
        flash("Seul un admin peut gerer les formations.", "warning")
        return redirect(url_for("index", role="Admin"))
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    duration = request.form.get("duration", "").strip()
    cost = request.form.get("cost", "").strip()
    trainer = request.form.get("trainer", "").strip()
    capacity_text = request.form.get("capacity", "").strip()
    try:
        capacity = int(capacity_text)
    except ValueError:
        flash("La capacite doit etre un nombre.", "danger")
        return redirect(url_for("index", role="Admin"))
    if not all([title, description, duration, cost, trainer]):
        flash("Veuillez remplir tous les champs formation.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    existing = db.execute(
        "SELECT * FROM trainings WHERE title = ? AND description = ?",
        (title, description),
    ).fetchone()
    if existing:
        db.execute(
            """
            UPDATE trainings
            SET duration = ?, cost = ?, capacity = ?, assigned_trainer = ?
            WHERE id = ?
            """,
            (duration, cost, capacity, trainer, existing["id"]),
        )
        flash("Formation mise a jour.", "success")
    else:
        training_id = _next_id("F", "trainings")
        db.execute(
            """
            INSERT INTO trainings (id, title, description, duration, cost, capacity, assigned_trainer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (training_id, title, description, duration, cost, capacity, trainer),
        )
        flash("Formation creee.", "success")
    db.commit()
    return redirect(url_for("index", role="Admin"))


@app.post("/admin/sessions/create")
def create_session():
    if not require_role("Admin"):
        flash("Seul un admin peut planifier des sessions.", "warning")
        return redirect(url_for("index", role="Admin"))
    training = request.form.get("training_title", "").strip()
    date_str = request.form.get("date", "").strip()
    time_str = request.form.get("time", "").strip()
    room = request.form.get("room", "").strip()
    trainer = request.form.get("trainer", "").strip()
    if not all([training, date_str, time_str, room, trainer]):
        flash("Veuillez remplir tous les champs session.", "warning")
        return redirect(url_for("index", role="Admin"))
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        flash("Date invalide. Utilisez YYYY-MM-DD.", "danger")
        return redirect(url_for("index", role="Admin"))
    session_id = _next_id("S", "sessions")
    db = get_db()
    db.execute(
        """
        INSERT INTO sessions (id, training_title, date, time, room, trainer, presence_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (session_id, training, date_str, time_str, room, trainer, 0),
    )
    db.commit()
    flash(f"Session {session_id} planifiee.", "success")
    return redirect(url_for("index", role="Admin"))


@app.post("/learner/registrations/create")
def create_registration():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    role = request.form.get("role", "").strip()
    training = request.form.get("training_title", "").strip()
    description = request.form.get("description", "").strip()
    if not all([name, email, role, training, description]):
        flash("Veuillez remplir tous les champs d'inscription.", "warning")
        return redirect(url_for("index", role="Apprenant"))
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE lower(email) = ?", (email,)).fetchone()
    if not user:
        user_id = _next_id("U", "users")
        db.execute(
            "INSERT INTO users (id, role, name, email, password) VALUES (?, ?, ?, ?, ?)",
            (user_id, role, name, email, hash_password("participant123")),
        )
        user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    duplicate = db.execute(
        """
        SELECT 1 FROM registrations
        WHERE lower(user_email) = ?
          AND training_title = ?
          AND description = ?
          AND status IN ('En attente', 'Validee')
        """,
        (email, training, description),
    ).fetchone()
    if duplicate:
        flash("Cette personne a deja une inscription active pour cette formation.", "warning")
        return redirect(url_for("index", role="Apprenant"))
    reg_id = _next_id("R", "registrations")
    registration_number = f"INS-{datetime.now().strftime('%Y%m%d')}-{int(reg_id[1:]) + 1:03}"
    db.execute(
        """
        INSERT INTO registrations (
            id, user_name, user_email, user_role, training_title, description, status,
            payment_status, registration_number, story_points, acceptance_criteria,
            created_by_role, score, feedback
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            reg_id,
            user["name"],
            user["email"],
            role,
            training,
            description,
            "En attente",
            "non paye",
            registration_number,
            3,
            "Formulaire valide; numero unique genere; visible pour validation admin.",
            role,
            "",
            "",
        ),
    )
    db.commit()
    flash("Inscription creee. Connectez-vous en Admin pour la valider ou la refuser.", "success")
    return redirect(url_for("index", role="Apprenant"))


@app.post("/admin/registrations/<reg_id>/status")
def update_registration_status(reg_id: str):
    if not require_role("Admin"):
        flash("Seul un administrateur peut valider une inscription.", "warning")
        return redirect(url_for("index", role="Admin"))
    new_status = request.form.get("status", "").strip()
    if new_status not in {"Validee", "Refusee", "En attente"}:
        flash("Statut invalide.", "danger")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    registration = db.execute("SELECT * FROM registrations WHERE id = ?", (reg_id,)).fetchone()
    if not registration:
        flash("Inscription introuvable.", "danger")
        return redirect(url_for("index", role="Admin"))
    db.execute("UPDATE registrations SET status = ? WHERE id = ?", (new_status, reg_id))
    db.commit()
    flash(f"Inscription {reg_id} -> {new_status}", "success")
    return redirect(url_for("index", role="Admin"))


@app.post("/admin/registrations/<reg_id>/payment")
def update_payment_status(reg_id: str):
    if not require_role("Admin"):
        flash("Seul un administrateur peut modifier le paiement.", "warning")
        return redirect(url_for("index", role="Admin"))
    payment_status = request.form.get("payment_status", "").strip()
    if payment_status not in {"paye", "non paye"}:
        flash("Statut de paiement invalide.", "danger")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    if not db.execute("SELECT 1 FROM registrations WHERE id = ?", (reg_id,)).fetchone():
        flash("Inscription introuvable.", "danger")
        return redirect(url_for("index", role="Admin"))
    db.execute("UPDATE registrations SET payment_status = ? WHERE id = ?", (payment_status, reg_id))
    db.commit()
    flash(f"Paiement {reg_id} -> {payment_status}", "success")
    return redirect(url_for("index", role="Admin"))


@app.post("/admin/registrations/<reg_id>/delete")
def delete_registration(reg_id: str):
    if not require_role("Admin"):
        flash("Seul un administrateur peut supprimer une inscription.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    db.execute("DELETE FROM registrations WHERE id = ?", (reg_id,))
    db.commit()
    flash(f"Inscription {reg_id} supprimee.", "info")
    return redirect(url_for("index", role="Admin"))


@app.post("/trainer/feedback/save")
def save_feedback():
    if not require_role("Formateur"):
        flash("Seul un formateur peut enregistrer des feedbacks.", "warning")
        return redirect(url_for("index", role="Formateur"))
    reg_id = request.form.get("registration_id", "").strip()
    score = request.form.get("score", "").strip()
    feedback = request.form.get("feedback", "").strip()
    if not reg_id:
        flash("Selectionnez une inscription.", "warning")
        return redirect(url_for("index", role="Formateur"))
    db = get_db()
    registration = db.execute("SELECT * FROM registrations WHERE id = ?", (reg_id,)).fetchone()
    if not registration:
        flash("Inscription introuvable.", "danger")
        return redirect(url_for("index", role="Formateur"))
    db.execute(
        """
        UPDATE registrations
        SET score = ?, feedback = ?, acceptance_criteria = ?, story_points = ?
        WHERE id = ?
        """,
        (score, feedback, "Notes et feedback visibles par le participant.", 2, reg_id),
    )
    db.commit()
    flash("Evaluation enregistree.", "success")
    return redirect(url_for("index", role="Formateur"))


@app.get("/admin/report/pdf")
def export_report_pdf():
    if not require_role("Admin"):
        flash("Seul un admin peut exporter les rapports.", "warning")
        return redirect(url_for("index", role="Admin"))
    db = get_db()
    users_count = db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    trainings_count = db.execute("SELECT COUNT(*) AS c FROM trainings").fetchone()["c"]
    sessions_count = db.execute("SELECT COUNT(*) AS c FROM sessions").fetchone()["c"]
    registrations = db.execute("SELECT * FROM registrations ORDER BY id").fetchall()
    report_lines = [
        f"Rapport Global - {COMPANY_NAME}",
        f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        f"Nombre total d'utilisateurs: {users_count}",
        f"Nombre total de formations: {trainings_count}",
        f"Nombre total de sessions: {sessions_count}",
        f"Nombre total d'inscriptions: {len(registrations)}",
        "",
        "Statut des inscriptions:",
    ]
    for status in ["En attente", "Validee", "Refusee"]:
        count = sum(1 for reg in registrations if reg["status"] == status)
        report_lines.append(f"- {status}: {count}")
    report_lines.append(f"- Paiement paye: {sum(1 for reg in registrations if reg['payment_status'] == 'paye')}")
    report_lines.append(
        f"- Paiement non paye: {sum(1 for reg in registrations if reg['payment_status'] == 'non paye')}"
    )
    report_lines.append("")
    report_lines.append("Detail des inscriptions:")
    for reg in registrations:
        report_lines.append(
            f"{reg['id']} | {reg['user_name']} | {reg['training_title']} | {reg['status']} | SP {reg['story_points']}"
        )
    pdf_path = os.path.join(os.path.dirname(__file__), "rapport_gestion.pdf")
    write_simple_pdf(pdf_path, report_lines)
    return send_file(pdf_path, as_attachment=True, download_name="rapport_gestion.pdf")


def write_simple_pdf(path: str, lines: list[str]) -> None:
    def escape_pdf_text(value: str) -> str:
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    object_offsets: list[int] = []
    font_object = "2 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    content_lines = ["BT", "/F1 11 Tf", "50 800 Td", "14 TL"]
    first = True
    for line in lines[:80]:
        safe = escape_pdf_text(line)
        if first:
            content_lines.append(f"({safe}) Tj")
            first = False
        else:
            content_lines.append("T*")
            content_lines.append(f"({safe}) Tj")
    content_lines.append("ET")
    content_stream = "\n".join(content_lines).encode("latin-1", errors="replace")
    content_object = (
        f"3 0 obj\n<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
        + content_stream
        + b"\nendstream\nendobj\n"
    )
    page_object = (
        "4 0 obj\n<< /Type /Page /Parent 5 0 R /MediaBox [0 0 595 842] /Contents 3 0 R "
        "/Resources << /Font << /F1 2 0 R >> >> >>\nendobj\n"
    )
    pages_object = "5 0 obj\n<< /Type /Pages /Count 1 /Kids [4 0 R] >>\nendobj\n"
    catalog_object = "1 0 obj\n<< /Type /Catalog /Pages 5 0 R >>\nendobj\n"
    ordered_objects = [catalog_object, font_object, content_object, page_object, pages_object]
    with open(path, "wb") as pdf_file:
        pdf_file.write(b"%PDF-1.4\n")
        for obj in ordered_objects:
            object_offsets.append(pdf_file.tell())
            if isinstance(obj, bytes):
                pdf_file.write(obj)
            else:
                pdf_file.write(obj.encode("ascii"))
        xref_offset = pdf_file.tell()
        pdf_file.write(f"xref\n0 {len(ordered_objects) + 1}\n".encode("ascii"))
        pdf_file.write(b"0000000000 65535 f \n")
        for offset in object_offsets:
            pdf_file.write(f"{offset:010} 00000 n \n".encode("ascii"))
        pdf_file.write(
            (
                f"trailer\n<< /Size {len(ordered_objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF"
            ).encode("ascii")
        )


with app.app_context():
    init_db()
    seed_initial_data()


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_RUN_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
