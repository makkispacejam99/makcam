import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from i18n import t

PAGINAS = (
    ("general", "Ajustes generales", "preferences-system-symbolic"),
    ("avanzados", "Ajustes avanzados", "applications-system-symbolic"),
    ("sobre", "Sobre nosotros", "dialog-information-symbolic"),
)

VERSION = "1.0"


class Paginas:
    def menu_lateral(self):
        lado = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        lado.set_size_request(210, -1)
        lado.set_margin_top(14)
        lado.set_margin_bottom(14)
        lado.set_margin_start(12)
        lado.set_margin_end(12)

        self.titulo_lado = Gtk.Label(xalign=0)
        self.titulo_lado.set_markup("<b>MakCam</b>")
        lado.pack_start(self.titulo_lado, False, False, 0)
        lado.pack_start(Gtk.Separator(), False, False, 0)

        self.menu = Gtk.ListBox()
        self.menu.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.menu.get_style_context().add_class("menu-lateral")
        self.menu.connect("row-selected", self.on_pagina)
        for nombre, texto, icono in PAGINAS:
            fila = Gtk.ListBoxRow()
            fila.nombre = nombre
            dentro = Gtk.Box(spacing=10)
            dentro.set_margin_top(9)
            dentro.set_margin_bottom(9)
            dentro.set_margin_start(10)
            dentro.set_margin_end(10)
            imagen = Gtk.Image.new_from_icon_name(icono, Gtk.IconSize.MENU)
            imagen.get_style_context().add_class("menu-icono")
            dentro.pack_start(imagen, False, False, 0)
            etiqueta = Gtk.Label(label=t(texto), xalign=0)
            dentro.pack_start(etiqueta, True, True, 0)
            fila.add(dentro)
            self.menu.add(fila)
        lado.pack_start(self.menu, False, False, 0)
        return lado

    def pagina_general(self):
        pagina = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        pagina.set_border_width(16)

        self.selector = Gtk.ComboBoxText()
        self.selector.get_style_context().add_class("selector-camara")
        self.selector.connect("changed", self.on_equipo)
        pagina.pack_start(self.selector, False, False, 0)

        self.lista_caja = self.caja_lista(pagina)
        return pagina

    def columna_vista(self):
        columna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        columna.set_margin_top(16)
        columna.set_margin_bottom(16)
        columna.set_margin_end(16)

        fila_vivo = Gtk.Box(spacing=10)
        etiqueta_vivo = Gtk.Label(label=t("Vista en vivo"), xalign=0)
        etiqueta_vivo.get_style_context().add_class("control-nombre")
        fila_vivo.pack_start(etiqueta_vivo, True, True, 0)
        self.vivo = Gtk.Switch()
        self.vivo.set_halign(Gtk.Align.END)
        self.vivo.connect("notify::active", self.on_vivo)
        fila_vivo.pack_end(self.vivo, False, False, 0)
        columna.pack_start(fila_vivo, False, False, 0)

        self.vista = Gtk.ScrolledWindow()
        self.vista.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.NEVER)
        self.vista.set_size_request(256, 144)
        self.vista.set_propagate_natural_height(False)
        self.vista.set_propagate_natural_width(False)
        self.vista.get_style_context().add_class("vista")
        self.vista.set_no_show_all(True)
        self.vista.set_valign(Gtk.Align.START)
        columna.pack_start(self.vista, False, False, 0)
        return columna

    def caja_lista(self, pagina):
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_overlay_scrolling(False)
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        caja.set_valign(Gtk.Align.START)
        caja.set_margin_end(8)
        scroll.add(caja)
        pagina.pack_start(scroll, True, True, 0)
        return caja

    def pagina_avanzados(self):
        pagina = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        pagina.set_border_width(16)

        aviso = Gtk.Label(
            label=t("Estos ajustes cambian mucho la imagen. Cámbialos de a poco."),
            xalign=0,
        )
        aviso.set_line_wrap(True)
        aviso.get_style_context().add_class("estado")
        pagina.pack_start(aviso, False, False, 0)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_overlay_scrolling(False)
        self.caja_avanzados = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.caja_avanzados.set_valign(Gtk.Align.START)
        self.caja_avanzados.set_margin_end(8)
        scroll.add(self.caja_avanzados)
        pagina.pack_start(scroll, True, True, 0)
        return pagina

    def pagina_sobre(self):
        pagina = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        pagina.set_border_width(16)

        icono = Gtk.Image.new_from_icon_name("makcam", Gtk.IconSize.DIALOG)
        icono.set_pixel_size(72)
        icono.set_margin_bottom(6)
        pagina.pack_start(icono, False, False, 0)

        nombre = Gtk.Label(xalign=0)
        nombre.set_markup('<span size="x-large"><b>MakCam</b></span>')
        pagina.pack_start(nombre, False, False, 0)

        version = Gtk.Label(label=t("Versión %s") % VERSION, xalign=0)
        version.get_style_context().add_class("estado")
        pagina.pack_start(version, False, False, 0)

        pagina.pack_start(Gtk.Separator(), False, False, 0)

        for texto in (
            "Ajusta el brillo, el color y la exposición de tu cámara.",
            "Guardar escribe el archivo ~/.local/bin/camara-ajustes.sh y un servicio "
            "que aplica esos valores al iniciar sesión.",
            "Si el archivo no existe, MakCam lo crea solo la primera vez que abres la app.",
            "Hecha con ❤️ por MakkiDEV.",
        ):
            etiqueta = Gtk.Label(label=t(texto), xalign=0)
            etiqueta.set_line_wrap(True)
            pagina.pack_start(etiqueta, False, False, 0)
        return pagina
