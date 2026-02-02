import tkinter as tk
from tkinter import messagebox, ttk
import json
import os


class ContactManager:
    def __init__(self, root):
        """
        Initialise l'application de gestion de contacts
        :param root: Fenêtre principale Tkinter
        """
        self.root = root
        self.root.title("Gestionnaire de Contacts")
        self.root.geometry("800x600")
        self.contacts = []
        self.filename = "contacts.json"

        # Charger les contacts existants
        self.load_contacts()

        # Configuration du style
        self.setup_styles()

        # Création de l'interface
        self.create_widgets()

        # Afficher les contacts
        self.display_contacts()

    def setup_styles(self):
        """Configure les styles pour l'application"""
        style = ttk.Style()
        style.configure("TFrame", background="#f0f0f0")
        style.configure("TLabel", background="#f0f0f0", font=('Arial', 10))
        style.configure("TButton", font=('Arial', 10), padding=5)
        style.configure("Header.TLabel", font=('Arial', 12, 'bold'))
        style.map("TButton",
                  foreground=[('active', 'black'), ('!active', 'black')],
                  background=[('active', '#d9d9d9'), ('!active', '#f0f0f0')])

    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        # Frame principal
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame pour le formulaire
        self.form_frame = ttk.LabelFrame(self.main_frame, text="Ajouter/Modifier un contact", padding=10)
        self.form_frame.pack(fill=tk.X, pady=(0, 10))

        # Champs du formulaire
        ttk.Label(self.form_frame, text="Nom:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.name_entry = ttk.Entry(self.form_frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Prénom:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.firstname_entry = ttk.Entry(self.form_frame, width=30)
        self.firstname_entry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Téléphone:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.phone_entry = ttk.Entry(self.form_frame, width=30)
        self.phone_entry.grid(row=2, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Email:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.email_entry = ttk.Entry(self.form_frame, width=30)
        self.email_entry.grid(row=3, column=1, padx=5, pady=2)

        # Boutons du formulaire
        self.button_frame = ttk.Frame(self.form_frame)
        self.button_frame.grid(row=4, column=0, columnspan=2, pady=10)

        self.add_button = ttk.Button(self.button_frame, text="Ajouter", command=self.add_contact)
        self.add_button.pack(side=tk.LEFT, padx=5)

        self.update_button = ttk.Button(self.button_frame, text="Modifier", command=self.update_contact,
                                        state=tk.DISABLED)
        self.update_button.pack(side=tk.LEFT, padx=5)

        self.clear_button = ttk.Button(self.button_frame, text="Effacer", command=self.clear_form)
        self.clear_button.pack(side=tk.LEFT, padx=5)

        # Liste des contacts
        self.list_frame = ttk.LabelFrame(self.main_frame, text="Liste des contacts", padding=10)
        self.list_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview pour afficher les contacts
        self.contact_tree = ttk.Treeview(self.list_frame, columns=("ID", "Nom", "Prénom", "Téléphone", "Email"),
                                         show="headings")

        # Configuration des colonnes
        self.contact_tree.heading("ID", text="ID", anchor=tk.W)
        self.contact_tree.heading("Nom", text="Nom", anchor=tk.W)
        self.contact_tree.heading("Prénom", text="Prénom", anchor=tk.W)
        self.contact_tree.heading("Téléphone", text="Téléphone", anchor=tk.W)
        self.contact_tree.heading("Email", text="Email", anchor=tk.W)

        self.contact_tree.column("ID", width=50, stretch=tk.NO)
        self.contact_tree.column("Nom", width=150)
        self.contact_tree.column("Prénom", width=150)
        self.contact_tree.column("Téléphone", width=150)
        self.contact_tree.column("Email", width=200)

        # Scrollbar
        scrollbar = ttk.Scrollbar(self.list_frame, orient=tk.VERTICAL, command=self.contact_tree.yview)
        self.contact_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.contact_tree.pack(fill=tk.BOTH, expand=True)

        # Boutons pour la liste
        self.list_button_frame = ttk.Frame(self.list_frame)
        self.list_button_frame.pack(fill=tk.X, pady=(10, 0))

        self.delete_button = ttk.Button(self.list_button_frame, text="Supprimer", command=self.delete_contact)
        self.delete_button.pack(side=tk.LEFT, padx=5)

        self.search_frame = ttk.Frame(self.list_button_frame)
        self.search_frame.pack(side=tk.RIGHT)

        ttk.Label(self.search_frame, text="Rechercher:").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(self.search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_contacts)

        # Événements
        self.contact_tree.bind("<ButtonRelease-1>", self.select_contact)

    def load_contacts(self):
        """Charge les contacts depuis le fichier JSON"""
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                try:
                    self.contacts = json.load(f)
                except json.JSONDecodeError:
                    self.contacts = []
        else:
            self.contacts = []

    def save_contacts(self):
        """Sauvegarde les contacts dans le fichier JSON"""
        with open(self.filename, 'w') as f:
            json.dump(self.contacts, f, indent=4)

    def display_contacts(self):
        """Affiche tous les contacts dans le Treeview"""
        # Effacer les entrées existantes
        for item in self.contact_tree.get_children():
            self.contact_tree.delete(item)

        # Ajouter les contacts
        for contact in self.contacts:
            self.contact_tree.insert("", tk.END, values=(
                contact["id"],
                contact["nom"],
                contact["prenom"],
                contact["telephone"],
                contact["email"]
            ))

    def add_contact(self):
        """Ajoute un nouveau contact"""
        nom = self.name_entry.get().strip()
        prenom = self.firstname_entry.get().strip()
        telephone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        if not nom or not prenom:
            messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires")
            return

        # Créer un nouvel ID
        new_id = max([contact["id"] for contact in self.contacts]) + 1 if self.contacts else 1

        new_contact = {
            "id": new_id,
            "nom": nom,
            "prenom": prenom,
            "telephone": telephone,
            "email": email
        }

        self.contacts.append(new_contact)
        self.save_contacts()
        self.display_contacts()
        self.clear_form()

        messagebox.showinfo("Succès", "Contact ajouté avec succès")

    def update_contact(self):
        """Met à jour un contact existant"""
        selected_item = self.contact_tree.focus()
        if not selected_item:
            messagebox.showerror("Erreur", "Aucun contact sélectionné")
            return

        item_data = self.contact_tree.item(selected_item)
        contact_id = item_data["values"][0]

        nom = self.name_entry.get().strip()
        prenom = self.firstname_entry.get().strip()
        telephone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        if not nom or not prenom:
            messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires")
            return

        # Trouver et mettre à jour le contact
        for contact in self.contacts:
            if contact["id"] == contact_id:
                contact["nom"] = nom
                contact["prenom"] = prenom
                contact["telephone"] = telephone
                contact["email"] = email
                break

        self.save_contacts()
        self.display_contacts()
        self.clear_form()
        self.update_button.config(state=tk.DISABLED)
        self.add_button.config(state=tk.NORMAL)

        messagebox.showinfo("Succès", "Contact mis à jour avec succès")

    def delete_contact(self):
        """Supprime le contact sélectionné"""
        selected_item = self.contact_tree.focus()
        if not selected_item:
            messagebox.showerror("Erreur", "Aucun contact sélectionné")
            return

        if not messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer ce contact ?"):
            return

        item_data = self.contact_tree.item(selected_item)
        contact_id = item_data["values"][0]

        # Supprimer le contact
        self.contacts = [contact for contact in self.contacts if contact["id"] != contact_id]
        self.save_contacts()
        self.display_contacts()
        self.clear_form()
        self.update_button.config(state=tk.DISABLED)
        self.add_button.config(state=tk.NORMAL)

        messagebox.showinfo("Succès", "Contact supprimé avec succès")

    def select_contact(self, event):
        """Remplit le formulaire avec les données du contact sélectionné"""
        selected_item = self.contact_tree.focus()
        if not selected_item:
            return

        item_data = self.contact_tree.item(selected_item)

        self.clear_form()

        self.name_entry.insert(0, item_data["values"][1])
        self.firstname_entry.insert(0, item_data["values"][2])
        self.phone_entry.insert(0, item_data["values"][3])
        self.email_entry.insert(0, item_data["values"][4])

        self.update_button.config(state=tk.NORMAL)
        self.add_button.config(state=tk.DISABLED)

    def clear_form(self):
        """Efface tous les champs du formulaire"""
        self.name_entry.delete(0, tk.END)
        self.firstname_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)

        self.update_button.config(state=tk.DISABLED)
        self.add_button.config(state=tk.NORMAL)

    def search_contacts(self, event):
        """Filtre les contacts en fonction de la recherche"""
        search_term = self.search_entry.get().lower()

        for item in self.contact_tree.get_children():
            item_data = self.contact_tree.item(item)
            values = [str(v).lower() for v in item_data["values"]]

            if any(search_term in value for value in values):
                self.contact_tree.item(item, tags=('visible',))
            else:
                self.contact_tree.item(item, tags=('hidden',))

        self.contact_tree.tag_configure('visible', display='')
        self.contact_tree.tag_configure('hidden', display='none')


if __name__ == "__main__":
    root = tk.Tk()
    app = ContactManager(root)
    root.mainloop()