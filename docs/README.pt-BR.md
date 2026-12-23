<div align="center">

# Climate

**Controle seus ar-condicionados pela barra do [Omarchy](https://omarchy.org).**

Ligar, temperatura, modo, ventilação, direção do ar e todas as funções do seu aparelho, a um clique.

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](../LICENSE)
![Plugin do shell do Omarchy](https://img.shields.io/badge/Omarchy-plugin%20do%20shell-1e66f5)
![Biblioteca padrão do Python](https://img.shields.io/badge/python-s%C3%B3%20stdlib-3776ab)
![Idiomas](https://img.shields.io/badge/i18n-en%20%C2%B7%20pt--BR%20%C2%B7%20es-8839ef)

[English](../README.md) · **Português (Brasil)** · [Español](README.es.md)

</div>

---

## Sumário

- [Recursos](#recursos)
- [Aparelhos compatíveis](#aparelhos-compatíveis)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Primeiros passos](#primeiros-passos)
- [Usando o widget](#usando-o-widget)
- [Ajustes](#ajustes)
- [Linha de comando](#linha-de-comando)
- [Privacidade e segurança](#privacidade-e-segurança)
- [Como funciona](#como-funciona)
- [Solução de problemas](#solução-de-problemas)
- [Remoção](#remoção)
- [Como contribuir](#como-contribuir)
- [Créditos](#créditos)
- [Licença](#licença)

## Recursos

- **Tudo à vista na barra**: a temperatura do ambiente e um ícone com o modo
  atual (frio, quente, desumidificar, ventilar, auto) do aparelho que está
  ligado.
- **Controle completo num card**: ligar e desligar, temperatura desejada, modo,
  velocidade da ventilação (incluindo silencioso e turbo), direção do ar
  vertical e horizontal, e funções como ECO, sono, display, bipe, ionizador,
  antimofo, brisa suave, aquecer a 8 °C e autolimpeza.
- **Só o que o seu aparelho tem**: cada controle aparece apenas quando o
  aparelho informa que o suporta.
- **Vários aparelhos, um só lugar**: uma aba por ar-condicionado. Aparelhos
  adicionados no app do fabricante aparecem sozinhos.
- **Celsius ou Fahrenheit**: muda o ajuste de unidade do próprio aparelho, o
  mesmo do app do fabricante.
- **Login sem senha**: escaneie um QR code com o app do fabricante. A sua senha
  nunca é pedida nem guardada.
- **Segue o Omarchy**: o seu tema, e o idioma do Omarchy ou um que você escolher
  (English, Português, Español).
- **Leve**: um único programa em Python, só com a biblioteca padrão. Nada para
  instalar além do que o Omarchy já traz.

## Aparelhos compatíveis

| Marca | App | Conexão | Login | Situação |
|---|---|---|---|---|
| TCL | TCL Home | Nuvem da TCL | QR code | Compatível |

Testado com ar-condicionados split da TCL vendidos no Brasil. Aparelhos de
janela e portáteis usam a mesma nuvem e devem funcionar; relatos são bem-vindos.
Contas registradas na China continental usam outro serviço e ainda não são
compatíveis.

Os módulos Wi-Fi da TCL não aceitam conexões locais: eles só conversam com a
nuvem da TCL. Por isso os comandos passam pela internet, como acontece no app
TCL Home, e levam alguns segundos para chegar ao aparelho.

Outras marcas podem entrar como novos provedores. Veja
[Como contribuir](#como-contribuir).

## Requisitos

- [Omarchy](https://omarchy.org) com o shell do Omarchy
- `python3`, `qrencode`, `zbar` e `imagemagick`, todos instalados com o Omarchy
- Uma conta no app do fabricante com os seus ar-condicionados já pareados

## Instalação

Pelo git:

```bash
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

Ou manualmente:

```bash
git clone https://github.com/vitorsavedra/omarchy-climate \
  ~/.config/omarchy/plugins/io.github.vitorsavedra.climate
omarchy plugin enable io.github.vitorsavedra.climate
omarchy bar put io.github.vitorsavedra.climate --section right
```

## Primeiros passos

1. Clique no ícone do ar-condicionado na barra.
2. Escolha **Entrar com o TCL Home**. Um QR code aparece no card.
3. No celular, abra o **TCL Home**, toque no ícone de leitura e escaneie o
   código. Use o leitor do app, não a câmera do celular.
4. Aprove o login no app. Em poucos segundos o card passa a mostrar os seus
   aparelhos.

A sessão se renova sozinha. O QR code só volta a aparecer se você sair ou se a
TCL encerrar a sessão.

## Usando o widget

| Ação | Resultado |
|---|---|
| Clique | Abre ou fecha o card |
| Rolar sobre o ícone | Sobe ou desce a temperatura desejada de um aparelho ligado |
| Clique do meio | Atualiza na hora |
| Passar o mouse | Aparelho, modo, temperatura desejada e do ambiente |

Mudanças feitas em sequência rápida, como vários cliques em **+**, são enviadas
como um único comando. O card mostra a mudança na hora e a confirma com a nuvem
alguns segundos depois.

Para parear um ar-condicionado novo, adicione-o no app do fabricante. Ele
aparece sozinho no card.

## Ajustes

Abra o card e clique no ícone de engrenagem:

- **Unidade**: °C ou °F. Muda o ajuste de unidade do próprio aparelho.
- **Idioma**: Automático (segue o Omarchy), Português, English ou Español.

A escolha de idioma fica salva em `~/.local/state/omarchy-climate/settings.json`.

### Intervalo de atualização

O widget pergunta à nuvem o estado dos aparelhos a cada 60 segundos enquanto
está na barra, e mais uma vez alguns segundos depois de cada mudança. Para mudar
o intervalo (no mínimo 15 segundos):

```bash
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Linha de comando

O widget é movido pelo `backend/cli.py`, que também pode ser usado sozinho.
Todos os comandos respondem em JSON, menos o `login` interativo.

```bash
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py

python3 "$cli" login --country BR        # entra com um QR code no terminal
python3 "$cli" accounts                  # contas conectadas
python3 "$cli" state                     # todos os ar-condicionados e o estado deles
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                    # sai e apaga os tokens
```

| Ajuste | Valores |
|---|---|
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | uma temperatura em °C, dentro da faixa do aparelho |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

O `state` lista em `controls` os ajustes que cada aparelho aceita.

## Privacidade e segurança

- **Sem senha.** O login é um QR code aprovado no app do fabricante.
- **Os tokens ficam no seu computador**, em
  `~/.local/state/omarchy-climate/accounts.json`, que só o seu usuário consegue
  ler (permissão `0600`).
- **Só os servidores do fabricante são contatados.** Na TCL, são
  `*.account.tcl.com` e `*-iot-api-prod.tcljd.com`, escolhidos pelo país da sua
  conta. Qualquer outro endereço, e qualquer redirecionamento, é recusado.
- **Nenhum conteúdo remoto é exibido.** O QR code de login é lido e redesenhado
  localmente. Os nomes dos aparelhos aparecem como texto simples.
- **Nenhum comando de shell é montado com dados.** O widget chama o motor com
  uma lista fixa de argumentos.
- **O tráfego em segundo plano é limitado** a uma lista de aparelhos por conta e
  uma consulta de estado por aparelho online a cada intervalo de atualização.

Plugins rodam dentro do shell do Omarchy sem isolamento. Leia o código antes de
instalar qualquer plugin, incluindo este.

## Como funciona

```
Widget da barra (QML)  ──>  backend/cli.py  ──>  provedor  ──>  nuvem do fabricante  ──>  ar-condicionado
 BarWidget.qml               JSON pelo stdout    tcl_cloud.py    (HTTPS)
 ClimateCard.qml                                  tcl_ac.py
 ClimateService.qml
```

- O `ClimateService.qml` roda o motor, guarda o estado, junta mudanças rápidas
  num só comando e faz as consultas periódicas.
- O `backend/cli.py` fala um vocabulário comum a todas as marcas: `power`,
  `mode`, `target`, `fan`, `swing_v` e assim por diante.
- Cada provedor traduz esse vocabulário de e para a API da sua marca. Um
  controle que o modelo não tem fica de fora, nunca é adivinhado.

## Solução de problemas

**O ícone não mostra temperatura.** O aparelho pode estar offline no app do
fabricante, ou a sessão pode ter terminado. Abra o card: ele diz qual dos dois.

**O QR code é recusado ou expira.** Gere outro pelo card. Escaneie com o leitor
de dentro do TCL Home, não com a câmera do celular, e confira se o app está na
conta dona dos aparelhos.

**Uma mudança demora a aparecer.** A nuvem leva alguns segundos para confirmar
uma mudança, às vezes até um minuto. O card já mostra o que você ajustou.

**Qualquer outra coisa.** Rode o motor você mesmo para ver o erro completo:

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py state
```

## Remoção

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

A última linha apaga os tokens e ajustes salvos. Remover o plugin nunca muda
nada nos seus ar-condicionados nem na sua conta do fabricante.

## Como contribuir

Issues e pull requests são bem-vindos, principalmente para novas marcas e
modelos.

- **Uma marca nova** é um novo módulo em `backend/climate/providers/` que faz o
  login, lista os aparelhos e traduz os ajustes comuns para a API dela.
  Registre-o em `providers/__init__.py`.
- **Um idioma novo** é mais um arquivo em `i18n/`, com o código de idioma do
  Omarchy. O que não estiver traduzido aparece em inglês.
- **Os commits** seguem os [Conventional Commits](https://www.conventionalcommits.org),
  em inglês.

Para testar uma mudança na sua própria barra:

```bash
tools/dev-install.sh
omarchy restart shell
```

## Créditos

Os endpoints da TCL seguem o cliente aberto da própria TCL,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant)
(MIT). O significado das propriedades dos ar-condicionados foi conferido com o
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration)
(MIT).

Este projeto não tem vínculo com a TCL, nem é endossado ou patrocinado por ela.
TCL e TCL Home são marcas registradas dos respectivos donos.

## Licença

[MIT](../LICENSE) © 2026 Vitor Savedra
