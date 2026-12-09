"""Obtención del catálogo desde valorant-api.com y carga en la base de datos."""
import json
import urllib.request

API = "https://valorant-api.com/v1"
SLOT_ORDER = {"Ability1": "C", "Ability2": "Q", "Grenade": "E", "Ultimate": "X"}
SLOT_SORT = {"C": 0, "Q": 1, "E": 2, "X": 3}


def _get(path, lang="es-ES"):
    url = f"{API}/{path}{'&' if '?' in path else '?'}language={lang}"
    req = urllib.request.Request(url, headers={"User-Agent": "ValoPlay-Student-Project"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["data"]


def fetch_snapshot():
    """Descarga agentes, armas y skins y los normaliza en un único dict."""
    agents = []
    for a in _get("agents?isPlayableCharacter=true"):
        abilities = []
        for ab in a.get("abilities", []):
            slot = SLOT_ORDER.get(ab.get("slot"))
            if slot and ab.get("displayIcon"):
                abilities.append({"slot": slot, "name": ab["displayName"],
                                  "description": ab.get("description", ""),
                                  "icon": ab["displayIcon"]})
        abilities.sort(key=lambda x: SLOT_SORT[x["slot"]])
        agents.append({
            "uuid": a["uuid"], "name": a["displayName"], "description": a.get("description", ""),
            "role": a["role"]["displayName"], "role_icon": a["role"].get("displayIcon"),
            "icon": a.get("displayIcon"), "portrait": a.get("fullPortrait") or a.get("bustPortrait"),
            "killfeed_icon": a.get("killfeedPortrait"), "background": a.get("background"),
            "release_year": int(a["releaseDate"][:4]) if a.get("releaseDate") else None,
            "colors": ",".join(a.get("backgroundGradientColors") or []),
            "abilities": abilities,
        })

    weapons, skins = [], []
    for w in _get("weapons"):
        cost = (w.get("shopData") or {}).get("cost") or 0
        weapons.append({
            "uuid": w["uuid"], "name": w["displayName"],
            "category": w["category"].split("::")[-1], "cost": cost,
            "icon": w.get("displayIcon"), "killfeed_icon": w.get("killStreamIcon"),
        })
        for s in w.get("skins", []):
            name = s["displayName"]
            if name.startswith("Standard") or name.startswith("Random") or name == "Melee":
                continue
            image = s.get("displayIcon")
            if not image and s.get("chromas"):
                image = s["chromas"][0].get("fullRender")
            if not image and s.get("levels"):
                image = s["levels"][0].get("displayIcon")
            if image:
                skins.append({"uuid": s["uuid"], "weapon_uuid": w["uuid"], "name": name, "image": image})
    return {"agents": agents, "weapons": weapons, "skins": skins}


def load_snapshot(conn, snap):
    """Reemplaza el catálogo completo por el contenido del snapshot (en una transacción)."""
    with conn:
        for table in ("skins", "weapons", "abilities", "agents"):
            conn.execute(f"DELETE FROM {table}")
        for a in snap["agents"]:
            conn.execute(
                "INSERT INTO agents (uuid,name,description,role,role_icon,icon,portrait,"
                "killfeed_icon,background,release_year,colors) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (a["uuid"], a["name"], a["description"], a["role"], a["role_icon"], a["icon"],
                 a["portrait"], a["killfeed_icon"], a["background"], a["release_year"], a["colors"]))
            for ab in a["abilities"]:
                conn.execute(
                    "INSERT INTO abilities (agent_uuid,slot,name,description,icon) VALUES (?,?,?,?,?)",
                    (a["uuid"], ab["slot"], ab["name"], ab["description"], ab["icon"]))
        for w in snap["weapons"]:
            conn.execute(
                "INSERT INTO weapons (uuid,name,category,cost,icon,killfeed_icon) VALUES (?,?,?,?,?,?)",
                (w["uuid"], w["name"], w["category"], w["cost"], w["icon"], w["killfeed_icon"]))
        for s in snap["skins"]:
            conn.execute("INSERT INTO skins (uuid,weapon_uuid,name,image) VALUES (?,?,?,?)",
                         (s["uuid"], s["weapon_uuid"], s["name"], s["image"]))
    return {k: len(v) for k, v in snap.items()}
