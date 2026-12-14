# MakCam

<p align="center">
  <img src="assets/icons/hicolor/256x256/apps/makcam.png" alt="MakCam" width="128" />
</p>

<p align="center">
  Ajusta el brillo, el color y la exposición de tu cámara web.<br/>
  Los cambios se aplican en vivo y se guardan para el próximo inicio de sesión.
</p>

<p align="center">
  <a href="https://github.com/makkispacejam99/makcam">Repositorio</a> ·
  <a href="https://ko-fi.com/makkispacejam">Apoyar en Ko-fi</a>
</p>

## Qué hace

- Ajusta brillo, contraste, saturación, gamma y nitidez en vivo.
- Ajustes avanzados: balance de blancos, exposición automática, frecuencia de red y más.
- Vista previa en vivo, apagada por defecto para ahorrar recursos.
- **Guardar** escribe `~/.local/bin/camara-ajustes.sh` y un servicio que aplica esos valores al iniciar sesión.
- **Restablecer** vuelve a los valores de fábrica.
- Interfaz en español e inglés, según el idioma del sistema.


## Capturas

<p align="center">
<img src="screenshots/1.png" alt="MakCam ajustes generales" width="32%" />
<img src="screenshots/2.png" alt="MakCam ajustes avanzados" width="32%" />
<img src="screenshots/3.png" alt="MakCam sobre nosotros" width="32%" />
</p>

## Instalación

```bash
git clone https://github.com/makkispacejam99/makcam.git
cd makcam
./instalar.sh
```

No pide contraseña. Instala solo para tu usuario en `~/.local/share/makcam`. Crea el icono en el menú y el comando `makcam`.

## Requisitos

- Python 3
- GTK 3
- `v4l-utils` para leer y aplicar los ajustes de la cámara
- GStreamer para la vista en vivo (opcional)

## Uso

1. Abre **MakCam** desde el menú de aplicaciones.
2. Mueve las barras. El cambio se aplica en vivo.
3. Pulsa **Guardar** para que quede al iniciar sesión.

## Apoyo

Hecho con ❤️ por MakkiDEV

- GitHub: https://github.com/makkispacejam99/makcam
- Ko-fi: https://ko-fi.com/makkispacejam

## Licencia

GPL-3.0-or-later. Ver el archivo `LICENSE` en este repositorio.
