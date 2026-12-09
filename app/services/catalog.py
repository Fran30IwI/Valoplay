"""Repositorio de consulta del catálogo (agentes, armas, skins)."""
from ..errors import NotFound
from ..models import Ability, Agent, Skin, Weapon


class Catalog:
    def __init__(self, conn):
        self.conn = conn

    # --- agentes -----------------------------------------------------
    def agents(self, role=None, with_abilities=False):
        sql, args = "SELECT * FROM agents", []
        if role:
            sql += " WHERE role = ?"
            args.append(role)
        agents = [Agent.from_row(r) for r in self.conn.execute(sql + " ORDER BY name", args)]
        if with_abilities:
            for a in agents:
                a.abilities = self.abilities(a.uuid)
        return agents

    def agent(self, uuid):
        row = self.conn.execute("SELECT * FROM agents WHERE uuid = ?", (uuid,)).fetchone()
        if not row:
            raise NotFound("Agente inexistente")
        agent = Agent.from_row(row)
        agent.abilities = self.abilities(uuid)
        return agent

    def abilities(self, agent_uuid=None):
        sql, args = "SELECT * FROM abilities", []
        if agent_uuid:
            sql += " WHERE agent_uuid = ?"
            args.append(agent_uuid)
        rows = self.conn.execute(sql + " ORDER BY agent_uuid, id", args)
        return [Ability.from_row(r) for r in rows]

    def roles(self):
        return [r[0] for r in self.conn.execute("SELECT DISTINCT role FROM agents ORDER BY role")]

    # --- armas y skins -----------------------------------------------
    def weapons(self):
        return [Weapon.from_row(r) for r in self.conn.execute("SELECT * FROM weapons ORDER BY category, name")]

    def weapon(self, uuid):
        row = self.conn.execute("SELECT * FROM weapons WHERE uuid = ?", (uuid,)).fetchone()
        if not row:
            raise NotFound("Arma inexistente")
        return Weapon.from_row(row)

    def skins(self, weapon_uuid=None):
        sql, args = "SELECT * FROM skins", []
        if weapon_uuid:
            sql += " WHERE weapon_uuid = ?"
            args.append(weapon_uuid)
        return [Skin.from_row(r) for r in self.conn.execute(sql + " ORDER BY name", args)]

    def skin(self, uuid):
        row = self.conn.execute("SELECT * FROM skins WHERE uuid = ?", (uuid,)).fetchone()
        if not row:
            raise NotFound("Skin inexistente")
        return Skin.from_row(row)

    def stats(self):
        return {t: self.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("agents", "abilities", "weapons", "skins")}
