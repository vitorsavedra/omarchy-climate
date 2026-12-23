<div align="center">

# Climate

**Controla tus aires acondicionados desde la barra de [Omarchy](https://omarchy.org).**

Encendido, temperatura, modo, ventilador, dirección del aire y todas las funciones de tu equipo, a un clic.

[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)](../LICENSE)
![Plugin del shell de Omarchy](https://img.shields.io/badge/Omarchy-plugin%20del%20shell-1e66f5)
![Biblioteca estándar de Python](https://img.shields.io/badge/python-solo%20stdlib-3776ab)
![Idiomas](https://img.shields.io/badge/i18n-en%20%C2%B7%20pt--BR%20%C2%B7%20es-8839ef)

[English](../README.md) · [Português (Brasil)](README.pt-BR.md) · **Español**

</div>

---

## Contenido

- [Funciones](#funciones)
- [Equipos compatibles](#equipos-compatibles)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Primeros pasos](#primeros-pasos)
- [Uso del widget](#uso-del-widget)
- [Ajustes](#ajustes)
- [Línea de comandos](#línea-de-comandos)
- [Privacidad y seguridad](#privacidad-y-seguridad)
- [Cómo funciona](#cómo-funciona)
- [Solución de problemas](#solución-de-problemas)
- [Desinstalación](#desinstalación)
- [Cómo contribuir](#cómo-contribuir)
- [Créditos](#créditos)
- [Licencia](#licencia)

## Funciones

- **Todo a la vista en la barra**: la temperatura ambiente y un ícono con el
  modo actual (frío, calor, deshumidificar, ventilar, auto) del equipo que está
  encendido.
- **Control completo en una tarjeta**: encendido, temperatura objetivo, modo,
  velocidad del ventilador (incluidos silencioso y turbo), dirección del aire
  vertical y horizontal, y funciones como ECO, sueño, pantalla, pitido,
  ionizador, antimoho, brisa suave, calor a 8 °C y autolimpieza.
- **Solo lo que tiene tu equipo**: cada control aparece solo cuando el equipo
  indica que lo admite.
- **Varios equipos, un solo lugar**: una pestaña por aire acondicionado. Los
  equipos que agregues en la app del fabricante aparecen solos.
- **Celsius o Fahrenheit**: cambia el ajuste de unidad del propio equipo, el
  mismo de la app del fabricante.
- **Inicio de sesión sin contraseña**: escanea un código QR con la app del
  fabricante. Tu contraseña nunca se pide ni se guarda.
- **Sigue a Omarchy**: tu tema, y el idioma de Omarchy o uno que elijas
  (English, Português, Español).
- **Ligero**: un único programa en Python, solo con la biblioteca estándar. No
  hay que instalar nada más de lo que ya trae Omarchy.

## Equipos compatibles

| Marca | App | Conexión | Inicio de sesión | Estado |
|---|---|---|---|---|
| TCL | TCL Home | Nube de TCL | Código QR | Compatible |

Probado con aires acondicionados split de TCL vendidos en Brasil. Los equipos de
ventana y portátiles usan la misma nube y deberían funcionar; los reportes son
bienvenidos. Las cuentas registradas en China continental usan otro servicio y
todavía no son compatibles.

Los módulos Wi-Fi de TCL no aceptan conexiones locales: solo hablan con la nube
de TCL. Por eso los comandos pasan por internet, como ocurre en la app TCL Home,
y tardan unos segundos en llegar al equipo.

Se pueden agregar otras marcas como nuevos proveedores. Consulta
[Cómo contribuir](#cómo-contribuir).

## Requisitos

- [Omarchy](https://omarchy.org) con el shell de Omarchy
- `python3`, `qrencode`, `zbar` e `imagemagick`, todos instalados con Omarchy
- Una cuenta en la app del fabricante con tus aires acondicionados ya vinculados

## Instalación

Desde git:

```bash
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

O a mano:

```bash
git clone https://github.com/vitorsavedra/omarchy-climate \
  ~/.config/omarchy/plugins/io.github.vitorsavedra.climate
omarchy plugin enable io.github.vitorsavedra.climate
omarchy bar put io.github.vitorsavedra.climate --section right
```

## Primeros pasos

1. Haz clic en el ícono del aire acondicionado en la barra.
2. Elige **Iniciar sesión con TCL Home**. Aparece un código QR en la tarjeta.
3. En el teléfono, abre **TCL Home**, toca el ícono de escanear y escanea el
   código. Usa el escáner de la app, no la cámara del teléfono.
4. Aprueba el inicio de sesión en la app. En unos segundos la tarjeta muestra
   tus equipos.

La sesión se renueva sola. Solo volverás a ver el código QR si cierras sesión o
si TCL termina la sesión.

## Uso del widget

| Acción | Resultado |
|---|---|
| Clic | Abre o cierra la tarjeta |
| Desplazar sobre el ícono | Sube o baja la temperatura objetivo de un equipo encendido |
| Clic central | Actualiza al momento |
| Pasar el puntero | Equipo, modo, temperatura objetivo y ambiente |

Los cambios hechos en una secuencia rápida, como varios clics en **+**, se envían
como un solo comando. La tarjeta muestra el cambio al instante y lo confirma con
la nube unos segundos después.

Para vincular un aire acondicionado nuevo, agrégalo en la app del fabricante.
Aparece solo en la tarjeta.

## Ajustes

Abre la tarjeta y haz clic en el ícono del engranaje:

- **Unidad**: °C o °F. Cambia el ajuste de unidad del propio equipo.
- **Idioma**: Automático (sigue a Omarchy), Português, English o Español.

La elección de idioma se guarda en `~/.local/state/omarchy-climate/settings.json`.

### Intervalo de actualización

El widget consulta a la nube el estado de tus equipos cada 60 segundos mientras
está en la barra, y una vez más unos segundos después de cada cambio. Para
cambiar el intervalo (15 segundos como mínimo):

```bash
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Línea de comandos

El widget funciona con `backend/cli.py`, que también se puede usar por separado.
Todos los comandos responden en JSON, salvo el `login` interactivo.

```bash
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py

python3 "$cli" login --country BR        # inicia sesión con un código QR en la terminal
python3 "$cli" accounts                  # cuentas conectadas
python3 "$cli" state                     # todos los aires acondicionados y su estado
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                    # cierra sesión y borra los tokens
```

| Ajuste | Valores |
|---|---|
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | una temperatura en °C, dentro del rango del equipo |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

`state` muestra en `controls` los ajustes que acepta cada equipo.

## Privacidad y seguridad

- **Sin contraseña.** El inicio de sesión es un código QR aprobado en la app del
  fabricante.
- **Los tokens se quedan en tu computadora**, en
  `~/.local/state/omarchy-climate/accounts.json`, que solo tu usuario puede leer
  (permiso `0600`).
- **Solo se contactan los servidores del fabricante.** En TCL son
  `*.account.tcl.com` y `*-iot-api-prod.tcljd.com`, según el país de tu cuenta.
  Cualquier otra dirección, y cualquier redirección, se rechaza.
- **No se muestra contenido remoto.** El código QR de inicio de sesión se lee y
  se vuelve a dibujar localmente. Los nombres de los equipos se muestran como
  texto plano.
- **No se arman comandos de shell con datos.** El widget llama al motor con una
  lista fija de argumentos.
- **El tráfico en segundo plano está limitado** a una lista de equipos por
  cuenta y una consulta de estado por equipo en línea en cada intervalo.

Los plugins se ejecutan dentro del shell de Omarchy sin aislamiento. Lee el
código antes de instalar cualquier plugin, incluido este.

## Cómo funciona

```
Widget de la barra (QML)  ──>  backend/cli.py  ──>  proveedor  ──>  nube del fabricante  ──>  aire acondicionado
 BarWidget.qml                  JSON por stdout     tcl_cloud.py     (HTTPS)
 ClimateCard.qml                                     tcl_ac.py
 ClimateService.qml
```

- `ClimateService.qml` ejecuta el motor, guarda el estado, agrupa los cambios
  rápidos en un solo comando y hace las consultas periódicas.
- `backend/cli.py` habla un vocabulario común a todas las marcas: `power`,
  `mode`, `target`, `fan`, `swing_v`, etc.
- Cada proveedor traduce ese vocabulario hacia y desde la API de su marca. Un
  control que el modelo no tiene se deja fuera, nunca se adivina.

## Solución de problemas

**El ícono no muestra temperatura.** El equipo puede estar sin conexión en la
app del fabricante, o la sesión puede haber terminado. Abre la tarjeta: indica
cuál de las dos.

**El código QR es rechazado o vence.** Genera otro desde la tarjeta. Escanéalo
con el escáner de TCL Home, no con la cámara del teléfono, y verifica que la app
esté en la cuenta dueña de los equipos.

**Un cambio tarda en aparecer.** La nube tarda unos segundos en confirmar un
cambio, a veces hasta un minuto. La tarjeta ya muestra lo que ajustaste.

**Cualquier otra cosa.** Ejecuta el motor tú mismo para ver el error completo:

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py state
```

## Desinstalación

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

La última línea borra los tokens y ajustes guardados. Quitar el plugin nunca
cambia nada en tus aires acondicionados ni en tu cuenta del fabricante.

## Cómo contribuir

Los issues y pull requests son bienvenidos, sobre todo para nuevas marcas y
modelos.

- **Una marca nueva** es un nuevo módulo en `backend/climate/providers/` que
  inicia sesión, lista los equipos y traduce los ajustes comunes a su API.
  Regístralo en `providers/__init__.py`.
- **Un idioma nuevo** es un archivo más en `i18n/`, con el código de idioma de
  Omarchy. Lo que no esté traducido aparece en inglés.
- **Los commits** siguen los [Conventional Commits](https://www.conventionalcommits.org),
  en inglés.

Para probar un cambio en tu propia barra:

```bash
tools/dev-install.sh
omarchy restart shell
```

## Créditos

Los endpoints de TCL siguen el cliente abierto de la propia TCL,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant)
(MIT). El significado de las propiedades de los aires acondicionados se
contrastó con
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration)
(MIT).

Este proyecto no está afiliado, respaldado ni patrocinado por TCL. TCL y TCL Home
son marcas registradas de sus respectivos dueños.

## Licencia

[MIT](../LICENSE) © 2026 Vitor Savedra
