import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os


COMPANY_NAME = "GO INNOVATION"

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


class TrainingManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Systeme de Gestion des Formations - GO INNOVATION")
        self.geometry("1220x760")
        self.minsize(1100, 700)
        self.configure(bg="#f4f6fb")

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._configure_styles()

        self.users = []
        self.trainings = []
        self.sessions = []
        self.registrations = []
        self.registration_counter = 1
        self.current_user = None
        self.selected_registration_id_var = tk.StringVar()

        self._seed_initial_data()
        self._build_ui()
        self._refresh_all_views()

    def _configure_styles(self):
        self.style.configure("Header.TFrame", background="#0f172a")
        self.style.configure("Header.TLabel", background="#0f172a", foreground="white", font=("Segoe UI", 26, "bold"))
        self.style.configure("SubHeader.TLabel", background="#0f172a", foreground="#cbd5e1", font=("Segoe UI", 12))
        self.style.configure("Role.TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.style.configure("Section.TLabelframe", background="#f8fafc", borderwidth=1)
        self.style.configure("Section.TLabelframe.Label", background="#f8fafc", foreground="#0f172a", font=("Segoe UI", 11, "bold"))
        self.style.configure("TLabel", background="#f4f6fb", font=("Segoe UI", 10))
        self.style.configure("TFrame", background="#f4f6fb")
        self.style.configure("Card.TFrame", background="#f8fafc")
        self.style.configure("TButton", font=("Segoe UI", 10), padding=6)
        self.style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 10))
        self.style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _seed_initial_data(self):
        self.users.extend(
            [
                {
                    "id": "U001",
                    "role": "Admin",
                    "name": "Admin Principal",
                    "email": "admin@goinnovation.local",
                    "password": "admin123",
                },
                {
                    "id": "U002",
                    "role": "Formateur",
                    "name": "Formateur Demo",
                    "email": "formateur@goinnovation.local",
                    "password": "formateur123",
                },
                {
                    "id": "U003",
                    "role": "Apprenant",
                    "name": "Apprenant Demo",
                    "email": "apprenant@goinnovation.local",
                    "password": "apprenant123",
                },
            ]
        )

        for title, descriptions in TRAINING_DATA.items():
            self.trainings.append(
                {
                    "id": f"F{len(self.trainings)+1:03}",
                    "title": title,
                    "description": descriptions[0],
                    "duration": "2 jours",
                    "cost": "120000",
                    "capacity": 25,
                    "assigned_trainer": "Formateur Demo",
                }
            )

        self.sessions.append(
            {
                "id": "S001",
                "training_title": "formation digitales",
                "date": "2026-04-20",
                "time": "09:00",
                "room": "Salle A",
                "trainer": "Formateur Demo",
                "presence_count": 0,
            }
        )

    def _build_ui(self):
        self._build_header()
        self._build_auth_area()
        self._build_role_switcher()
        self._build_tabs()
        self._set_app_locked_state(True)

    def _build_auth_area(self):
        auth_wrap = ttk.LabelFrame(self, text="Authentification", style="Section.TLabelframe")
        auth_wrap.pack(fill="x", padx=12, pady=(8, 4))

        self.login_role_var = tk.StringVar(value="Admin")
        self.login_email_var = tk.StringVar(value="admin@goinnovation.local")
        self.login_password_var = tk.StringVar(value="admin123")
        self.show_password_var = tk.BooleanVar(value=False)
        self.login_info_var = tk.StringVar(
            value="Comptes demo: admin@goinnovation.local/admin123 | formateur@goinnovation.local/formateur123 | apprenant@goinnovation.local/apprenant123"
        )

        ttk.Label(auth_wrap, text="Role").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Combobox(
            auth_wrap,
            textvariable=self.login_role_var,
            values=["Admin", "Formateur", "Apprenant"],
            state="readonly",
            width=14,
        ).grid(row=0, column=1, padx=6, pady=6, sticky="w")

        ttk.Label(auth_wrap, text="Email").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(auth_wrap, textvariable=self.login_email_var, width=30).grid(row=0, column=3, padx=6, pady=6, sticky="w")

        ttk.Label(auth_wrap, text="Mot de passe").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        self.password_entry = ttk.Entry(auth_wrap, textvariable=self.login_password_var, width=24, show="*")
        self.password_entry.grid(row=0, column=5, padx=6, pady=6, sticky="w")

        ttk.Checkbutton(
            auth_wrap,
            text="Afficher / Masquer",
            variable=self.show_password_var,
            command=self._toggle_password_visibility,
        ).grid(row=0, column=6, padx=6, pady=6, sticky="w")

        actions_auth = ttk.Frame(auth_wrap)
        actions_auth.grid(row=1, column=0, columnspan=11, padx=6, pady=(2, 6), sticky="w")
        ttk.Button(actions_auth, text="Se connecter", command=self._login).pack(side="left", padx=(0, 8))
        ttk.Button(actions_auth, text="Se deconnecter", command=self._logout).pack(side="left", padx=(0, 8))
        ttk.Button(actions_auth, text="Mot de passe oublie", command=self._open_forgot_password_window).pack(side="left", padx=(0, 8))
        ttk.Button(actions_auth, text="Changer mot de passe", command=self._open_change_password_window).pack(side="left")

        ttk.Label(auth_wrap, textvariable=self.login_info_var).grid(row=2, column=0, columnspan=11, padx=6, pady=(0, 6), sticky="w")

    def _build_header(self):
        header = ttk.Frame(self, style="Header.TFrame")
        header.pack(fill="x")

        ttk.Label(
            header,
            text=COMPANY_NAME,
            style="Header.TLabel",
            anchor="center",
        ).pack(fill="x", pady=(20, 2))
        ttk.Label(
            header,
            text="Plateforme centralisee de gestion des inscriptions, formations et sessions",
            style="SubHeader.TLabel",
            anchor="center",
        ).pack(fill="x", pady=(0, 18))

    def _build_role_switcher(self):
        role_bar = ttk.Frame(self)
        role_bar.pack(fill="x", padx=12, pady=(10, 4))

        ttk.Label(role_bar, text="Navigation par role: ").pack(side="left")

        self.current_role_var = tk.StringVar(value="Admin")
        self.role_tabs = {}
        for role in ["Admin", "Formateur", "Apprenant"]:
            rb = ttk.Radiobutton(
                role_bar,
                text=role,
                variable=self.current_role_var,
                value=role,
                command=self._sync_role_from_selector,
            )
            rb.pack(side="left", padx=6)
            self.role_tabs[role] = rb

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=8)

        self.admin_tab = ttk.Frame(self.notebook)
        self.trainer_tab = ttk.Frame(self.notebook)
        self.learner_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.admin_tab, text="Admin")
        self.notebook.add(self.trainer_tab, text="Formateur")
        self.notebook.add(self.learner_tab, text="Apprenant")
        self.notebook.bind("<<NotebookTabChanged>>", self._sync_role_from_tab)

        self._build_admin_tab()
        self._build_trainer_tab()
        self._build_learner_tab()

    def _build_admin_tab(self):
        top = ttk.Frame(self.admin_tab)
        top.pack(fill="both", expand=True, padx=10, pady=10)

        admin_header = ttk.Frame(top)
        admin_header.pack(fill="x", padx=4, pady=(2, 8))
        ttk.Label(admin_header, text="Tableau de bord Administrateur", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(admin_header, text="Exporter rapport PDF", command=self._export_reports_pdf).pack(side="right")

        user_frame = ttk.LabelFrame(top, text="Gestion des utilisateurs", style="Section.TLabelframe")
        user_frame.pack(fill="x", padx=4, pady=4)

        self.admin_user_role = tk.StringVar(value="Apprenant")
        self.admin_user_name = tk.StringVar()
        self.admin_user_email = tk.StringVar()

        ttk.Label(user_frame, text="Role").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Combobox(user_frame, textvariable=self.admin_user_role, values=["Admin", "Formateur", "Apprenant"], state="readonly", width=15).grid(row=0, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(user_frame, text="Nom complet").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(user_frame, textvariable=self.admin_user_name, width=28).grid(row=0, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(user_frame, text="Email").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ttk.Entry(user_frame, textvariable=self.admin_user_email, width=32).grid(row=0, column=5, padx=6, pady=6, sticky="w")
        ttk.Button(user_frame, text="Creer le compte", command=self._create_user).grid(row=0, column=6, padx=8, pady=6)

        training_frame = ttk.LabelFrame(top, text="Gestion des formations", style="Section.TLabelframe")
        training_frame.pack(fill="x", padx=4, pady=8)

        self.training_title_var = tk.StringVar(value="formation digitales")
        self.training_desc_var = tk.StringVar(value=TRAINING_DATA["formation digitales"][0])
        self.training_duration_var = tk.StringVar(value="2 jours")
        self.training_cost_var = tk.StringVar(value="120000")
        self.training_capacity_var = tk.StringVar(value="25")
        self.training_trainer_var = tk.StringVar(value="Formateur Demo")

        ttk.Label(training_frame, text="Titre").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        title_combo = ttk.Combobox(training_frame, textvariable=self.training_title_var, values=list(TRAINING_DATA.keys()), state="readonly", width=20)
        title_combo.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        title_combo.bind("<<ComboboxSelected>>", self._update_training_descriptions)

        ttk.Label(training_frame, text="Description").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        self.training_desc_combo = ttk.Combobox(training_frame, textvariable=self.training_desc_var, values=TRAINING_DATA["formation digitales"], state="readonly", width=48)
        self.training_desc_combo.grid(row=0, column=3, padx=6, pady=6, sticky="w")

        ttk.Label(training_frame, text="Duree").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(training_frame, textvariable=self.training_duration_var, width=20).grid(row=1, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(training_frame, text="Cout (XAF)").grid(row=1, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(training_frame, textvariable=self.training_cost_var, width=20).grid(row=1, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(training_frame, text="Places").grid(row=1, column=4, padx=6, pady=6, sticky="w")
        ttk.Entry(training_frame, textvariable=self.training_capacity_var, width=10).grid(row=1, column=5, padx=6, pady=6, sticky="w")

        ttk.Label(training_frame, text="Formateur").grid(row=2, column=0, padx=6, pady=6, sticky="w")
        self.training_trainer_combo = ttk.Combobox(training_frame, textvariable=self.training_trainer_var, state="readonly", width=26)
        self.training_trainer_combo.grid(row=2, column=1, padx=6, pady=6, sticky="w")
        ttk.Button(training_frame, text="Creer / Mettre a jour formation", command=self._save_training).grid(row=2, column=3, padx=8, pady=6, sticky="w")

        session_frame = ttk.LabelFrame(top, text="Planification des sessions", style="Section.TLabelframe")
        session_frame.pack(fill="x", padx=4, pady=8)

        self.session_training_var = tk.StringVar(value="formation digitales")
        self.session_date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))
        self.session_time_var = tk.StringVar(value="09:00")
        self.session_room_var = tk.StringVar(value="Salle A")
        self.session_trainer_var = tk.StringVar(value="Formateur Demo")

        ttk.Label(session_frame, text="Formation").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Combobox(session_frame, textvariable=self.session_training_var, values=list(TRAINING_DATA.keys()), state="readonly", width=20).grid(row=0, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(session_frame, text="Date (YYYY-MM-DD)").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(session_frame, textvariable=self.session_date_var, width=16).grid(row=0, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(session_frame, text="Heure").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ttk.Entry(session_frame, textvariable=self.session_time_var, width=10).grid(row=0, column=5, padx=6, pady=6, sticky="w")

        ttk.Label(session_frame, text="Salle").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(session_frame, textvariable=self.session_room_var, width=16).grid(row=1, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(session_frame, text="Formateur").grid(row=1, column=2, padx=6, pady=6, sticky="w")
        self.session_trainer_combo = ttk.Combobox(session_frame, textvariable=self.session_trainer_var, state="readonly", width=26)
        self.session_trainer_combo.grid(row=1, column=3, padx=6, pady=6, sticky="w")
        ttk.Button(session_frame, text="Planifier session", command=self._create_session).grid(row=1, column=5, padx=8, pady=6, sticky="w")

        validation_frame = ttk.LabelFrame(top, text="Validation des inscriptions (Selection par Admin)", style="Section.TLabelframe")
        validation_frame.pack(fill="both", expand=True, padx=4, pady=8)

        columns = ("id", "user", "role", "formation", "description", "statut", "paiement", "story", "criteria")
        self.registration_tree = ttk.Treeview(validation_frame, columns=columns, show="headings", height=8)
        for col, width in [
            ("id", 90),
            ("user", 140),
            ("role", 90),
            ("formation", 160),
            ("description", 210),
            ("statut", 100),
            ("paiement", 120),
            ("story", 80),
            ("criteria", 220),
        ]:
            self.registration_tree.heading(col, text=col.upper())
            self.registration_tree.column(col, width=width, anchor="w")
        self.registration_tree.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=6, pady=6)
        self._configure_registration_tags(self.registration_tree)

        validation_frame.rowconfigure(0, weight=1)
        for i in range(4):
            validation_frame.columnconfigure(i, weight=1)

        self.registration_tree.bind("<<TreeviewSelect>>", self._on_registration_selected)
        ttk.Label(validation_frame, text="Inscription selectionnee").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        ttk.Entry(validation_frame, textvariable=self.selected_registration_id_var, width=18, state="readonly").grid(row=1, column=1, padx=6, pady=6, sticky="w")

        actions_row = ttk.Frame(validation_frame)
        actions_row.grid(row=2, column=0, columnspan=4, sticky="ew", padx=6, pady=(4, 8))
        for i in range(6):
            actions_row.columnconfigure(i, weight=1)

        ttk.Button(actions_row, text="Valider", style="Action.TButton", command=lambda: self._update_registration_status("Validee"), width=16).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        ttk.Button(actions_row, text="Refuser", style="Action.TButton", command=lambda: self._update_registration_status("Refusee"), width=16).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ttk.Button(actions_row, text="Marquer en attente", style="Action.TButton", command=lambda: self._update_registration_status("En attente"), width=18).grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        ttk.Button(actions_row, text="Paiement / paye", style="Action.TButton", command=lambda: self._update_payment_status("paye"), width=16).grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        ttk.Button(actions_row, text="Paiement / non paye", style="Action.TButton", command=lambda: self._update_payment_status("non paye"), width=20).grid(row=0, column=4, padx=5, pady=5, sticky="ew")
        ttk.Button(actions_row, text="Supprimer", style="Action.TButton", command=self._delete_selected_registration, width=14).grid(row=0, column=5, padx=5, pady=5, sticky="ew")

        list_frame = ttk.LabelFrame(top, text="Vue globale (formations et sessions)", style="Section.TLabelframe")
        list_frame.pack(fill="both", expand=True, padx=4, pady=8)

        self.training_list = tk.Listbox(list_frame, height=6)
        self.training_list.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        self.session_list = tk.Listbox(list_frame, height=6)
        self.session_list.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.columnconfigure(1, weight=1)

    def _build_trainer_tab(self):
        frame = ttk.Frame(self.trainer_tab)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        metrics = ttk.LabelFrame(frame, text="Objectifs Formateur", style="Section.TLabelframe")
        metrics.pack(fill="x", padx=4, pady=6)
        ttk.Label(metrics, text="- Consulter les formations attribuees").pack(anchor="w", padx=8, pady=2)
        ttk.Label(metrics, text="- Voir les participants par session").pack(anchor="w", padx=8, pady=2)
        ttk.Label(metrics, text="- Attribuer des notes et feedback").pack(anchor="w", padx=8, pady=2)

        self.trainer_sessions = ttk.Treeview(frame, columns=("id", "formation", "date", "heure", "salle", "participants"), show="headings", height=10)
        for col, width in [
            ("id", 90),
            ("formation", 220),
            ("date", 130),
            ("heure", 100),
            ("salle", 120),
            ("participants", 130),
        ]:
            self.trainer_sessions.heading(col, text=col.upper())
            self.trainer_sessions.column(col, width=width, anchor="w")
        self.trainer_sessions.pack(fill="both", expand=True, padx=4, pady=6)

        feedback_box = ttk.LabelFrame(frame, text="Suivi et evaluation", style="Section.TLabelframe")
        feedback_box.pack(fill="x", padx=4, pady=8)

        self.feedback_registration_var = tk.StringVar()
        self.feedback_note_var = tk.StringVar(value="15/20")
        self.feedback_comment_var = tk.StringVar(value="Bonne progression")

        ttk.Label(feedback_box, text="Inscription").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        self.feedback_registration_combo = ttk.Combobox(feedback_box, textvariable=self.feedback_registration_var, state="readonly", width=45)
        self.feedback_registration_combo.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(feedback_box, text="Note").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(feedback_box, textvariable=self.feedback_note_var, width=10).grid(row=0, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(feedback_box, text="Feedback").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(feedback_box, textvariable=self.feedback_comment_var, width=60).grid(row=1, column=1, columnspan=2, padx=6, pady=6, sticky="w")
        ttk.Button(feedback_box, text="Enregistrer note et feedback", command=self._save_feedback).grid(row=1, column=3, padx=6, pady=6, sticky="w")

    def _build_learner_tab(self):
        frame = ttk.Frame(self.learner_tab)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        intro = ttk.LabelFrame(frame, text="Inscription Apprenant", style="Section.TLabelframe")
        intro.pack(fill="x", padx=4, pady=8)

        self.learner_name_var = tk.StringVar(value="Nouveau Participant")
        self.learner_email_var = tk.StringVar(value="participant@demo.local")
        self.learner_role_var = tk.StringVar(value="Apprenant")
        self.learner_training_var = tk.StringVar(value="formation digitales")
        self.learner_description_var = tk.StringVar(value=TRAINING_DATA["formation digitales"][0])

        ttk.Label(intro, text="Nom").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(intro, textvariable=self.learner_name_var, width=24).grid(row=0, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(intro, text="Email").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(intro, textvariable=self.learner_email_var, width=26).grid(row=0, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(intro, text="Role").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ttk.Combobox(intro, textvariable=self.learner_role_var, values=["Apprenant", "Formateur", "Admin"], state="readonly", width=15).grid(row=0, column=5, padx=6, pady=6, sticky="w")

        ttk.Label(intro, text="Formation").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        learner_training_combo = ttk.Combobox(intro, textvariable=self.learner_training_var, values=list(TRAINING_DATA.keys()), state="readonly", width=24)
        learner_training_combo.grid(row=1, column=1, padx=6, pady=6, sticky="w")
        learner_training_combo.bind("<<ComboboxSelected>>", self._update_learner_descriptions)
        ttk.Label(intro, text="Description").grid(row=1, column=2, padx=6, pady=6, sticky="w")
        self.learner_desc_combo = ttk.Combobox(intro, textvariable=self.learner_description_var, values=TRAINING_DATA["formation digitales"], state="readonly", width=48)
        self.learner_desc_combo.grid(row=1, column=3, columnspan=2, padx=6, pady=6, sticky="w")

        ttk.Button(intro, text="Faire l'inscription", command=self._create_registration).grid(row=1, column=5, padx=8, pady=6, sticky="w")

        self.learner_registrations = ttk.Treeview(frame, columns=("id", "formation", "description", "statut", "numero", "story"), show="headings", height=12)
        for col, width in [
            ("id", 90),
            ("formation", 200),
            ("description", 250),
            ("statut", 120),
            ("numero", 150),
            ("story", 250),
        ]:
            self.learner_registrations.heading(col, text=col.upper())
            self.learner_registrations.column(col, width=width, anchor="w")
        self.learner_registrations.pack(fill="both", expand=True, padx=4, pady=8)
        self._configure_registration_tags(self.learner_registrations)

    def _sync_role_from_selector(self):
        if not self.current_user:
            messagebox.showwarning("Authentification requise", "Connectez-vous pour acceder aux roles.")
            return
        if self.current_role_var.get() != self.current_user["role"]:
            messagebox.showwarning("Acces refuse", "Vous ne pouvez acceder qu'au role connecte.")
            self.current_role_var.set(self.current_user["role"])
            return
        mapping = {"Admin": 0, "Formateur": 1, "Apprenant": 2}
        self.notebook.select(mapping[self.current_role_var.get()])

    def _sync_role_from_tab(self, _event):
        if not self.current_user:
            return
        current_index = self.notebook.index(self.notebook.select())
        role = ["Admin", "Formateur", "Apprenant"][current_index]
        if role != self.current_user["role"]:
            mapping = {"Admin": 0, "Formateur": 1, "Apprenant": 2}
            self.notebook.select(mapping[self.current_user["role"]])
            role = self.current_user["role"]
        self.current_role_var.set(role)

    def _set_app_locked_state(self, locked):
        tab_state = "hidden" if locked else "normal"
        self.notebook.tab(0, state=tab_state)
        self.notebook.tab(1, state=tab_state)
        self.notebook.tab(2, state=tab_state)
        for role, rb in self.role_tabs.items():
            rb.configure(state="disabled" if locked else "normal")
        if locked:
            self.current_role_var.set("Admin")

    def _toggle_password_visibility(self):
        self.password_entry.configure(show="" if self.show_password_var.get() else "*")

    def _login(self):
        role = self.login_role_var.get().strip()
        email = self.login_email_var.get().strip().lower()
        password = self.login_password_var.get().strip()
        if not all([role, email, password]):
            messagebox.showwarning("Champs requis", "Veuillez renseigner role, email et mot de passe.")
            return
        user = next(
            (
                u
                for u in self.users
                if u["email"].lower() == email and u["role"] == role and u.get("password", "") == password
            ),
            None,
        )
        if not user:
            messagebox.showerror("Connexion echouee", "Identifiants invalides pour ce role.")
            return

        self.current_user = user
        self._set_app_locked_state(False)
        mapping = {"Admin": 0, "Formateur": 1, "Apprenant": 2}
        self.notebook.select(mapping[role])
        self.current_role_var.set(role)
        self.login_info_var.set(f"Connecte: {user['name']} ({role})")
        messagebox.showinfo("Connexion reussie", f"Bienvenue {user['name']} ({role}).")

    def _logout(self):
        self.current_user = None
        self._set_app_locked_state(True)
        self.login_info_var.set(
            value="Comptes demo: admin@goinnovation.local/admin123 | formateur@goinnovation.local/formateur123 | apprenant@goinnovation.local/apprenant123"
        )
        messagebox.showinfo("Deconnexion", "Vous etes deconnecte.")

    def _open_forgot_password_window(self):
        win = tk.Toplevel(self)
        win.title("Mot de passe oublie")
        win.geometry("430x220")
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()

        role_var = tk.StringVar(value="Apprenant")
        email_var = tk.StringVar()
        new_pwd_var = tk.StringVar()

        ttk.Label(win, text="Recuperation de mot de passe", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        form = ttk.Frame(win)
        form.pack(fill="x", padx=14, pady=6)

        ttk.Label(form, text="Role").grid(row=0, column=0, padx=4, pady=6, sticky="w")
        ttk.Combobox(form, textvariable=role_var, values=["Admin", "Formateur", "Apprenant"], state="readonly", width=18).grid(row=0, column=1, padx=4, pady=6, sticky="w")
        ttk.Label(form, text="Email").grid(row=1, column=0, padx=4, pady=6, sticky="w")
        ttk.Entry(form, textvariable=email_var, width=32).grid(row=1, column=1, padx=4, pady=6, sticky="w")
        ttk.Label(form, text="Nouveau mot de passe").grid(row=2, column=0, padx=4, pady=6, sticky="w")
        ttk.Entry(form, textvariable=new_pwd_var, width=32, show="*").grid(row=2, column=1, padx=4, pady=6, sticky="w")

        ttk.Button(
            win,
            text="Reinitialiser",
            command=lambda: self._apply_password_reset(win, role_var.get(), email_var.get(), new_pwd_var.get()),
        ).pack(anchor="e", padx=14, pady=10)

    def _apply_password_reset(self, window, role, email, new_password):
        role = role.strip()
        email = email.strip().lower()
        new_password = new_password.strip()
        if not all([role, email, new_password]):
            messagebox.showwarning("Champs requis", "Veuillez remplir role, email et nouveau mot de passe.")
            return
        user = next((u for u in self.users if u["role"] == role and u["email"].lower() == email), None)
        if not user:
            messagebox.showerror("Introuvable", "Aucun utilisateur correspondant.")
            return
        user["password"] = new_password
        if self.login_email_var.get().strip().lower() == email and self.login_role_var.get().strip() == role:
            self.login_password_var.set(new_password)
        window.destroy()
        messagebox.showinfo("Succes", "Mot de passe reinitialise avec succes.")

    def _open_change_password_window(self):
        if not self.current_user:
            messagebox.showwarning("Connexion requise", "Connectez-vous pour changer votre mot de passe.")
            return

        win = tk.Toplevel(self)
        win.title("Changer mot de passe")
        win.geometry("430x260")
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()

        current_pwd_var = tk.StringVar()
        new_pwd_var = tk.StringVar()
        confirm_pwd_var = tk.StringVar()

        ttk.Label(win, text="Changement de mot de passe", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        ttk.Label(win, text=f"Utilisateur: {self.current_user['name']} ({self.current_user['role']})").pack(anchor="w", padx=14, pady=(0, 8))

        form = ttk.Frame(win)
        form.pack(fill="x", padx=14, pady=6)
        ttk.Label(form, text="Mot de passe actuel").grid(row=0, column=0, padx=4, pady=6, sticky="w")
        ttk.Entry(form, textvariable=current_pwd_var, width=30, show="*").grid(row=0, column=1, padx=4, pady=6, sticky="w")
        ttk.Label(form, text="Nouveau mot de passe").grid(row=1, column=0, padx=4, pady=6, sticky="w")
        ttk.Entry(form, textvariable=new_pwd_var, width=30, show="*").grid(row=1, column=1, padx=4, pady=6, sticky="w")
        ttk.Label(form, text="Confirmer mot de passe").grid(row=2, column=0, padx=4, pady=6, sticky="w")
        ttk.Entry(form, textvariable=confirm_pwd_var, width=30, show="*").grid(row=2, column=1, padx=4, pady=6, sticky="w")

        ttk.Button(
            win,
            text="Valider le changement",
            command=lambda: self._apply_password_change(win, current_pwd_var.get(), new_pwd_var.get(), confirm_pwd_var.get()),
        ).pack(anchor="e", padx=14, pady=10)

    def _apply_password_change(self, window, current_password, new_password, confirm_password):
        if not self.current_user:
            messagebox.showwarning("Connexion requise", "Connectez-vous pour changer le mot de passe.")
            return
        current_password = current_password.strip()
        new_password = new_password.strip()
        confirm_password = confirm_password.strip()
        if not all([current_password, new_password, confirm_password]):
            messagebox.showwarning("Champs requis", "Veuillez renseigner tous les champs.")
            return
        if self.current_user.get("password", "") != current_password:
            messagebox.showerror("Erreur", "Mot de passe actuel incorrect.")
            return
        if new_password != confirm_password:
            messagebox.showerror("Erreur", "La confirmation ne correspond pas au nouveau mot de passe.")
            return
        self.current_user["password"] = new_password
        self.login_password_var.set(new_password)
        window.destroy()
        messagebox.showinfo("Succes", "Mot de passe modifie avec succes.")

    def _update_training_descriptions(self, _event=None):
        selected_title = self.training_title_var.get()
        descriptions = TRAINING_DATA.get(selected_title, [])
        self.training_desc_combo["values"] = descriptions
        if descriptions:
            self.training_desc_var.set(descriptions[0])

    def _update_learner_descriptions(self, _event=None):
        selected_title = self.learner_training_var.get()
        descriptions = TRAINING_DATA.get(selected_title, [])
        self.learner_desc_combo["values"] = descriptions
        if descriptions:
            self.learner_description_var.set(descriptions[0])

    def _create_user(self):
        role = self.admin_user_role.get().strip()
        name = self.admin_user_name.get().strip()
        email = self.admin_user_email.get().strip()
        if not name or not email:
            messagebox.showwarning("Champs requis", "Veuillez renseigner le nom et l'email.")
            return
        password = (name.split()[0].lower() + "123") if name else "welcome123"
        user_id = f"U{len(self.users)+1:03}"
        self.users.append({"id": user_id, "role": role, "name": name, "email": email, "password": password})
        self.admin_user_name.set("")
        self.admin_user_email.set("")
        self._refresh_all_views()
        messagebox.showinfo("Succes", f"Compte {role} cree avec succes. Mot de passe temporaire: {password}")

    def _save_training(self):
        title = self.training_title_var.get().strip()
        description = self.training_desc_var.get().strip()
        duration = self.training_duration_var.get().strip()
        cost = self.training_cost_var.get().strip()
        trainer = self.training_trainer_var.get().strip()
        try:
            capacity = int(self.training_capacity_var.get().strip())
        except ValueError:
            messagebox.showerror("Erreur", "La capacite doit etre un nombre.")
            return

        if not all([title, description, duration, cost, trainer]):
            messagebox.showwarning("Champs requis", "Veuillez remplir tous les champs formation.")
            return

        existing = next((t for t in self.trainings if t["title"] == title and t["description"] == description), None)
        if existing:
            existing.update(
                {
                    "duration": duration,
                    "cost": cost,
                    "capacity": capacity,
                    "assigned_trainer": trainer,
                }
            )
            msg = "Formation mise a jour."
        else:
            self.trainings.append(
                {
                    "id": f"F{len(self.trainings)+1:03}",
                    "title": title,
                    "description": description,
                    "duration": duration,
                    "cost": cost,
                    "capacity": capacity,
                    "assigned_trainer": trainer,
                }
            )
            msg = "Formation creee."
        self._refresh_all_views()
        messagebox.showinfo("Succes", msg)

    def _create_session(self):
        training = self.session_training_var.get().strip()
        date_str = self.session_date_var.get().strip()
        time_str = self.session_time_var.get().strip()
        room = self.session_room_var.get().strip()
        trainer = self.session_trainer_var.get().strip()

        if not all([training, date_str, time_str, room, trainer]):
            messagebox.showwarning("Champs requis", "Veuillez remplir tous les champs session.")
            return

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Format invalide", "Date invalide. Utilisez YYYY-MM-DD.")
            return

        session_id = f"S{len(self.sessions)+1:03}"
        self.sessions.append(
            {
                "id": session_id,
                "training_title": training,
                "date": date_str,
                "time": time_str,
                "room": room,
                "trainer": trainer,
                "presence_count": 0,
            }
        )
        self._refresh_all_views()
        messagebox.showinfo("Succes", f"Session {session_id} planifiee.")

    def _create_registration(self):
        name = self.learner_name_var.get().strip()
        email = self.learner_email_var.get().strip()
        role = self.learner_role_var.get().strip()
        training = self.learner_training_var.get().strip()
        description = self.learner_description_var.get().strip()

        if not all([name, email, role, training, description]):
            messagebox.showwarning("Champs requis", "Veuillez remplir tous les champs d'inscription.")
            return

        user = next((u for u in self.users if u["email"].lower() == email.lower()), None)
        if not user:
            user_id = f"U{len(self.users)+1:03}"
            user = {"id": user_id, "role": role, "name": name, "email": email, "password": "participant123"}
            self.users.append(user)

        already_registered = any(
            r["user_email"].lower() == email.lower()
            and r["training_title"] == training
            and r["description"] == description
            and r["status"] in {"En attente", "Validee"}
            for r in self.registrations
        )
        if already_registered:
            messagebox.showwarning("Doublon detecte", "Cette personne a deja une inscription active pour cette formation.")
            return

        registration_id = f"R{self.registration_counter:04}"
        self.registration_counter += 1

        registration = {
            "id": registration_id,
            "user_name": user["name"],
            "user_email": user["email"],
            "user_role": role,
            "training_title": training,
            "description": description,
            "status": "En attente",
            "payment_status": "non paye",
            "registration_number": f"INS-{datetime.now().strftime('%Y%m%d')}-{self.registration_counter:03}",
            "story_points": 3,
            "acceptance_criteria": "Formulaire valide; numero unique genere; visible pour validation admin.",
            "created_by_role": role,
            "score": "",
            "feedback": "",
        }
        self.registrations.append(registration)
        self._refresh_all_views()
        self.selected_registration_id_var.set(registration_id)
        if self.current_user and self.current_user["role"] == "Admin" and self.registration_tree.exists(registration_id):
            self.registration_tree.selection_set(registration_id)
            self.registration_tree.focus(registration_id)
        messagebox.showinfo(
            "Inscription enregistree",
            "Inscription creee. Connectez-vous en Admin pour selectionner cette inscription et la valider.",
        )

    def _update_registration_status(self, new_status):
        if not self.current_user or self.current_user["role"] != "Admin":
            messagebox.showwarning("Acces refuse", "Seul un administrateur peut valider une inscription.")
            return
        selected = self.registration_tree.selection()
        if not selected:
            messagebox.showwarning("Selection requise", "Selectionnez une inscription dans la table.")
            return
        reg_id = selected[0]
        registration = next((r for r in self.registrations if r["id"] == reg_id), None)
        if not registration:
            messagebox.showerror("Erreur", "Inscription introuvable.")
            return

        registration["status"] = new_status
        self._refresh_all_views()
        self.selected_registration_id_var.set(reg_id)
        messagebox.showinfo("Mise a jour", f"Inscription {reg_id} -> {new_status}")

    def _delete_selected_registration(self):
        selected = self.registration_tree.selection()
        if not selected:
            messagebox.showwarning("Selection requise", "Selectionnez une inscription.")
            return
        reg_id = selected[0]
        self.registrations = [r for r in self.registrations if r["id"] != reg_id]
        self._refresh_all_views()
        self.selected_registration_id_var.set("")
        messagebox.showinfo("Supprime", f"Inscription {reg_id} supprimee.")

    def _update_payment_status(self, payment_status):
        if not self.current_user or self.current_user["role"] != "Admin":
            messagebox.showwarning("Acces refuse", "Seul un administrateur peut modifier le paiement.")
            return
        selected = self.registration_tree.selection()
        if not selected:
            messagebox.showwarning("Selection requise", "Selectionnez une inscription dans la table.")
            return
        reg_id = selected[0]
        registration = next((r for r in self.registrations if r["id"] == reg_id), None)
        if not registration:
            messagebox.showerror("Erreur", "Inscription introuvable.")
            return
        registration["payment_status"] = payment_status
        self._refresh_all_views()
        self.selected_registration_id_var.set(reg_id)
        messagebox.showinfo("Paiement", f"Statut paiement {reg_id} -> {payment_status}")

    def _on_registration_selected(self, _event=None):
        selected = self.registration_tree.selection()
        self.selected_registration_id_var.set(selected[0] if selected else "")

    def _configure_registration_tags(self, tree_widget):
        tree_widget.tag_configure("status_validee", foreground="#166534")
        tree_widget.tag_configure("status_refusee", foreground="#b91c1c")
        tree_widget.tag_configure("status_attente", foreground="#9a3412")
        tree_widget.tag_configure("payment_paye", background="#dcfce7")
        tree_widget.tag_configure("payment_non_paye", background="#fee2e2")

    def _registration_tags(self, registration):
        tags = []
        status = registration.get("status", "")
        payment = registration.get("payment_status", "non paye")
        if status == "Validee":
            tags.append("status_validee")
        elif status == "Refusee":
            tags.append("status_refusee")
        else:
            tags.append("status_attente")

        if payment == "paye":
            tags.append("payment_paye")
        else:
            tags.append("payment_non_paye")
        return tuple(tags)

    def _save_feedback(self):
        reg_id = self.feedback_registration_var.get().split(" - ")[0].strip()
        if not reg_id:
            messagebox.showwarning("Selection requise", "Selectionnez une inscription.")
            return
        registration = next((r for r in self.registrations if r["id"] == reg_id), None)
        if not registration:
            messagebox.showerror("Erreur", "Inscription introuvable.")
            return
        registration["score"] = self.feedback_note_var.get().strip()
        registration["feedback"] = self.feedback_comment_var.get().strip()
        registration["acceptance_criteria"] = "Notes et feedback visibles par le participant."
        registration["story_points"] = 2
        self._refresh_all_views()
        messagebox.showinfo("Succes", "Evaluation enregistree.")

    def _refresh_all_views(self):
        self._refresh_trainers()
        self._refresh_admin_registration_tree()
        self._refresh_training_and_session_lists()
        self._refresh_trainer_view()
        self._refresh_learner_view()

    def _refresh_trainers(self):
        trainer_names = [u["name"] for u in self.users if u["role"] == "Formateur"]
        if not trainer_names:
            trainer_names = ["Formateur Demo"]
        self.training_trainer_combo["values"] = trainer_names
        self.session_trainer_combo["values"] = trainer_names
        if self.training_trainer_var.get() not in trainer_names:
            self.training_trainer_var.set(trainer_names[0])
        if self.session_trainer_var.get() not in trainer_names:
            self.session_trainer_var.set(trainer_names[0])

    def _refresh_admin_registration_tree(self):
        for item in self.registration_tree.get_children():
            self.registration_tree.delete(item)
        for reg in self.registrations:
            self.registration_tree.insert(
                "",
                "end",
                iid=reg["id"],
                values=(
                    reg["id"],
                    reg["user_name"],
                    reg["user_role"],
                    reg["training_title"],
                    reg["description"],
                    reg["status"],
                    reg.get("payment_status", "non paye"),
                    reg["story_points"],
                    reg["acceptance_criteria"],
                ),
                tags=self._registration_tags(reg),
            )
        selected = self.selected_registration_id_var.get().strip()
        if selected and self.registration_tree.exists(selected):
            self.registration_tree.selection_set(selected)
            self.registration_tree.focus(selected)

    def _export_reports_pdf(self):
        report_lines = [
            f"Rapport Global - {COMPANY_NAME}",
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            f"Nombre total d'utilisateurs: {len(self.users)}",
            f"Nombre total de formations: {len(self.trainings)}",
            f"Nombre total de sessions: {len(self.sessions)}",
            f"Nombre total d'inscriptions: {len(self.registrations)}",
            "",
            "Statut des inscriptions:",
        ]

        statuses = ["En attente", "Validee", "Refusee"]
        for status in statuses:
            count = sum(1 for reg in self.registrations if reg["status"] == status)
            report_lines.append(f"- {status}: {count}")
        report_lines.append(f"- Paiement paye: {sum(1 for reg in self.registrations if reg.get('payment_status') == 'paye')}")
        report_lines.append(f"- Paiement non paye: {sum(1 for reg in self.registrations if reg.get('payment_status', 'non paye') == 'non paye')}")

        report_lines.append("")
        report_lines.append("Detail des inscriptions:")
        for reg in self.registrations:
            report_lines.append(
                f"{reg['id']} | {reg['user_name']} | {reg['training_title']} | {reg['status']} | SP {reg['story_points']}"
            )

        path = os.path.join(os.getcwd(), f"rapport_gestion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        try:
            self._write_simple_pdf(path, report_lines)
            messagebox.showinfo("Export PDF", f"Rapport PDF genere avec succes:\n{path}")
        except Exception as exc:
            messagebox.showerror("Erreur export PDF", f"Echec export PDF: {exc}")

    def _write_simple_pdf(self, path, lines):
        def escape_pdf_text(value):
            return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

        object_offsets = []
        objects = []

        font_object = "2 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
        objects.append(font_object)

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

        page_object = "4 0 obj\n<< /Type /Page /Parent 5 0 R /MediaBox [0 0 595 842] /Contents 3 0 R /Resources << /Font << /F1 2 0 R >> >> >>\nendobj\n"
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
            pdf_file.write(f"xref\n0 {len(ordered_objects)+1}\n".encode("ascii"))
            pdf_file.write(b"0000000000 65535 f \n")
            for offset in object_offsets:
                pdf_file.write(f"{offset:010} 00000 n \n".encode("ascii"))
            pdf_file.write(
                (
                    f"trailer\n<< /Size {len(ordered_objects)+1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF"
                ).encode("ascii")
            )

    def _refresh_training_and_session_lists(self):
        self.training_list.delete(0, "end")
        for training in self.trainings:
            line = (
                f"{training['id']} | {training['title']} | {training['description']} | "
                f"Duree: {training['duration']} | Cout: {training['cost']} | Places: {training['capacity']}"
            )
            self.training_list.insert("end", line)

        self.session_list.delete(0, "end")
        for session in self.sessions:
            participant_count = sum(
                1 for r in self.registrations if r["training_title"] == session["training_title"] and r["status"] == "Validee"
            )
            line = (
                f"{session['id']} | {session['training_title']} | {session['date']} {session['time']} | "
                f"{session['room']} | Formateur: {session['trainer']} | Participants: {participant_count}"
            )
            self.session_list.insert("end", line)

    def _refresh_trainer_view(self):
        for item in self.trainer_sessions.get_children():
            self.trainer_sessions.delete(item)
        for session in self.sessions:
            participant_count = sum(
                1 for r in self.registrations if r["training_title"] == session["training_title"] and r["status"] == "Validee"
            )
            self.trainer_sessions.insert(
                "",
                "end",
                values=(
                    session["id"],
                    session["training_title"],
                    session["date"],
                    session["time"],
                    session["room"],
                    participant_count,
                ),
            )
        valid_registrations = [r for r in self.registrations if r["status"] == "Validee"]
        combo_values = [f"{r['id']} - {r['user_name']} - {r['training_title']}" for r in valid_registrations]
        self.feedback_registration_combo["values"] = combo_values
        if combo_values and self.feedback_registration_var.get() not in combo_values:
            self.feedback_registration_var.set(combo_values[0])
        if not combo_values:
            self.feedback_registration_var.set("")

    def _refresh_learner_view(self):
        for item in self.learner_registrations.get_children():
            self.learner_registrations.delete(item)
        email = self.learner_email_var.get().strip().lower()
        shown = [r for r in self.registrations if r["user_email"].lower() == email] if email else self.registrations
        for reg in shown:
            story_context = f"SP:{reg['story_points']} | Critere: {reg['acceptance_criteria']}"
            self.learner_registrations.insert(
                "",
                "end",
                values=(
                    reg["id"],
                    reg["training_title"],
                    reg["description"],
                    reg["status"],
                    reg["registration_number"],
                    story_context,
                ),
                tags=self._registration_tags(reg),
            )


if __name__ == "__main__":
    app = TrainingManagementApp()
    app.mainloop()
