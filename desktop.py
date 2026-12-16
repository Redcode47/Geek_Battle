import tkinter as tk
from tkinter import messagebox, simpledialog
import requests

APP_NAME = "GEEK BATTLE"
API_URL = "https://REMPLACE-MOI.onrender.com"  # Remplacer par l'URL de ton serveur Render
MAX_SCORE = 1_000_000_000

class GeekBattle:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("760x620")
        self.root.configure(bg="#0b1020")
        self.token = None
        self.player = None
        self.build_login()

    def label(self, parent, text, size=12, color="#eaf0ff", bold=False):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def build_login(self):
        for w in self.root.winfo_children(): w.destroy()
        self.root.configure(bg="#0b1020")
        self.label(self.root, "GEEK BATTLE", 30, "#66aaff", True).pack(pady=(55, 8))
        self.label(self.root, "Qui est le plus geek ?", 13, "#aab7d4").pack(pady=5)
        box = tk.Frame(self.root, bg="#151f38", padx=35, pady=30)
        box.pack(pady=35)
        self.label(box, "Choisis ton joueur", 14, "#ffffff", True).pack(pady=10)
        self.player_var = tk.StringVar(value="1")
        for value, name in [("1", "Joueur 1"), ("2", "Joueur 2")]:
            tk.Radiobutton(box, text=name, variable=self.player_var, value=value,
                           bg="#151f38", fg="white", selectcolor="#26385e",
                           activebackground="#151f38", activeforeground="white").pack(anchor="w")
        self.pin_entry = tk.Entry(box, show="•", font=("Segoe UI", 14), width=22)
        self.pin_entry.pack(pady=15)
        self.pin_entry.insert(0, "")
        tk.Button(box, text="SE CONNECTER", command=self.login, bg="#2878e8", fg="white",
                  font=("Segoe UI", 11, "bold"), relief="flat", padx=20, pady=10).pack(pady=8)
        self.label(self.root, "Chaque joueur se connecte avec son propre code.", 10, "#8290ad").pack()

    def login(self):
        try:
            r = requests.post(API_URL + "/api/login",
                              json={"player": self.player_var.get(), "pin": self.pin_entry.get()},
                              timeout=15)
            if r.status_code != 200:
                raise ValueError(r.json().get("error", "Connexion refusée."))
            self.token = r.json()["token"]
            self.player = r.json()["player"]
            self.build_dashboard()
            self.refresh()
        except Exception as e:
            messagebox.showerror("Connexion impossible", str(e))

    def api(self, method, path, **kwargs):
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = "Bearer " + self.token
        r = requests.request(method, API_URL + path, headers=headers, timeout=15, **kwargs)
        if r.status_code >= 400:
            try: msg = r.json().get("error", r.text)
            except Exception: msg = r.text
            raise ValueError(msg)
        return r.json()

    def build_dashboard(self):
        for w in self.root.winfo_children(): w.destroy()
        self.root.configure(bg="#0b1020")
        top = tk.Frame(self.root, bg="#0b1020")
        top.pack(fill="x", padx=25, pady=20)
        self.label(top, "GEEK BATTLE", 25, "#66aaff", True).pack(side="left")
        tk.Button(top, text="Déconnexion", command=self.build_login, bg="#26324d", fg="white",
                  relief="flat").pack(side="right")
        self.label(self.root, "CLASSEMENT DES GEEKS", 13, "#aab7d4", True).pack(pady=5)
        cards = tk.Frame(self.root, bg="#0b1020")
        cards.pack(fill="x", padx=25, pady=20)
        self.score_labels = {}
        for p, title in [("1", "JOUEUR 1"), ("2", "JOUEUR 2")]:
            card = tk.Frame(cards, bg="#151f38", padx=20, pady=22)
            card.pack(side="left", expand=True, fill="both", padx=8)
            self.label(card, title, 13, "#9eb5e8", True).pack()
            lbl = self.label(card, "0", 25, "#ffffff", True)
            lbl.pack(pady=12)
            self.score_labels[p] = lbl
        self.label(self.root, "AJOUTER DES POINTS À TON COMPTE", 12, "#aab7d4", True).pack(pady=(10,5))
        controls = tk.Frame(self.root, bg="#0b1020")
        controls.pack(pady=8)
        self.amount = tk.Entry(controls, font=("Segoe UI", 14), width=22, justify="center")
        self.amount.insert(0, "100")
        self.amount.pack(side="left", padx=8)
        tk.Button(controls, text="+ AJOUTER", command=self.add_points, bg="#2878e8", fg="white",
                  font=("Segoe UI", 11, "bold"), relief="flat", padx=18, pady=10).pack(side="left", padx=8)
        self.label(self.root, "Historique récent", 13, "#aab7d4", True).pack(pady=(20,5))
        self.history = tk.Listbox(self.root, bg="#151f38", fg="#eaf0ff", bd=0,
                                  font=("Segoe UI", 10), height=9, highlightthickness=0)
        self.history.pack(fill="both", expand=True, padx=35, pady=(0,20))

    def refresh(self):
        try:
            data = self.api("GET", "/api/state")
            for p in ("1", "2"):
                field = "player1_score" if p == "1" else "player2_score"
                self.score_labels[p].config(text=f'{data["scores"][field]:,}'.replace(",", " "))
            self.history.delete(0, tk.END)
            for item in data["history"]:
                name = "Joueur " + str(item["player"])
                self.history.insert(tk.END, f'{name} : +{item["change"]:,}  →  {item["new_score"]:,}'.replace(",", " "))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def add_points(self):
        try:
            amount = int(self.amount.get().strip())
            if amount <= 0:
                raise ValueError("Entre un nombre positif.")
            self.api("POST", "/api/points", json={"amount": amount})
            self.refresh()
        except Exception as e:
            messagebox.showerror("Impossible d'ajouter les points", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    GeekBattle(root)
    root.mainloop()
