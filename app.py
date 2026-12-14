import hmac
import ipaddress
import os
import random
import secrets
import socket
import threading
import urllib.request
import uuid
from collections import Counter
from functools import wraps
from flask import Flask, jsonify, render_template, request

app = Flask(__name__, template_folder=".")
PORT = int(os.environ.get("PORT", 5000))
HOST_KEY = os.environ.get("HOST_KEY") or secrets.token_hex(3).upper()

ROLES_INFO = {
    "Lobo": {
        "emoji": "🐺",
        "desc": "Eres un Lobo. Cada noche eliges junto a los demás lobos a una víctima para eliminarla. De día, engaña al pueblo. Ganas cuando los lobos igualáis o superáis al pueblo.",
    },
    "Lobo Albino": {
        "emoji": "🐺❄️",
        "desc": "Eres el Lobo Albino. Cazas de noche junto a los lobos, pero tu objetivo es ganar SOLO. Las noches pares puedes eliminar además a otro lobo.",
    },
    "Bruja": {
        "emoji": "🧙‍♀️",
        "desc": "Eres la Bruja. Tienes una poción de salvar y una poción de matar para toda la partida. Cada noche verás a quién atacan los lobos y podrás decidir si usas tus pociones.",
    },
    "Vidente": {
        "emoji": "🔮",
        "desc": "Eres la Vidente. Cada noche puedes ver en secreto el rol exacto de un jugador a tu elección sin que nadie se entere.",
    },
    "Cabeza de Turco": {
        "emoji": "🐐",
        "desc": "Eres el Cabeza de Turco. Perteneces al pueblo, pero si hay un empate en la votación del día, mueres tú automáticamente.",
    },
    "Aldeano-Aldeano": {
        "emoji": "👨‍🌾✨",
        "desc": "Eres el Aldeano-Aldeano. Todo el mundo sabe públicamente desde el principio que eres un aldeano inocente.",
    },
    "Caballero de la Espada Oxidada": {
        "emoji": "⚔️",
        "desc": "Eres el Caballero de la Espada Oxidada. Si los lobos te matan de noche, contagias el tétanos a un lobo, que morirá a la noche siguiente.",
    },
    "Cazador": {
        "emoji": "🏹",
        "desc": "Eres el Cazador. Si mueres en cualquier momento de la partida, antes de irte puedes disparar y llevarte contigo a otro jugador.",
    },
    "Cupido": {
        "emoji": "💘",
        "desc": "Eres Cupido. La primera noche eliges a dos jugadores para enamorarlos. Si uno muere, el otro muere de pena al instante.",
    },
    "El Tonto del Pueblo": {
        "emoji": "🤡",
        "desc": "Eres El Tonto del Pueblo. Si el pueblo te vota para expulsarte, no mueres: tu rol se desvela públicamente y pierdes el derecho a voto.",
    },
    "Aldeano": {
        "emoji": "🧑‍🌾",
        "desc": "Eres un Aldeano. No tienes poderes nocturnos. De día, debate y vota para descubrir y eliminar a los lobos.",
    },
}

SELECTABLE_ROLES = [
    {"id": "Lobo Albino", "emoji": "🐺❄️", "short": "Lobo solitario; noches pares puede matar a otro lobo. Gana si queda solo."},
    {"id": "Bruja", "emoji": "🧙‍♀️", "short": "1 poción de salvar y 1 poción de matar para toda la partida."},
    {"id": "Vidente", "emoji": "🔮", "short": "Cada noche ve en secreto el rol exacto de un jugador."},
    {"id": "Cabeza de Turco", "emoji": "🐐", "short": "Si hay empate en la votación de día, muere él."},
    {"id": "Aldeano-Aldeano", "emoji": "👨‍🌾✨", "short": "Todo el mundo sabe desde el inicio que es aldeano."},
    {"id": "Caballero de la Espada Oxidada", "emoji": "⚔️", "short": "Si los lobos lo matan, un lobo muere al día siguiente por tétanos."},
    {"id": "Cazador", "emoji": "🏹", "short": "Al morir, dispara y elimina a otro jugador vivo."},
    {"id": "Cupido", "emoji": "💘", "short": "Noche 1 enamora a 2 jugadores; si uno muere, el otro también."},
    {"id": "El Tonto del Pueblo", "emoji": "🤡", "short": "Si lo votan de día, no muere, se revela su rol y pierde el voto."},
]

WOLF_ROLES = ("Lobo", "Lobo Albino")


def default_config():
    return {
        "num_lobos": 1,
        "roles": {
            "Lobo Albino": False,
            "Bruja": True,
            "Vidente": True,
            "Cabeza de Turco": False,
            "Aldeano-Aldeano": False,
            "Caballero de la Espada Oxidada": False,
            "Cazador": False,
            "Cupido": False,
            "El Tonto del Pueblo": False,
        },
    }


def new_game_state(keep_config=None):
    return {
        "phase": "LOBBY",  # LOBBY, NIGHT_CUPID, NIGHT_MAIN, NIGHT_WITCH, DAY, DAY_RESULT, HUNTER_SHOT, GAME_OVER
        "round": 0,
        "players": {},  # pid -> {id, name, role, alive}
        "config": keep_config if keep_config is not None else default_config(),
        "narration": "Esperando a que los jugadores se unan desde sus móviles...",
        "night_actions": {},  # pid -> target_id (Lobos, Lobo Albino pack vote, Vidente)
        "albino_action_done": False,
        "albino_kill_target": None,  # pid or None
        "pending_wolf_victim": None,  # determined after NIGHT_MAIN, shown to Bruja
        "witch_save_available": True,
        "witch_kill_available": True,
        "vidente_history": [],  # historial privado de la Vidente
        "lovers": [],  # [pid1, pid2]
        "public_roles": set(),  # pids cuyo rol es público (Aldeano-Aldeano, Tonto revelado)
        "tonto_revealed": False,
        "tetanus_target": None,  # pid del lobo infectado
        "tetanus_round": None,  # ronda en la que muere por tétanos
        "hunter_shot_used": False,
        "hunter_pid": None,
        "after_hunter_phase": None,
        "day_votes": {},  # pid -> target_id
    }


state = new_game_state()


_public_ip_cache = {"checked": False, "ip": None, "fetching": False}


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def fetch_public_ip_sync(timeout=2.0):
    env_ip = (os.environ.get("PUBLIC_IP") or "").strip()
    if env_ip:
        _public_ip_cache["checked"] = True
        _public_ip_cache["ip"] = env_ip
        return env_ip

    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for url in ("https://api.ipify.org", "https://checkip.amazonaws.com", "https://ifconfig.me/ip"):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pueblo-duerme/1.0"})
            with opener.open(req, timeout=timeout) as resp:
                candidate = resp.read().decode("utf-8").strip()
                ipaddress.ip_address(candidate)
                _public_ip_cache["checked"] = True
                _public_ip_cache["ip"] = candidate
                _public_ip_cache["fetching"] = False
                return candidate
        except Exception:
            continue

    _public_ip_cache["checked"] = True
    _public_ip_cache["ip"] = None
    _public_ip_cache["fetching"] = False
    return None


def get_public_ip():
    env_ip = (os.environ.get("PUBLIC_IP") or "").strip()
    if env_ip:
        return env_ip
    if _public_ip_cache["checked"]:
        return _public_ip_cache["ip"]
    if app.config.get("TESTING"):
        return None
    if not _public_ip_cache["fetching"]:
        _public_ip_cache["fetching"] = True
        threading.Thread(target=fetch_public_ip_sync, daemon=True).start()
    return None


def require_host_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        provided = (request.headers.get("X-Host-Key") or "").strip()
        if not provided or not hmac.compare_digest(provided, HOST_KEY):
            return jsonify({"error": "Clave de host requerida o incorrecta"}), 401
        return fn(*args, **kwargs)
    return wrapper


def alive_players():
    return [p for p in state["players"].values() if p["alive"]]


def find_role_player(role_name, only_alive=True):
    for p in state["players"].values():
        if p["role"] == role_name and (not only_alive or p["alive"]):
            return p
    return None


def alive_wolves():
    return [p for p in alive_players() if p["role"] in WOLF_ROLES]


def alive_regular_wolves():
    return [p for p in alive_players() if p["role"] == "Lobo"]


def albino_can_kill_tonight():
    albino = find_role_player("Lobo Albino", only_alive=True)
    return bool(albino and state["round"] % 2 == 0 and len(alive_regular_wolves()) > 0)


def active_night_main_players():
    has_prey = any(p["role"] not in WOLF_ROLES for p in alive_players())
    return [
        p for p in alive_players()
        if p["role"] == "Vidente" or (has_prey and p["role"] in WOLF_ROLES)
    ]


def night_main_complete():
    needed = {p["id"] for p in active_night_main_players()}
    if not needed.issubset(state["night_actions"].keys()):
        return False
    if albino_can_kill_tonight() and not state["albino_action_done"]:
        return False
    return True


def day_eligible_voters():
    return [
        p for p in alive_players()
        if not (p["role"] == "El Tonto del Pueblo" and state["tonto_revealed"])
    ]


def check_win():
    alive = alive_players()
    if len(alive) == 0:
        state["phase"] = "GAME_OVER"
        state["narration"] += " ¡EMPATE! Nadie ha sobrevivido."
        return True

    # Victoria del Lobo Albino en solitario
    if len(alive) == 1 and alive[0]["role"] == "Lobo Albino":
        state["phase"] = "GAME_OVER"
        state["narration"] += f" ¡GANA EL LOBO ALBINO ({alive[0]['name']}) EN SOLITARIO! 🐺❄️"
        return True

    # Victoria de los Enamorados si solo quedan ellos 2 vivos
    if len(state["lovers"]) == 2 and len(alive) == 2:
        alive_ids = {p["id"] for p in alive}
        if alive_ids == set(state["lovers"]):
            names = [state["players"][lid]["name"] for lid in state["lovers"]]
            state["phase"] = "GAME_OVER"
            state["narration"] += f" ¡GANAN LOS ENAMORADOS ({names[0]} y {names[1]})! 💞"
            return True

    wolves = alive_wolves()
    regular_wolves = alive_regular_wolves()
    albino = find_role_player("Lobo Albino", only_alive=True)
    pueblo = [p for p in alive if p["role"] not in WOLF_ROLES]

    if len(wolves) == 0:
        state["phase"] = "GAME_OVER"
        state["narration"] += " ¡GANA EL PUEBLO! Todos los lobos han sido eliminados."
        return True

    # Si no hay Lobo Albino vivo, los lobos ganan cuando igualan o superan al pueblo
    if not albino and len(regular_wolves) >= len(pueblo):
        state["phase"] = "GAME_OVER"
        state["narration"] += " ¡GANAN LOS LOBOS! Ya igualan o superan al pueblo."
        return True

    return False


def find_next_alive_wolf_after(pid):
    order = list(state["players"].keys())
    if pid not in order:
        return None
    idx = order.index(pid)
    n = len(order)
    for offset in range(1, n):
        candidate_id = order[(idx + offset) % n]
        cand = state["players"][candidate_id]
        if cand["alive"] and cand["role"] in WOLF_ROLES:
            return candidate_id
    return None


def apply_deaths(death_events, base_narration, next_phase_if_continues):
    """
    death_events: list of (pid, reason) where reason in {'wolf', 'albino', 'witch', 'tetanus', 'vote', 'scapegoat', 'hunter', 'heartbreak'}
    Handles cascading deaths (lovers heartbreak, Caballero tetanus, Cazador shot).
    """
    queue = list(death_events)
    extra_notes = []
    pending_hunter = None

    while queue:
        pid, reason = queue.pop(0)
        p = state["players"].get(pid)
        if not p or not p["alive"]:
            continue

        p["alive"] = False

        if reason == "heartbreak":
            extra_notes.append(
                f"💔 {p['name']} ({p['role']} {ROLES_INFO[p['role']]['emoji']}) ha muerto de pena por amor."
            )
        elif reason == "tetanus":
            extra_notes.append(
                f"⚔️ {p['name']} ({p['role']} {ROLES_INFO[p['role']]['emoji']}) ha muerto por el tétanos de la espada oxidada del Caballero."
            )
        elif reason == "hunter":
            extra_notes.append(
                f"🏹 El Cazador disparó a {p['name']} ({p['role']} {ROLES_INFO[p['role']]['emoji']})."
            )

        # Caballero de la Espada Oxidada: infecta a un lobo si muere por ataque de lobos
        if p["role"] == "Caballero de la Espada Oxidada" and reason == "wolf":
            infected_wolf = find_next_alive_wolf_after(pid)
            if infected_wolf:
                state["tetanus_target"] = infected_wolf
                state["tetanus_round"] = state["round"] + 1

        # Cazador: puede disparar antes de continuar
        if p["role"] == "Cazador" and not state["hunter_shot_used"]:
            pending_hunter = pid

        # Enamorados: si muere uno, muere el otro
        if pid in state["lovers"]:
            other = [lid for lid in state["lovers"] if lid != pid]
            if other and state["players"][other[0]]["alive"]:
                queue.append((other[0], "heartbreak"))

    full_narration = base_narration
    if extra_notes:
        full_narration += " " + " ".join(extra_notes)
    state["narration"] = full_narration

    if pending_hunter and len(alive_players()) > 0:
        hunter_name = state["players"][pending_hunter]["name"]
        state["hunter_pid"] = pending_hunter
        state["after_hunter_phase"] = next_phase_if_continues
        state["phase"] = "HUNTER_SHOT"
        state["narration"] += f" ¡{hunter_name} era el Cazador 🏹 y debe elegir a quién disparar!"
        return

    if not check_win():
        state["phase"] = next_phase_if_continues


def start_night():
    state["round"] += 1
    state["night_actions"] = {}
    state["albino_action_done"] = False
    state["albino_kill_target"] = None
    state["pending_wolf_victim"] = None

    cupido = find_role_player("Cupido", only_alive=True)
    if state["round"] == 1 and cupido and len(state["lovers"]) == 0:
        state["phase"] = "NIGHT_CUPID"
        state["narration"] = (
            "Noche 1. El pueblo duerme... "
            "Cupido 💘 debe elegir a dos jugadores para enamorarlos."
        )
    else:
        start_night_main()


def start_night_main():
    state["phase"] = "NIGHT_MAIN"
    state["narration"] = (
        f"Noche {state['round']}. El pueblo duerme... "
        "Los roles nocturnos deben actuar desde sus móviles."
    )
    if night_main_complete():
        finish_night_main()


def finish_night_main():
    wolf_targets = [
        target_id
        for pid, target_id in state["night_actions"].items()
        if state["players"][pid]["role"] in WOLF_ROLES and state["players"][pid]["alive"]
    ]
    victim_id = None
    if wolf_targets:
        counts = Counter(wolf_targets)
        max_v = max(counts.values())
        top = [t for t, c in counts.items() if c == max_v]
        victim_id = random.choice(top)

    state["pending_wolf_victim"] = victim_id

    bruja = find_role_player("Bruja", only_alive=True)
    can_witch_act = (state["witch_save_available"] and victim_id is not None) or state["witch_kill_available"]
    if bruja and can_witch_act:
        state["phase"] = "NIGHT_WITCH"
        state["narration"] = (
            f"Noche {state['round']}. La Bruja 🧙‍♀️ despierta para decidir si usa sus pociones..."
        )
    else:
        resolve_night(witch_saved=False, witch_kill_id=None)


def resolve_night(witch_saved=False, witch_kill_id=None):
    deaths = []
    night_names = []

    victim_id = state["pending_wolf_victim"]
    if victim_id and not witch_saved and state["players"][victim_id]["alive"]:
        vp = state["players"][victim_id]
        deaths.append((victim_id, "wolf"))
        night_names.append(f"{vp['name']} ({vp['role']} {ROLES_INFO[vp['role']]['emoji']})")

    albino_target = state["albino_kill_target"]
    if albino_target and state["players"][albino_target]["alive"]:
        if albino_target != victim_id or witch_saved:
            ap = state["players"][albino_target]
            deaths.append((albino_target, "albino"))
            night_names.append(f"{ap['name']} ({ap['role']} {ROLES_INFO[ap['role']]['emoji']})")

    if witch_kill_id and state["players"].get(witch_kill_id, {}).get("alive"):
        if all(pid != witch_kill_id for pid, _ in deaths):
            wp = state["players"][witch_kill_id]
            deaths.append((witch_kill_id, "witch"))
            night_names.append(f"{wp['name']} ({wp['role']} {ROLES_INFO[wp['role']]['emoji']})")

    # Tétanos del Caballero de la Espada Oxidada
    tetanus_pid = None
    if state["tetanus_target"] and state["tetanus_round"] == state["round"]:
        t_player = state["players"].get(state["tetanus_target"])
        if t_player and t_player["alive"] and all(pid != state["tetanus_target"] for pid, _ in deaths):
            tetanus_pid = state["tetanus_target"]
            deaths.append((tetanus_pid, "tetanus"))
        state["tetanus_target"] = None
        state["tetanus_round"] = None

    if night_names:
        unique_names = list(dict.fromkeys(night_names))
        if len(unique_names) == 1:
            base = (
                f"Amanece el Día {state['round']}. "
                f"Esta noche ha muerto {unique_names[0]}. "
                "Debatid y votad desde el móvil quién debe ser expulsado."
            )
        else:
            joined = ", ".join(unique_names[:-1]) + " y " + unique_names[-1]
            base = (
                f"Amanece el Día {state['round']}. "
                f"Esta noche han muerto {joined}. "
                "Debatid y votad desde el móvil quién debe ser expulsado."
            )
    elif tetanus_pid:
        base = (
            f"Amanece el Día {state['round']}. "
            "Debatid y votad desde el móvil quién debe ser expulsado."
        )
    else:
        base = (
            f"Amanece el Día {state['round']}. "
            "¡Nadie ha muerto esta noche! "
            "Debatid y votad desde el móvil quién es sospechoso."
        )

    state["day_votes"] = {}
    apply_deaths(deaths, base, "DAY")


def resolve_day():
    if not state["day_votes"]:
        state["narration"] = "No hubo votos. Nadie ha sido expulsado hoy."
        if not check_win():
            state["phase"] = "DAY_RESULT"
        return

    counts = Counter(state["day_votes"].values())
    max_v = max(counts.values())
    top = [t for t, c in counts.items() if c == max_v]

    if len(top) == 1:
        target = state["players"][top[0]]
        if target["role"] == "El Tonto del Pueblo":
            if not state["tonto_revealed"]:
                state["tonto_revealed"] = True
                state["public_roles"].add(target["id"])
                state["narration"] = (
                    f"El pueblo ha votado a {target['name']}, pero es El Tonto del Pueblo 🤡. "
                    "¡No muere! Su rol queda al descubierto y pierde el derecho a voto."
                )
            else:
                state["narration"] = (
                    f"El pueblo volvió a votar a {target['name']} (El Tonto del Pueblo 🤡), "
                    "pero es inmune a la votación."
                )
            if not check_win():
                state["phase"] = "DAY_RESULT"
            return

        base = (
            f"El pueblo ha votado y expulsa a {target['name']}. "
            f"Su rol era: {target['role']} {ROLES_INFO[target['role']]['emoji']}."
        )
        apply_deaths([(target["id"], "vote")], base, "DAY_RESULT")
    else:
        cabeza = find_role_player("Cabeza de Turco", only_alive=True)
        if cabeza:
            base = (
                f"Hubo empate en la votación. ¡Muere el Cabeza de Turco 🐐: {cabeza['name']}!"
            )
            apply_deaths([(cabeza["id"], "scapegoat")], base, "DAY_RESULT")
        else:
            state["narration"] = "Hubo empate en la votación. Nadie es expulsado hoy."
            if not check_win():
                state["phase"] = "DAY_RESULT"


# ---------------- API ----------------

@app.route("/api/host_auth", methods=["POST"])
def api_host_auth():
    data = request.get_json(silent=True) or {}
    provided = (data.get("key") or "").strip()
    if not provided or not hmac.compare_digest(provided, HOST_KEY):
        return jsonify({"error": "Clave incorrecta"}), 401
    return jsonify({"ok": True})


@app.route("/api/config", methods=["POST"])
@require_host_auth
def api_config():
    if state["phase"] != "LOBBY":
        return jsonify({"error": "Solo se puede configurar en el lobby"}), 400
    data = request.get_json(silent=True) or {}
    cfg = state["config"]

    if "num_lobos" in data:
        try:
            n = int(data["num_lobos"])
            cfg["num_lobos"] = max(0, min(10, n))
        except (TypeError, ValueError):
            return jsonify({"error": "Número de lobos no válido"}), 400

    if "roles" in data and isinstance(data["roles"], dict):
        valid_ids = {r["id"] for r in SELECTABLE_ROLES}
        for role_id, enabled in data["roles"].items():
            if role_id in valid_ids:
                cfg["roles"][role_id] = bool(enabled)

    return jsonify({"ok": True, "config": cfg})


@app.route("/api/join", methods=["POST"])
def api_join():
    if state["phase"] != "LOBBY":
        return jsonify({"error": "La partida ya ha empezado"}), 400
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()[:20]
    if not name:
        return jsonify({"error": "Introduce un nombre"}), 400
    if any(p["name"].lower() == name.lower() for p in state["players"].values()):
        return jsonify({"error": "Ese nombre ya está en uso"}), 400

    pid = uuid.uuid4().hex[:8]
    state["players"][pid] = {"id": pid, "name": name, "role": None, "alive": True}
    return jsonify({"pid": pid, "name": name})


@app.route("/api/start", methods=["POST"])
@require_host_auth
def api_start():
    if state["phase"] != "LOBBY":
        return jsonify({"error": "La partida ya está en curso"}), 400

    pids = list(state["players"].keys())
    n = len(pids)
    if n < 4:
        return jsonify({"error": "Se necesitan al menos 4 jugadores"}), 400

    cfg = state["config"]
    num_lobos = cfg["num_lobos"]
    enabled_specials = [r["id"] for r in SELECTABLE_ROLES if cfg["roles"].get(r["id"])]
    total_wolves = num_lobos + (1 if "Lobo Albino" in enabled_specials else 0)

    if total_wolves < 1:
        return jsonify({"error": "Debe haber al menos 1 Lobo (normal o Lobo Albino)"}), 400

    roles = ["Lobo"] * num_lobos + enabled_specials
    if len(roles) > n:
        return jsonify({
            "error": f"Has seleccionado {len(roles)} roles pero solo hay {n} jugadores"
        }), 400

    roles += ["Aldeano"] * (n - len(roles))
    random.shuffle(roles)

    state["round"] = 0
    state["vidente_history"] = []
    state["lovers"] = []
    state["public_roles"] = set()
    state["tonto_revealed"] = False
    state["tetanus_target"] = None
    state["tetanus_round"] = None
    state["witch_save_available"] = True
    state["witch_kill_available"] = True
    state["hunter_shot_used"] = False
    state["hunter_pid"] = None
    state["after_hunter_phase"] = None

    for pid, role in zip(pids, roles):
        state["players"][pid]["role"] = role
        state["players"][pid]["alive"] = True
        if role == "Aldeano-Aldeano":
            state["public_roles"].add(pid)

    start_night()
    return jsonify({"ok": True})


@app.route("/api/cupid_action", methods=["POST"])
def api_cupid_action():
    if state["phase"] != "NIGHT_CUPID":
        return jsonify({"error": "No es el turno de Cupido"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    targets = data.get("targets") or []
    player = state["players"].get(pid)
    if not player or not player["alive"] or player["role"] != "Cupido":
        return jsonify({"error": "Solo Cupido puede realizar esta acción"}), 400
    if not isinstance(targets, list) or len(targets) != 2 or targets[0] == targets[1]:
        return jsonify({"error": "Debes elegir exactamente 2 jugadores distintos"}), 400
    for tid in targets:
        t = state["players"].get(tid)
        if not t or not t["alive"]:
            return jsonify({"error": "Objetivo no válido"}), 400

    state["lovers"] = [targets[0], targets[1]]
    start_night_main()
    return jsonify({"ok": True})


@app.route("/api/night_action", methods=["POST"])
def api_night_action():
    if state["phase"] != "NIGHT_MAIN":
        return jsonify({"error": "No es fase de acciones nocturnas"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    target_id = data.get("target_id")
    player = state["players"].get(pid)
    target = state["players"].get(target_id)
    if not player or not player["alive"] or not target or not target["alive"]:
        return jsonify({"error": "Acción no válida"}), 400
    if player["role"] not in ("Lobo", "Lobo Albino", "Vidente"):
        return jsonify({"error": "Tu rol no actúa en esta fase"}), 400
    if target_id == pid:
        return jsonify({"error": "No puedes elegirte a ti mismo"}), 400
    if player["role"] in WOLF_ROLES and target["role"] in WOLF_ROLES:
        return jsonify({"error": "Los lobos no pueden elegirse entre sí para matar"}), 400
    if pid in state["night_actions"]:
        return jsonify({"error": "Ya has actuado esta noche"}), 400

    state["night_actions"][pid] = target_id

    if player["role"] == "Vidente":
        r_emoji = ROLES_INFO[target["role"]]["emoji"]
        state["vidente_history"].append(
            f"Noche {state['round']}: {target['name']} es {target['role']} {r_emoji}"
        )

    if night_main_complete():
        finish_night_main()

    return jsonify({"ok": True})


@app.route("/api/albino_action", methods=["POST"])
def api_albino_action():
    if state["phase"] != "NIGHT_MAIN":
        return jsonify({"error": "No es fase de acciones nocturnas"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    target_id = data.get("target_id")  # None para pasar sin matar lobo
    player = state["players"].get(pid)
    if not player or not player["alive"] or player["role"] != "Lobo Albino":
        return jsonify({"error": "Solo el Lobo Albino puede realizar esta acción"}), 400
    if not albino_can_kill_tonight():
        return jsonify({"error": "Esta noche no puedes eliminar a otro lobo"}), 400
    if state["albino_action_done"]:
        return jsonify({"error": "Ya has decidido esta noche"}), 400

    if target_id is not None:
        target = state["players"].get(target_id)
        if not target or not target["alive"] or target["role"] != "Lobo":
            return jsonify({"error": "Solo puedes elegir a otro Lobo vivo"}), 400
        state["albino_kill_target"] = target_id
    else:
        state["albino_kill_target"] = None

    state["albino_action_done"] = True

    if night_main_complete():
        finish_night_main()

    return jsonify({"ok": True})


@app.route("/api/witch_action", methods=["POST"])
def api_witch_action():
    if state["phase"] != "NIGHT_WITCH":
        return jsonify({"error": "No es el turno de la Bruja"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    save = bool(data.get("save", False))
    kill_id = data.get("kill_id") or None

    player = state["players"].get(pid)
    if not player or not player["alive"] or player["role"] != "Bruja":
        return jsonify({"error": "Solo la Bruja puede realizar esta acción"}), 400

    if save:
        if not state["witch_save_available"]:
            return jsonify({"error": "Ya gastaste la poción de salvar"}), 400
        if not state["pending_wolf_victim"]:
            return jsonify({"error": "No hay víctima de los lobos que salvar"}), 400

    if kill_id:
        if not state["witch_kill_available"]:
            return jsonify({"error": "Ya gastaste la poción de matar"}), 400
        if kill_id == pid:
            return jsonify({"error": "No puedes envenenarte a ti misma"}), 400
        target = state["players"].get(kill_id)
        if not target or not target["alive"]:
            return jsonify({"error": "Objetivo de veneno no válido"}), 400

    if save:
        state["witch_save_available"] = False
    if kill_id:
        state["witch_kill_available"] = False

    resolve_night(witch_saved=save, witch_kill_id=kill_id)
    return jsonify({"ok": True})


@app.route("/api/hunter_shot", methods=["POST"])
def api_hunter_shot():
    if state["phase"] != "HUNTER_SHOT":
        return jsonify({"error": "No es turno de disparo del Cazador"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    target_id = data.get("target_id")
    if pid != state["hunter_pid"]:
        return jsonify({"error": "Solo el Cazador eliminado puede disparar"}), 400
    target = state["players"].get(target_id)
    if not target or not target["alive"]:
        return jsonify({"error": "Objetivo no válido"}), 400

    state["hunter_shot_used"] = True
    next_phase = state["after_hunter_phase"] or "DAY_RESULT"
    state["hunter_pid"] = None
    state["after_hunter_phase"] = None

    apply_deaths([(target_id, "hunter")], "El Cazador ha disparado su última bala.", next_phase)
    return jsonify({"ok": True})


@app.route("/api/day_vote", methods=["POST"])
def api_day_vote():
    if state["phase"] != "DAY":
        return jsonify({"error": "No es fase de votación"}), 400
    data = request.get_json(silent=True) or {}
    pid = data.get("pid")
    target_id = data.get("target_id")
    player = state["players"].get(pid)
    target = state["players"].get(target_id)
    if not player or not player["alive"] or not target or not target["alive"]:
        return jsonify({"error": "Voto no válido"}), 400
    if target_id == pid:
        return jsonify({"error": "No puedes votarte a ti mismo"}), 400
    if player["role"] == "El Tonto del Pueblo" and state["tonto_revealed"]:
        return jsonify({"error": "Has perdido el derecho a voto"}), 400

    state["day_votes"][pid] = target_id
    return jsonify({"ok": True})


@app.route("/api/next_phase", methods=["POST"])
@require_host_auth
def api_next_phase():
    if state["phase"] == "NIGHT_CUPID":
        start_night_main()
    elif state["phase"] == "NIGHT_MAIN":
        finish_night_main()
    elif state["phase"] == "NIGHT_WITCH":
        resolve_night(witch_saved=False, witch_kill_id=None)
    elif state["phase"] == "DAY":
        resolve_day()
    elif state["phase"] == "DAY_RESULT":
        start_night()
    elif state["phase"] == "HUNTER_SHOT":
        state["hunter_shot_used"] = True
        next_phase = state["after_hunter_phase"] or "DAY_RESULT"
        state["hunter_pid"] = None
        state["after_hunter_phase"] = None
        state["narration"] = "El Cazador no disparó a nadie."
        if not check_win():
            state["phase"] = next_phase
    return jsonify({"ok": True})


@app.route("/api/reset", methods=["POST"])
@require_host_auth
def api_reset():
    global state
    prev_config = state["config"]
    state = new_game_state(keep_config=prev_config)
    return jsonify({"ok": True})


def build_public_players(viewer_pid=None):
    players_public = []
    for p in state["players"].values():
        is_public_card = p["id"] in state["public_roles"]
        # El rol se conoce si el jugador ha muerto, su carta es pública o la partida terminó
        show_role = (not p["alive"]) or is_public_card or (state["phase"] == "GAME_OVER")
        role_name = p["role"] if (show_role and p["role"]) else None
        entry = {
            "id": p["id"],
            "name": p["name"],
            "alive": p["alive"],
            "is_public_card": is_public_card,
            "role": role_name,
            "role_emoji": ROLES_INFO[role_name]["emoji"] if role_name else "",
        }
        if viewer_pid is not None:
            entry["is_me"] = p["id"] == viewer_pid
        players_public.append(entry)
    return players_public


@app.route("/api/host_state")
@require_host_auth
def api_host_state():
    players_public = build_public_players()

    progress = ""
    if state["phase"] == "NIGHT_CUPID":
        progress = "Esperando a Cupido (0 / 1)"
    elif state["phase"] == "NIGHT_MAIN":
        total = len(active_night_main_players()) + (1 if albino_can_kill_tonight() else 0)
        done = len(state["night_actions"]) + (1 if (albino_can_kill_tonight() and state["albino_action_done"]) else 0)
        progress = f"Acciones nocturnas: {done} / {total}"
    elif state["phase"] == "NIGHT_WITCH":
        progress = "Esperando a la Bruja (0 / 1)"
    elif state["phase"] == "DAY":
        total_voters = len(day_eligible_voters())
        curr_votes = len(state["day_votes"])
        if total_voters > 0 and curr_votes >= total_voters:
            progress = f"¡Todos han votado! ({curr_votes} / {total_voters}) — Pulsa Finalizar Votación"
        else:
            progress = f"Votos recibidos: {curr_votes} / {total_voters}"
    elif state["phase"] == "HUNTER_SHOT":
        progress = "Esperando disparo del Cazador 🏹"

    local_ip = get_local_ip()
    public_ip = get_public_ip()

    return jsonify({
        "phase": state["phase"],
        "round": state["round"],
        "narration": state["narration"],
        "players": players_public,
        "progress": progress,
        "local_ip": local_ip,
        "public_ip": public_ip,
        "join_url": f"http://{local_ip}:{PORT}",
        "join_url_local": f"http://{local_ip}:{PORT}",
        "join_url_public": f"http://{public_ip}:{PORT}" if public_ip else None,
        "config": state["config"],
        "selectable_roles": SELECTABLE_ROLES,
    })


@app.route("/api/player_state/<pid>")
def api_player_state(pid):
    p = state["players"].get(pid)
    if not p:
        return jsonify({"valid": False})

    role_info = ROLES_INFO.get(p["role"], {})
    other_wolves = [
        f"{o['name']}{' (Albino)' if o['role'] == 'Lobo Albino' else ''}"
        for o in state["players"].values()
        if o["role"] in WOLF_ROLES and o["id"] != pid and p["role"] in WOLF_ROLES
    ]

    lover_name = None
    if pid in state["lovers"]:
        other_ids = [lid for lid in state["lovers"] if lid != pid]
        if other_ids and other_ids[0] in state["players"]:
            lover_name = state["players"][other_ids[0]]["name"]

    exclude_self = state["phase"] in ("NIGHT_MAIN", "NIGHT_WITCH", "DAY")
    wolf_night = state["phase"] == "NIGHT_MAIN" and p["role"] in WOLF_ROLES
    targets = [
        {"id": o["id"], "name": o["name"]}
        for o in alive_players()
        if not (exclude_self and o["id"] == pid)
        and not (wolf_night and o["role"] in WOLF_ROLES)
    ]

    albino_wolf_targets = []
    if p["role"] == "Lobo Albino" and albino_can_kill_tonight():
        albino_wolf_targets = [
            {"id": o["id"], "name": o["name"]}
            for o in alive_regular_wolves()
        ]

    witch_victim_name = None
    if p["role"] == "Bruja" and state["phase"] == "NIGHT_WITCH" and state["pending_wolf_victim"]:
        v = state["players"].get(state["pending_wolf_victim"])
        if v:
            witch_victim_name = v["name"]

    return jsonify({
        "valid": True,
        "phase": state["phase"],
        "round": state["round"],
        "narration": state["narration"],
        "name": p["name"],
        "alive": p["alive"],
        "role": p["role"],
        "role_emoji": role_info.get("emoji", ""),
        "role_desc": role_info.get("desc", ""),
        "other_wolves": other_wolves,
        "lover_name": lover_name,
        "acted_night": pid in state["night_actions"],
        "albino_can_kill": p["role"] == "Lobo Albino" and albino_can_kill_tonight(),
        "albino_action_done": state["albino_action_done"],
        "albino_wolf_targets": albino_wolf_targets,
        "witch_save_available": state["witch_save_available"] if p["role"] == "Bruja" else False,
        "witch_kill_available": state["witch_kill_available"] if p["role"] == "Bruja" else False,
        "witch_victim_name": witch_victim_name,
        "is_pending_hunter": state["phase"] == "HUNTER_SHOT" and state["hunter_pid"] == pid,
        "tonto_no_vote": p["role"] == "El Tonto del Pueblo" and state["tonto_revealed"],
        "voted_day": pid in state["day_votes"],
        "my_day_vote": state["day_votes"].get(pid),
        "day_votes_count": len(state["day_votes"]),
        "day_votes_total": len(day_eligible_voters()),
        "dead_count": sum(1 for o in state["players"].values() if not o["alive"]),
        "vidente_history": state["vidente_history"] if p["role"] == "Vidente" else [],
        "players": build_public_players(viewer_pid=pid),
        "targets": targets,
    })


# ---------------- VISTAS ----------------

@app.route("/host")
def host_view():
    return render_template("host.html")


@app.route("/")
def player_view():
    return render_template("player.html")


if __name__ == "__main__":
    local_ip = get_local_ip()
    public_ip = fetch_public_ip_sync()
    print(f"Pantalla HOST (ordenador): http://{local_ip}:{PORT}/host")
    print(f"Clave de HOST:             {HOST_KEY}")
    print(f"Jugadores (red local):     http://{local_ip}:{PORT}/")
    if public_ip:
        print(f"Jugadores (internet):      http://{public_ip}:{PORT}/")
    else:
        print("Jugadores (internet):      No se pudo detectar la IP pública")
    app.run(host="0.0.0.0", port=PORT, debug=False)
