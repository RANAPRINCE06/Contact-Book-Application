"""
Contact data model and related utilities.
"""
from dataclasses import dataclass, field
from typing import Optional
import uuid


CATEGORIES = {
    "Work":     "#00D4FF",
    "Family":   "#FF6B9D",
    "Friend":   "#A8FF78",
    "Other":    "#FFB347",
}

AVATAR_COLORS = [
    "#FF6B6B", "#FF8E53", "#FFC947", "#A8FF78",
    "#00D4FF", "#6C63FF", "#FF6B9D", "#47FFD1",
]


@dataclass
class Contact:
    name: str
    phone: str
    email: str = ""
    category: str = "Other"
    favorite: bool = False
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        return {
            "id":       self.id,
            "name":     self.name,
            "phone":    self.phone,
            "email":    self.email,
            "category": self.category,
            "favorite": self.favorite,
            "notes":    self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Contact":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data["name"],
            phone=data["phone"],
            email=data.get("email", ""),
            category=data.get("category", "Other"),
            favorite=data.get("favorite", False),
            notes=data.get("notes", ""),
        )

    @property
    def initials(self) -> str:
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[:2].upper() if self.name else "?"

    @property
    def avatar_color(self) -> str:
        idx = sum(ord(c) for c in self.name) % len(AVATAR_COLORS)
        return AVATAR_COLORS[idx]

    @property
    def category_color(self) -> str:
        return CATEGORIES.get(self.category, "#FFB347")
