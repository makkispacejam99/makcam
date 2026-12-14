#!/usr/bin/env python3
import os

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

import camara
from i18n import t
from paginas import PAGINAS, Paginas

BASE = os.path.dirname(os.path.abspath(__file__))

ETIQUETAS = {
    "brightness": "Brillo",
    "contrast": "Contraste",
    "saturation": "Saturación",
    "hue": "Matiz",
    "gamma": "Gamma",
    "sharpness": "Nitidez",
    "backlight_compensation": "Contraluz",
    "gain": "Ganancia",
    "white_balance_automatic": "Balance de blancos automático",
    "white_balance_temperature": "Temperatura de color",
    "auto_exposure": "Exposición automática",
    "exposure_time_absolute": "Tiempo de exposición",
    "exposure_auto_priority": "Prioridad de exposición",
    "power_line_frequency": "Frecuencia de red",
}

ORDEN = list(ETIQUETAS)
NORMALES = ("brightness", "contrast", "saturation", "gamma", "sharpness")


def clave(control):
    if control.nombre in ORDEN:
        return (0, ORDEN.index(control.nombre), "")
    return (1, 99, control.nombre)


class Ventana(Paginas, Gtk.Window):
    def __init__(self):
        super().__init__(title="MakCam")
        self.set_default_size(840, 640)
        self.dev = None
        self.lista = []
        self.filas = {}
        self.sucios = set()
        self.espera = 0
        self.tuberia = None
        self.gst = None
        self.construir()
        self.cargar_equipos()

    def construir(self):
        cabecera = Gtk.HeaderBar()
        cabecera.set_show_close_button(True)
        self.set_titlebar(cabecera)
        self.set_wmclass("MakCam", "MakCam")
        self.set_title("MakCam")

        self.titulo_cabecera = Gtk.Label(label="MakCam", xalign=0)
        self.titulo_cabecera.set_hexpand(True)
        self.titulo_cabecera.get_style_context().add_class("titulo")
        cabecera.set_custom_title(self.titulo_cabecera)

        raiz = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(raiz)

        cuerpo = Gtk.Box(spacing=0)
        raiz.pack_start(cuerpo, True, True, 0)

        cuerpo.pack_start(self.menu_lateral(), False, False, 0)
        cuerpo.pack_start(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL), False, False, 0)

        self.paginas = Gtk.Stack()
        self.paginas.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        cuerpo.pack_start(self.paginas, True, True, 0)

        self.paginas.add_named(self.pagina_general(), "general")
        self.paginas.add_named(self.pagina_avanzados(), "avanzados")
        self.paginas.add_named(self.pagina_sobre(), "sobre")

        cuerpo.pack_start(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL), False, False, 0)
        cuerpo.pack_start(self.columna_vista(), False, False, 0)

        raiz.pack_start(Gtk.Separator(), False, False, 0)

        pie = Gtk.Box(spacing=10)
        pie.set_border_width(12)
        raiz.pack_start(pie, False, False, 0)

        reset = Gtk.Button(label=t("Restablecer"))
        reset.connect("clicked", self.on_restablecer)
        pie.pack_start(reset, False, False, 0)

        self.estado = Gtk.Label(label="")
        self.estado.set_xalign(0)
        self.estado.set_ellipsize(3)
        self.estado.get_style_context().add_class("estado")
        pie.pack_start(self.estado, True, True, 0)

        guardar = Gtk.Button(label=t("Guardar"))
        guardar.get_style_context().add_class("boton-guardar")
        guardar.connect("clicked", self.on_guardar)
        pie.pack_end(guardar, False, False, 0)

    def cargar_equipos(self):
        equipos = camara.equipos()
        for nodo, nombre in equipos:
            self.selector.append(nodo, "%s (%s)" % (nombre, nodo))
        if equipos:
            self.selector.set_active(0)
        else:
            self.estado.set_text(t("No encontré ninguna cámara."))

    def on_pagina(self, _menu, fila):
        if fila is None:
            return
        self.paginas.set_visible_child_name(fila.nombre)
        texto = t({nombre: titulo for nombre, titulo, _ in PAGINAS}[fila.nombre])
        self.titulo_lado.set_markup("<b>%s</b>" % texto)

    def on_equipo(self, combo):
        nodo = combo.get_active_id()
        if not nodo:
            return
        self.dev = nodo
        self.cargar()
        if self.vivo.get_active():
            self.detener_vista()
            self.iniciar_vista()

    def cargar(self):
        for caja in (self.lista_caja, self.caja_avanzados):
            for hijo in caja.get_children():
                hijo.destroy()
        self.filas = {}
        self.sucios = set()
        self.lista = camara.controles(self.dev)
        self.lista.sort(key=clave)
        for control in self.lista:
            fila = self.fila(control)
            if not fila:
                continue
            if control.nombre in NORMALES:
                self.lista_caja.pack_start(fila, False, False, 0)
            else:
                self.caja_avanzados.pack_start(fila, False, False, 0)
        self.lista_caja.show_all()
        self.caja_avanzados.show_all()
        self.estado.set_text(t("Leyendo de %s") % self.dev)
        camara.asegurar(self.dev, self.lista)

    def fila(self, control):
        if control.solo_lectura:
            return None
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)

        arriba = Gtk.Box(spacing=8)
        titulo = Gtk.Label(label=t(ETIQUETAS.get(control.nombre, control.nombre)))
        titulo.set_xalign(0)
        titulo.get_style_context().add_class("control-nombre")
        arriba.pack_start(titulo, True, True, 0)

        valor = Gtk.Label(label=str(control.valor))
        valor.get_style_context().add_class("control-valor")
        arriba.pack_end(valor, False, False, 0)
        caja.pack_start(arriba, False, False, 0)

        widget = self.widget(control)
        if widget is None:
            return None
        caja.pack_start(widget, False, False, 0)

        if control.inactivo:
            caja.set_sensitive(False)
        self.filas[control.nombre] = (control, valor, widget, caja)
        return caja

    def widget(self, control):
        if control.menu:
            combo = Gtk.ComboBoxText()
            for numero, texto in control.opciones:
                combo.append(str(numero), texto)
            combo.set_active_id(str(control.valor))
            combo.connect("changed", self.on_menu, control)
            return combo
        if control.interruptor:
            switch = Gtk.Switch()
            switch.set_halign(Gtk.Align.START)
            switch.set_active(bool(control.valor))
            switch.connect("notify::active", self.on_switch, control)
            return switch
        escala = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, control.minimo, control.maximo, control.paso
        )
        escala.set_value(control.valor)
        escala.set_draw_value(False)
        escala.connect("value-changed", self.on_escala, control)
        return escala

    def on_escala(self, escala, control):
        self.cambiar(control, int(round(escala.get_value())))

    def on_switch(self, switch, _param, control):
        self.cambiar(control, 1 if switch.get_active() else 0)

    def on_menu(self, combo, control):
        texto = combo.get_active_id()
        if texto is not None:
            self.cambiar(control, int(texto))

    def cambiar(self, control, valor):
        if valor == control.valor:
            return
        control.valor = valor
        fila = self.filas.get(control.nombre)
        if fila:
            fila[1].set_text(str(valor))
        self.sucios.add(control.nombre)
        self.estado.set_text(t("Cambio sin guardar"))
        if self.espera:
            GLib.source_remove(self.espera)
        self.espera = GLib.timeout_add(150, self.aplicar)

    def aplicar(self):
        self.espera = 0
        for nombre in list(self.sucios):
            control = self.filas[nombre][0]
            camara.poner(self.dev, nombre, control.valor)
        self.sucios.clear()
        self.actualizar_estados()
        return False

    def actualizar_estados(self):
        nuevos = {c.nombre: c for c in camara.controles(self.dev)}
        for nombre, (control, valor, widget, caja) in self.filas.items():
            nuevo = nuevos.get(nombre)
            if not nuevo:
                continue
            control.inactivo = nuevo.inactivo
            caja.set_sensitive(not nuevo.inactivo)
            if nuevo.valor != control.valor:
                control.valor = nuevo.valor
                valor.set_text(str(nuevo.valor))
                if isinstance(widget, Gtk.Switch):
                    widget.set_active(bool(nuevo.valor))
                elif isinstance(widget, Gtk.Scale):
                    widget.set_value(nuevo.valor)

    def on_vivo(self, switch, _param):
        if switch.get_active():
            self.iniciar_vista()
        else:
            self.detener_vista()

    def iniciar_vista(self):
        if not self.dev:
            self.vivo.set_active(False)
            return
        if self.gst is None:
            try:
                gi.require_version("Gst", "1.0")
                from gi.repository import Gst

                Gst.init(None)
            except Exception:
                self.estado.set_text(t("Falta GStreamer para la vista en vivo."))
                self.vivo.set_active(False)
                return
            self.gst = Gst
        self.detener_vista()
        texto = (
            "v4l2src device=%s ! videoconvert ! videoscale ! videorate ! "
            "video/x-raw,width=256,height=144,framerate=12/1 ! gtksink name=vista"
        ) % self.dev
        try:
            self.tuberia = self.gst.parse_launch(texto)
            hundidor = self.tuberia.get_by_name("vista")
            self.widget_vista = hundidor.props.widget
        except Exception:
            self.tuberia = None
            self.estado.set_text(t("No pude abrir la cámara para la vista en vivo."))
            self.vivo.set_active(False)
            return
        self.vista.add(self.widget_vista)
        self.widget_vista.show()
        self.vista.show()
        resultado = self.tuberia.set_state(self.gst.State.PLAYING)
        if resultado == self.gst.StateChangeReturn.FAILURE:
            self.detener_vista()
            self.estado.set_text(t("La cámara no dio imagen."))
            self.vivo.set_active(False)

    def detener_vista(self):
        if not self.tuberia:
            self.vista.hide()
            return
        self.tuberia.set_state(self.gst.State.NULL)
        if self.widget_vista.get_parent():
            self.vista.remove(self.widget_vista)
        self.widget_vista.destroy()
        self.tuberia = None
        self.widget_vista = None
        self.vista.hide()

    def on_cerrar(self, _ventana):
        self.detener_vista()

    def on_guardar(self, _boton):
        if not self.dev:
            return
        self.actualizar_estados()
        if camara.guardar(self.dev, self.lista):
            self.estado.set_text(t("Guardado. Se aplica solo al iniciar sesión."))
        else:
            self.estado.set_text(t("No pude guardar. Revisa el aviso de la cámara."))

    def on_restablecer(self, _boton):
        if not self.dev:
            return
        for control in self.lista:
            if control.solo_lectura:
                continue
            camara.poner(self.dev, control.nombre, control.defecto)
        self.cargar()
        self.estado.set_text(t("Valores de fábrica aplicados"))


def cargar_estilo():
    proveedor = Gtk.CssProvider()
    proveedor.load_from_path(os.path.join(BASE, "style.css"))
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), proveedor, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )


def main():
    GLib.set_prgname("makcam")
    cargar_estilo()
    ventana = Ventana()
    ventana.connect("destroy", Gtk.main_quit)
    ventana.connect("destroy", ventana.on_cerrar)
    ventana.show_all()
    ventana.menu.select_row(ventana.menu.get_row_at_index(0))
    Gtk.main()


if __name__ == "__main__":
    main()
