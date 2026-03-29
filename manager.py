"""
ContactManager: handles all data operations with JSON persistence.
"""
import json
import os
import csv
from typing import List, Optional, Callable
from contact import Contact


DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "contacts.json")


class ContactManager:
    def __init__(self, path: str = DATA_PATH):
        self.path = os.path.abspath(path)
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self._contacts: List[Contact] = []
        self._listeners: List[Callable] = []
        self.load()

    # ── Persistence ──────────────────────────────────────────────────────────

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self._contacts = [Contact.from_dict(d) for d in data]
            except Exception:
                self._contacts = []
        else:
            self._contacts = []
            self._seed_demo_data()
            self.save()

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in self._contacts], f, indent=2, ensure_ascii=False)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def add(self, contact: Contact):
        self._contacts.append(contact)
        self.save()
        self._notify()

    def update(self, contact: Contact):
        for i, c in enumerate(self._contacts):
            if c.id == contact.id:
                self._contacts[i] = contact
                break
        self.save()
        self._notify()

    def delete(self, contact_id: str):
        self._contacts = [c for c in self._contacts if c.id != contact_id]
        self.save()
        self._notify()

    def toggle_favorite(self, contact_id: str):
        for c in self._contacts:
            if c.id == contact_id:
                c.favorite = not c.favorite
                break
        self.save()
        self._notify()

    # ── Queries ───────────────────────────────────────────────────────────────

    def all(self) -> List[Contact]:
        return sorted(self._contacts, key=lambda c: c.name.lower())

    def favorites(self) -> List[Contact]:
        return [c for c in self.all() if c.favorite]

    def search(self, query: str) -> List[Contact]:
        q = query.strip().lower()
        if not q:
            return self.all()
        return [
            c for c in self.all()
            if q in c.name.lower()
            or q in c.phone.lower()
            or q in c.email.lower()
            or q in c.category.lower()
        ]

    def stats(self) -> dict:
        all_c = self.all()
        from contact import CATEGORIES
        cats = {k: 0 for k in CATEGORIES}
        for c in all_c:
            if c.category in cats:
                cats[c.category] += 1
        return {
            "total":     len(all_c),
            "favorites": len(self.favorites()),
            "categories": cats,
        }

    # ── Export ────────────────────────────────────────────────────────────────

    def export_csv(self, filepath: str):
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name","phone","email","category","favorite","notes"])
            writer.writeheader()
            for c in self.all():
                writer.writerow({
                    "name": c.name, "phone": c.phone, "email": c.email,
                    "category": c.category, "favorite": c.favorite, "notes": c.notes,
                })

    def export_json(self, filepath: str):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in self.all()], f, indent=2, ensure_ascii=False)

    # ── Observer ─────────────────────────────────────────────────────────────

    def subscribe(self, fn: Callable):
        self._listeners.append(fn)

    def _notify(self):
        for fn in self._listeners:
            fn()

    # ── Demo Data ─────────────────────────────────────────────────────────────

    def _seed_demo_data(self):
        demos = [
            Contact("Alex Rivera",    "+1 555-0101", "alex@example.com",   "Work",   True),
            Contact("Jordan Lee",     "+1 555-0102", "jordan@example.com", "Friend", True),
            Contact("Morgan Chen",    "+1 555-0103", "morgan@example.com", "Work",   False),
            Contact("Taylor Brooke",  "+1 555-0104", "taylor@example.com", "Family", True),
            Contact("Sam Patel",      "+1 555-0105", "sam@example.com",    "Friend", False),
            Contact("Casey Kim",      "+1 555-0106", "casey@example.com",  "Work",   False),
            Contact("Robin Shah",     "+1 555-0107", "robin@example.com",  "Other",  False),
            Contact("Dana Torres",    "+1 555-0108", "dana@example.com",   "Family", False),
        ]
        self._contacts = demos
