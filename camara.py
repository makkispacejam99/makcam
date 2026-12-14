import os
import re
import shutil
import subprocess

from i18n import t

SCRIPT = os.path.expanduser("~/.local/bin/camara-ajustes.sh")
SERVICIO = "camara-ajustes.service"
UNIDAD = os.path.expanduser("~/.config/systemd/user/camara-ajustes.service")
UNIDAD_TEXTO = (
    "[Unit]\n"
    "Description=Aplica ajustes de brillo y color a la camara\n"
    "After=graphical-session.target\n\n"
    "[Service]\n"
    "Type=oneshot\n"
    "ExecStart=%h/.local/bin/camara-ajustes.sh\n"
    "RemainAfterExit=yes\n\n"
    "[Install]\n"
    "WantedBy=default.target\n"
)
LINEA = re.compile(r"^\s*(\w+)\s+0x[0-9a-fA-F]+\s+\((\w+)\)\s*:\s*(.+)$")
NUMEROS = re.compile(r"(min|max|step|default|value)=(-?\d+)")
OPCIONES = re.compile(r"(\d+):\s*([^,)]+)")
MENUS = {
    "power_line_frequency": [(0, t("Desactivado")), (1, "50 Hz"), (2, "60 Hz")],
    "auto_exposure": [
        (0, t("Automático")),
        (1, t("Manual")),
        (3, t("Apertura prioritaria")),
    ],
}
TIPOS = ("int", "bool", "menu")
PLANTILLA = (
    "#!/usr/bin/env bash\n"
    "set -euo pipefail\n\n"
    'DEV="${1:-%s}"\n\n'
    'v4l2-ctl -d "$DEV" --set-ctrl=%s\n'
)


class Control:
    def __init__(self, nombre, tipo, numeros, inactivo, solo_lectura, opciones):
        self.nombre = nombre
        self.tipo = tipo
        self.minimo = int(numeros.get("min", 0))
        self.maximo = int(numeros.get("max", 0))
        if tipo == "bool":
            self.minimo, self.maximo = 0, 1
        self.paso = int(numeros.get("step", 1)) or 1
        self.valor = int(numeros.get("value", 0))
        self.defecto = int(numeros.get("default", self.valor))
        self.inactivo = inactivo
        self.solo_lectura = solo_lectura
        self.opciones = opciones

    @property
    def interruptor(self):
        return self.tipo == "bool" or (self.maximo - self.minimo == 1)

    @property
    def menu(self):
        return self.tipo == "menu" and bool(self.opciones)


def ejecutar(args):
    return subprocess.run(["v4l2-ctl", *args], capture_output=True, text=True)


def tarjeta(nodo):
    for linea in ejecutar(["-d", nodo, "--info"]).stdout.splitlines():
        fila = linea.strip()
        if fila.startswith("Card type"):
            return fila.split(":", 1)[1].strip()
    return ""


def equipos():
    salida = ejecutar(["--list-devices"]).stdout
    nodos = [l.strip() for l in salida.splitlines() if l.strip().startswith("/dev/video")]
    lista, usados = [], set()
    for nodo in nodos:
        nombre = tarjeta(nodo)
        if not nombre or nombre in usados:
            continue
        if "Video Capture" not in ejecutar(["-d", nodo, "--all"]).stdout:
            continue
        usados.add(nombre)
        lista.append((nodo, nombre))
    return lista


def opciones_menu(nombre, tipo, numeros, resto):
    if tipo != "menu":
        return []
    if nombre in MENUS:
        return MENUS[nombre]
    buscadas = [(int(i), t.strip()) for i, t in OPCIONES.findall(resto)]
    if buscadas:
        return buscadas
    bajo = int(numeros.get("min", 0))
    alto = int(numeros.get("max", 0))
    return [(n, str(n)) for n in range(bajo, alto + 1)]


def controles(nodo):
    salida = ejecutar(["-d", nodo, "--list-ctrls"]).stdout
    lista = []
    for linea in salida.splitlines():
        partes = LINEA.match(linea)
        if not partes:
            continue
        if partes.group(2) not in TIPOS:
            continue
        numeros = dict(NUMEROS.findall(partes.group(3)))
        opciones = opciones_menu(partes.group(1), partes.group(2), numeros, partes.group(3))
        lista.append(
            Control(
                partes.group(1),
                partes.group(2),
                numeros,
                "inactive" in partes.group(3),
                "read-only" in partes.group(3),
                opciones,
            )
        )
    return lista


def poner(nodo, nombre, valor):
    ejecutar(["-d", nodo, "--set-ctrl", "%s=%d" % (nombre, int(valor))])


def crear_unidad():
    if os.path.exists(UNIDAD):
        return
    os.makedirs(os.path.dirname(UNIDAD), exist_ok=True)
    with open(UNIDAD, "w") as fh:
        fh.write(UNIDAD_TEXTO)


def guardar(nodo, lista):
    partes = ",".join(
        "%s=%d" % (c.nombre, c.valor)
        for c in lista
        if not c.solo_lectura and not c.inactivo
    )
    if not partes:
        return False
    respaldo = SCRIPT + ".bak-makcam"
    if os.path.exists(SCRIPT) and not os.path.exists(respaldo):
        shutil.copy2(SCRIPT, respaldo)
    os.makedirs(os.path.dirname(SCRIPT), exist_ok=True)
    with open(SCRIPT, "w") as fh:
        fh.write(PLANTILLA % (nodo, partes))
    os.chmod(SCRIPT, 0o755)
    crear_unidad()
    subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)
    subprocess.run(["systemctl", "--user", "reset-failed", SERVICIO], capture_output=True)
    subprocess.run(["systemctl", "--user", "enable", SERVICIO], capture_output=True)
    subprocess.run(["systemctl", "--user", "restart", SERVICIO], capture_output=True)
    estado = subprocess.run(
        ["systemctl", "--user", "is-active", SERVICIO], capture_output=True, text=True
    )
    return estado.stdout.strip() == "active"


def asegurar(nodo, lista):
    if os.path.exists(SCRIPT):
        return False
    guardar(nodo, lista)
    return True
