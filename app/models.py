"""Modelos de dominio (paradigma orientado a objetos)."""
from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class Ability:
    id: int
    agent_uuid: str
    slot: str
    name: str
    description: str
    icon: Optional[str]

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["agent_uuid"], row["slot"], row["name"],
                   row["description"] or "", row["icon"])

    def to_dict(self):
        return asdict(self)


@dataclass
class Agent:
    uuid: str
    name: str
    description: str
    role: str
    role_icon: Optional[str]
    icon: Optional[str]
    portrait: Optional[str]
    killfeed_icon: Optional[str]
    background: Optional[str]
    release_year: Optional[int]
    colors: Optional[str]
    abilities: list = field(default_factory=list)

    @classmethod
    def from_row(cls, row):
        return cls(row["uuid"], row["name"], row["description"] or "", row["role"],
                   row["role_icon"], row["icon"], row["portrait"], row["killfeed_icon"],
                   row["background"], row["release_year"], row["colors"])

    def to_dict(self, with_abilities=True):
        data = asdict(self)
        data["abilities"] = [a.to_dict() for a in self.abilities] if with_abilities else []
        return data

    def summary(self):
        return {"uuid": self.uuid, "name": self.name, "role": self.role,
                "icon": self.icon, "portrait": self.portrait}


@dataclass
class Weapon:
    uuid: str
    name: str
    category: str
    cost: int
    icon: Optional[str]
    killfeed_icon: Optional[str]

    @classmethod
    def from_row(cls, row):
        return cls(row["uuid"], row["name"], row["category"], row["cost"],
                   row["icon"], row["killfeed_icon"])

    def to_dict(self):
        return asdict(self)


@dataclass
class Skin:
    uuid: str
    weapon_uuid: str
    name: str
    image: str

    @classmethod
    def from_row(cls, row):
        return cls(row["uuid"], row["weapon_uuid"], row["name"], row["image"])

    def to_dict(self):
        return asdict(self)
