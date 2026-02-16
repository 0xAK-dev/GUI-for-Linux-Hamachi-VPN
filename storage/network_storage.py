import os
import json

class NetworkStorage:
    def __init__(self):
        self.file = os.path.expanduser("~/.config/hamachi_gui/networks.json")
        os.makedirs(os.path.dirname(self.file), exist_ok=True)
        self.data = {
            "created": {},
            "joined": {}
        }
        self.load()

    def load(self):
        if os.path.exists(self.file):
            with open(self.file, "r", encoding="utf-8") as f:
                self.data.update(json.load(f))

    def save(self):
        with open(self.file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4)

    # ---------- CREATED ----------
    def add_created(self, name, password):
        self.data["created"][name] = {
            "password": password
        }
        self.save()

    def delete_created(self, name) -> bool:
        if name not in self.data["created"]:
            return False

        del(self.data["created"][name])
        self.save()

        return True

    # ---------- JOINED ----------
    def add_joined(self, name, password):
        self.data["joined"][name] = {
            "password": password
        }
        self.save()

    def delete_joined(self, name):
        if name not in self.data["joined"]:
            return False

        del(self.data["joined"][name])
        self.save()

        return True

    @property
    def get_created_names(self):
        return self.data["created"].keys()

    @property
    def get_joined_names(self):
        return self.data["joined"].keys()

    def get_password(self, name):
        if name not in self.data["joined"]:
            return None

        return self.data["joined"][name].get('password')
