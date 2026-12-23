# Climate

**Seus ar-condicionados a um clique, na barra do [Omarchy](https://omarchy.org).**
Ligar, temperatura, modo, ventilação, direção do ar e todas as funções do aparelho, sem pegar o celular.

![Omarchy](https://img.shields.io/badge/Omarchy-plugin_do_shell-1e66f5)
![QML](https://img.shields.io/badge/Qt_Quick-QML-41CD52?logo=qt&logoColor=white)
![Python](https://img.shields.io/badge/python-s%C3%B3_stdlib-3776AB?logo=python&logoColor=white)
![Idiomas](https://img.shields.io/badge/idiomas-en--US_%7C_pt--BR_%7C_es-8839ef)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](../LICENSE)

[English](../README.md) · **Português (Brasil)** · [Español](README.es.md)

<p align="center">
  <img src="images/cool-pt-BR.png" width="400" alt="O card do Climate abaixo da barra: o aparelho do escritório resfriando um ambiente de 26° para 23°, com controles de modo, ventilação, direção do ar e funções">
</p>

## Sobre

O Climate coloca seus ar-condicionados na barra do Omarchy. A barra mostra a
temperatura do ambiente e o que o aparelho está fazendo, e um clique abre um card
com todos os controles que o aparelho oferece, no mesmo estilo do resto do shell
do Omarchy e nas cores do seu tema.

O login na nuvem do fabricante é feito por um QR code que você escaneia no app
do fabricante, então o Climate nunca vê a sua senha. Cada marca é um pequeno
provedor por trás de um conjunto único de controles, e o card funciona igual
para todas.

## Capturas de tela

| Aquecendo o quarto | Ajustes | Login sem senha |
| :---: | :---: | :---: |
| <img src="images/heat-pt-BR.png" width="260" alt="O aparelho do quarto aquecendo um ambiente de 19° para 22° na ventilação silenciosa"> | <img src="images/settings-pt-BR.png" width="260" alt="A seção de ajustes com a unidade e o idioma"> | <img src="images/signin-pt-BR.png" width="260" alt="O QR code de login aguardando a leitura no TCL Home"> |
| _Uma aba por aparelho, cada um com seu modo e ventilação_ | _°C ou °F, e o idioma do card_ | _Escaneie uma vez no app do fabricante_ |

## Primeiros passos

```sh
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

1. Clique no ícone do ar-condicionado na barra e escolha **Entrar com o TCL Home**.
2. No app TCL Home, toque no ícone de leitura e escaneie o QR code do card.
3. Aprove o login no celular. Seus aparelhos aparecem em segundos.

A sessão se renova sozinha. Aparelhos que você parear depois no app do
fabricante aparecem no card sozinhos.

## Como usar

| Ação | Resultado |
| --- | --- |
| Clique | Abre ou fecha o card |
| Rolar sobre o ícone | Sobe ou desce a temperatura desejada de um aparelho ligado |
| Clique do meio | Atualiza na hora |
| Passar o mouse | Aparelho, modo, temperatura desejada e do ambiente |

Mudanças rápidas, como vários cliques em **+**, saem como um único comando. O
card mostra cada mudança na hora e a confirma com a nuvem alguns segundos
depois.

## Recursos

- **A barra num relance.** Temperatura do ambiente e um ícone com o modo do
  aparelho ligado: frio, quente, desumidificar, ventilar ou auto.
- **Todos os controles num card.** Ligar, temperatura desejada, modo,
  ventilação do silencioso ao turbo, direção do ar vertical e horizontal, ECO,
  sono, display, bipe, ionizador, antimofo, brisa suave, aquecer a 8 °C e
  autolimpeza.
- **Só o que o seu aparelho tem.** Cada controle aparece quando o aparelho o
  informa, então o card se ajusta a qualquer modelo.
- **Todos os seus aparelhos.** Uma aba por ar-condicionado, em qualquer cômodo
  e conta.
- **Celsius ou Fahrenheit.** Muda o ajuste de unidade do próprio aparelho, o
  mesmo do app do fabricante.
- **Login sem senha.** Um QR code aprovado no app do fabricante. A sua senha
  nunca é pedida nem guardada.
- **Em casa no Omarchy.** Seu tema, o idioma do Omarchy ou English, Português
  ou Español, e os controles e animações do próprio shell.
- **Nada para instalar.** Um motor em Python só com a biblioteca padrão, mais
  `qrencode`, `zbar` e `imagemagick`, que já vêm com o Omarchy.

## Marcas compatíveis

| Marca | App | Conexão | Login |
| --- | --- | --- | --- |
| TCL | TCL Home | Nuvem da TCL | QR code |

Os módulos Wi-Fi da TCL só conversam com a nuvem da TCL, então os comandos
passam pela internet, como acontece no app TCL Home. Contas da China
continental usam um serviço separado, ao qual o Climate não se conecta.

## Ajustes

A engrenagem do card guarda a **unidade** (°C ou °F) e o **idioma** (Automático
segue o Omarchy). O card se atualiza a cada 60 segundos enquanto está na barra;
para mudar isso:

```sh
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Linha de comando

O card é movido pelo `backend/cli.py`, que também funciona sozinho e responde
em JSON:

```sh
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py
python3 "$cli" login                      # entra com um QR code (país pelo fuso horário, ou --country XX)
python3 "$cli" state                      # todos os aparelhos e o estado deles
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                     # sai e apaga os tokens
```

| Ajuste | Valores |
| --- | --- |
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | °C, dentro da faixa do aparelho |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

## Privacidade

- Os tokens ficam em `~/.local/state/omarchy-climate/accounts.json`, que só você
  consegue ler.
- Só os servidores do próprio fabricante são contatados. Qualquer outro
  endereço, e qualquer redirecionamento, é recusado.
- Nada remoto é exibido: o QR code de login é redesenhado localmente e os nomes
  dos aparelhos aparecem como texto simples.
- O card chama o motor com argumentos fixos e nunca monta um comando de shell
  com dados.
- O tráfego em segundo plano é uma lista de aparelhos por conta e uma consulta
  de estado por aparelho online, a cada 60 segundos por padrão.

## Estrutura do projeto

```text
manifest.json          Manifesto do plugin para o shell do Omarchy
BarWidget.qml          O ícone da barra e o card em volta dele
ClimateCard.qml        Os controles do card
ClimateService.qml     Roda o motor, guarda o estado, junta mudanças, consulta
ClimateStrings.qml     Traduções com escolha de idioma
Units.js               Conversões entre Celsius e Fahrenheit
i18n/                  Textos em en, pt-BR e es
backend/
  cli.py               A linha de comando do motor
  climate/
    providers/         Um módulo por marca (tcl_cloud.py, tcl_ac.py)
    http.py            Cliente HTTPS com lista de hosts permitidos e limites de tamanho
    qr.py              Lê o QR code de login e o redesenha
    store.py           Armazenamento privado dos tokens
tools/                 Instalação local e capturas do README
docs/                  Traduções deste README e suas imagens
```

## Desenvolvimento

```sh
tools/dev-install.sh       # copia o plugin para ~/.config/omarchy/plugins
omarchy restart shell      # carrega o código novo
tools/screenshots.sh       # redesenha docs/images e preview.png no seu tema
```

Uma marca nova é um módulo em `backend/climate/providers/` que faz o login,
lista os aparelhos e traduz os ajustes comuns, registrado em
`providers/__init__.py`. Um idioma novo é um arquivo em `i18n/` com o código de
idioma do Omarchy. Os commits seguem os
[Conventional Commits](https://www.conventionalcommits.org).

## Remoção

```sh
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

Remover o plugin não muda nada nos seus aparelhos nem na sua conta do
fabricante.

## Créditos

Feito por Vitor Savedra.

Os endpoints da TCL seguem o cliente aberto da própria TCL,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant),
e as propriedades dos aparelhos foram conferidas com o
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration),
ambos MIT.

O Climate é um projeto independente, sem vínculo com nenhum fabricante de
ar-condicionado, nem endossado ou patrocinado por eles. Nomes de marcas e
produtos são marcas registradas dos respectivos donos.

## Licença

[MIT](../LICENSE)
