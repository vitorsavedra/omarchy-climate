# Climate

**Tus aires acondicionados a un clic, en la barra de [Omarchy](https://omarchy.org).**
Encendido, temperatura, modo, ventilador, dirección del aire y todas las funciones del equipo, sin tomar el teléfono.

![Omarchy](https://img.shields.io/badge/Omarchy-plugin_del_shell-1e66f5)
![QML](https://img.shields.io/badge/Qt_Quick-QML-41CD52?logo=qt&logoColor=white)
![Python](https://img.shields.io/badge/python-solo_stdlib-3776AB?logo=python&logoColor=white)
![Idiomas](https://img.shields.io/badge/idiomas-en--US_%7C_pt--BR_%7C_es-8839ef)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-blue)](../LICENSE)

[English](../README.md) · [Português (Brasil)](README.pt-BR.md) · **Español**

<p align="center">
  <img src="images/cool-es.png" width="400" alt="La tarjeta de Climate bajo la barra: el equipo de la oficina enfriando un ambiente de 26° a 23°, con controles de modo, ventilador, dirección del aire y funciones">
</p>

## Acerca de

Climate pone tus aires acondicionados en la barra de Omarchy. La barra muestra
la temperatura ambiente y lo que está haciendo el equipo, y un clic abre una
tarjeta con todos los controles que ofrece, con el mismo estilo que el resto del
shell de Omarchy y en los colores de tu tema.

Inicia sesión en la nube del fabricante con un código QR que escaneas en la app
del fabricante, así que Climate nunca ve tu contraseña. Cada marca es un pequeño
proveedor detrás de un mismo conjunto de controles, y la tarjeta funciona igual
para todas.

## Capturas de pantalla

| Calentando el dormitorio | Ajustes | Inicio de sesión sin contraseña |
| :---: | :---: | :---: |
| <img src="images/heat-es.png" width="260" alt="El equipo del dormitorio calentando un ambiente de 19° a 22° con el ventilador silencioso"> | <img src="images/settings-es.png" width="260" alt="La sección de ajustes con la unidad y el idioma"> | <img src="images/signin-es.png" width="260" alt="El código QR de inicio de sesión esperando a ser escaneado en TCL Home"> |
| _Una pestaña por equipo, cada uno con su modo y ventilador_ | _°C o °F, y el idioma de la tarjeta_ | _Escanea una vez en la app del fabricante_ |

## Primeros pasos

```sh
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

1. Haz clic en el ícono del aire acondicionado en la barra y elige
   **Iniciar sesión con TCL Home**.
2. En la app TCL Home, toca el ícono de escanear y escanea el código QR de la
   tarjeta.
3. Aprueba el inicio de sesión en el teléfono. Tus equipos aparecen en segundos.

La sesión se renueva sola. Los equipos que vincules después en la app del
fabricante aparecen solos en la tarjeta.

## Cómo usarlo

| Acción | Resultado |
| --- | --- |
| Clic | Abre o cierra la tarjeta |
| Desplazar sobre el ícono | Sube o baja la temperatura objetivo de un equipo encendido |
| Clic central | Actualiza al momento |
| Pasar el puntero | Equipo, modo, temperatura objetivo y ambiente |

Los cambios rápidos, como varios clics en **+**, salen como un solo comando. La
tarjeta muestra cada cambio al instante y lo confirma con la nube unos segundos
después.

## Funciones

- **La barra de un vistazo.** Temperatura ambiente y un ícono con el modo del
  equipo encendido: frío, calor, deshumidificar, ventilar o auto.
- **Todos los controles en una tarjeta.** Encendido, temperatura objetivo,
  modo, ventilador de silencioso a turbo, dirección del aire vertical y
  horizontal, ECO, sueño, pantalla, pitido, ionizador, antimoho, brisa suave,
  calor a 8 °C y autolimpieza.
- **Solo lo que tiene tu equipo.** Cada control aparece cuando el equipo lo
  informa, así que la tarjeta se adapta a cualquier modelo.
- **Todos tus equipos.** Una pestaña por aire acondicionado, en cualquier
  habitación y cuenta.
- **Celsius o Fahrenheit.** Cambia el ajuste de unidad del propio equipo, el
  mismo de la app del fabricante.
- **Inicio de sesión sin contraseña.** Un código QR aprobado en la app del
  fabricante. Tu contraseña nunca se pide ni se guarda.
- **Como en casa en Omarchy.** Tu tema, el idioma de Omarchy o English,
  Português o Español, y los controles y animaciones del propio shell.
- **Nada que instalar.** Un motor en Python solo con la biblioteca estándar,
  más `qrencode`, `zbar` e `imagemagick`, que ya vienen con Omarchy.

## Marcas compatibles

| Marca | App | Conexión | Inicio de sesión |
| --- | --- | --- | --- |
| TCL | TCL Home | Nube de TCL | Código QR |

Los módulos Wi-Fi de TCL solo hablan con la nube de TCL, así que los comandos
viajan por internet, como en la app TCL Home. Las cuentas de China continental
usan un servicio aparte al que Climate no se conecta.

## Ajustes

El engranaje de la tarjeta guarda la **unidad** (°C o °F) y el **idioma**
(Automático sigue a Omarchy). La tarjeta se actualiza cada 60 segundos mientras
está en la barra; para cambiarlo:

```sh
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Línea de comandos

La tarjeta funciona con `backend/cli.py`, que también se usa por separado y
responde en JSON:

```sh
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py
python3 "$cli" login                      # inicia sesión con un código QR (país por la zona horaria, o --country XX)
python3 "$cli" state                      # todos los equipos y su estado
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                     # cierra sesión y borra los tokens
```

| Ajuste | Valores |
| --- | --- |
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | °C, dentro del rango del equipo |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

## Privacidad

- Los tokens se guardan en `~/.local/state/omarchy-climate/accounts.json`, que
  solo tú puedes leer.
- Solo se contactan los servidores del propio fabricante. Cualquier otra
  dirección, y cualquier redirección, se rechaza.
- No se muestra nada remoto: el código QR de inicio de sesión se redibuja
  localmente y los nombres de los equipos se muestran como texto plano.
- La tarjeta llama al motor con argumentos fijos y nunca arma un comando de
  shell con datos.
- El tráfico en segundo plano es una lista de equipos por cuenta y una consulta
  de estado por equipo en línea, cada 60 segundos por defecto.

## Estructura del proyecto

```text
manifest.json          Manifiesto del plugin para el shell de Omarchy
BarWidget.qml          El ícono de la barra y la tarjeta a su alrededor
ClimateCard.qml        Los controles de la tarjeta
ClimateService.qml     Ejecuta el motor, guarda el estado, agrupa cambios, consulta
ClimateStrings.qml     Traducciones con elección de idioma
Units.js               Conversiones entre Celsius y Fahrenheit
i18n/                  Textos en en, pt-BR y es
backend/
  cli.py               La línea de comandos del motor
  climate/
    providers/         Un módulo por marca (tcl_cloud.py, tcl_ac.py)
    http.py            Cliente HTTPS con lista de hosts permitidos y límites de tamaño
    qr.py              Lee el código QR de inicio de sesión y lo redibuja
    store.py           Almacenamiento privado de los tokens
tools/                 Instalación local y capturas del README
docs/                  Traducciones de este README y sus imágenes
```

## Desarrollo

```sh
tools/dev-install.sh       # copia el plugin a ~/.config/omarchy/plugins
omarchy restart shell      # carga el código nuevo
tools/screenshots.sh       # redibuja docs/images y preview.png en tu tema
```

Una marca nueva es un módulo en `backend/climate/providers/` que inicia sesión,
lista los equipos y traduce los ajustes comunes, registrado en
`providers/__init__.py`. Un idioma nuevo es un archivo en `i18n/` con el código
de idioma de Omarchy. Los commits siguen los
[Conventional Commits](https://www.conventionalcommits.org).

## Desinstalación

```sh
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

Quitar el plugin no cambia nada en tus equipos ni en tu cuenta del fabricante.

## Créditos

Hecho por Vitor Savedra.

Los endpoints de TCL siguen el cliente abierto de la propia TCL,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant),
y las propiedades de los equipos se contrastaron con
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration),
ambos MIT.

Climate es un proyecto independiente, sin afiliación con ningún fabricante de
aires acondicionados, ni respaldado ni patrocinado por ellos. Los nombres de
marcas y productos son marcas registradas de sus respectivos dueños.

## Licencia

[MIT](../LICENSE)
