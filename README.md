# 🌙 El Pueblo Duerme

Aplicación web multijugador con estética de **códice y videojuego medieval** para jugar a **El Pueblo Duerme** (*Los Hombres Lobo de Castronegro*) usando un ordenador o televisor como **Crónica del Narrador (Host)** y los **móviles** de los jugadores como cartas secretas y controles de acción.

![Ilustración de la Villa](static/village-banner.jpg)

---

## ✨ Características principales

- **Doble pantalla (Host + Móviles)**:
  - **Pantalla del Host (`/host`)**: tablero público para proyectar o llevar la partida, protegido con **Clave de Host**, con selector visual de roles, pergamino del pregonero y estado de los habitantes.
  - **Códice del Jugador (`/`)**: interfaz móvil pensada para jugar con una mano, con **Carta de Destino 3D** que gira al tocarla para revelar u ocultar tu rol con seguridad.
- **Censo público permanente en pergamino claro**: cada jugador ve en todo momento en su móvil quién sigue con vida, quién tiene una **carta pública** (*Aldeano-Aldeano* o *El Tonto del Pueblo* descubierto) y **quién ha muerto junto con el rol que tenía**. Durante el día se vota directamente tocando sobre esa misma lista.
- **Estética y dibujos medievales**: ilustración panorámica estilo grabado que cambia dinámicamente entre la noche, el turno de la Bruja y el amanecer, además de **11 escudos SVG estilo xilografía medieval** hechos a medida para cada rol, antorchas animadas y sellos de lacre.
- **Música medieval y efectos de sonido (100 % locales)**: sintetizador Web Audio integrado (sin descargas externas) con música trovadoresca adaptativa en Re Dórico, **aullido de lobo** al caer la noche, **campana fúnebre** cuando muere alguien, cuerno al amanecer, ballesta del Cazador y fanfarria final. Las acciones nocturnas en el móvil son silenciosas para no delatar a nadie en la sala.
- **Red local o Internet**: escucha en `0.0.0.0` y muestra en el lobby tanto la **IP privada (Wi-Fi)** como la **IP pública (Internet)**.

---

## 📋 Requisitos

- **Python 3.9+** con **Flask**, o bien **[uv](https://docs.astral.sh/uv/)** (que descarga y ejecuta Flask automáticamente en un entorno aislado).
- Un navegador moderno en el ordenador del Host y en los móviles de los jugadores.
- Mínimo **4 jugadores** para iniciar una partida.

---

## 🚀 Instalación y puesta en marcha

### Opción 1: Ejecutar directamente con `uv` (recomendado)

No necesitas crear entornos virtuales ni instalar paquetes manualmente:

```bash
uv run --with flask python app.py
```

### Opción 2: Ejecutar con Python y `pip`

```bash
python -m venv .venv
# En Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# En Linux / macOS:
# source .venv/bin/activate

pip install flask
python app.py
```

### Salida al arrancar

Al iniciar el servidor verás en la terminal las direcciones de acceso y la **Clave de Host** generada para esa sesión:

```text
Pantalla HOST (ordenador): http://192.168.1.35:5000/host
Clave de HOST:             A7F3C9
Jugadores (red local):     http://192.168.1.35:5000/
Jugadores (internet):      http://203.0.113.42:5000/
```

### Variables de entorno opcionales

Puedes personalizar el arranque definiendo estas variables antes de lanzar `app.py`:

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `HOST_KEY` | Fija una clave personalizada para entrar en `/host`. | Clave aleatoria de 6 caracteres hexadecimales |
| `PORT` | Puerto TCP en el que escucha el servidor Flask. | `5000` |
| `PUBLIC_IP` | Fuerza la IP pública mostrada en el lobby del Host. | Autodetectada al iniciar |

Ejemplo en **PowerShell (Windows)**:

```powershell
$env:HOST_KEY = "castillo"
$env:PORT = "5000"
uv run --with flask python app.py
```

Ejemplo en **Bash (Linux / macOS)**:

```bash
HOST_KEY="castillo" PORT=5000 uv run --with flask python app.py
```

---

## 🎮 Guía de uso paso a paso

### 1. Configurar la sala desde el Host (`/host`)

1. Abre `http://127.0.0.1:5000/host` (o `http://<TU_IP_LOCAL>:5000/host`) en el ordenador.
2. Introduce la **Clave de HOST** mostrada en la terminal y pulsa **Abrir Crónica**.
3. En la pantalla de reclutamiento (**Lobby**) verás:
   - Los dos carteles de conexión: **Posada Local (Mismo Wi-Fi)** con tu IP privada y **Tierras Lejanas (Internet)** con tu IP pública.
   - Los habitantes que se van uniendo en tiempo real.
   - El panel **Gremios y Roles de la Partida**:
     - Ajusta con `−` / `+` el número de **Lobos normales**.
     - Activa o desactiva cualquiera de los **9 roles especiales** haciendo clic en sus cartas.
     - Los jugadores restantes se completarán automáticamente como **Aldeanos comunes**.
     - *Reglas de validación*: debe haber al menos **1 lobo** (normal o Lobo Albino) y el número de roles seleccionados no puede superar el total de jugadores unidos.
4. Cuando haya **4 o más jugadores**, pulsa **⚔️ Comenzar Partida**.

### 2. Jugar desde el móvil (`/`)

1. Cada jugador abre en el navegador de su móvil la URL indicada por el Host, escribe su nombre y pulsa **⚜️ Entrar en la Villa**.
2. Una vez comenzada la partida, la pantalla del móvil se organiza en cuatro zonas claras:
   - **Escena superior con narración**: muestra la fase actual y el relato del pregonero sobre la ilustración de la villa (que cambia de iluminación entre noche y día).
   - **Carta de Destino 3D**: permanece **sellada con lacre** por defecto. Tócala para girarla y consultar en secreto tu rol, tu descripción, tus compañeros lobos, tu pareja enamorada o el historial de visiones de la Vidente. Vuelve a tocarla para sellarla.
   - **Panel de acción (oscuro)**: aparece cuando tu rol debe actuar en secreto durante la noche (o cuando el Cazador debe disparar).
   - **📜 Habitantes de la Villa (pergamino claro)**: visible **en todo momento**. Muestra:
     - Quiénes siguen **con vida** (`🕯️ Con vida · Carta oculta`).
     - Quiénes tienen **carta pública** visible para todos (*Aldeano-Aldeano* desde el inicio o *El Tonto del Pueblo* tras ser descubierto).
     - El **camposanto de caídos** (`⚰️ Caídos en la Villa`) indicando **qué rol tenía cada jugador muerto**.
3. **Votación durante el Día**:
   - En la fase de **Día**, las filas de los demás habitantes vivos dentro del pergamino claro de **Habitantes de la Villa** se vuelven botones interactivos (`⚖️ Votar`).
   - Al tocar a un jugador queda marcado con **`🩸 Tu Voto`** y una barra superior muestra cuántos habitantes han votado (`X / Y han votado`).
   - **La votación no se cierra sola al votar el último**: cualquiera puede cambiar su voto mientras continúa el debate hasta que el Narrador pulse **`⚖️ Finalizar Votación`** en `/host`.

### 3. Controles de música y sonido

- Tanto en `/host` como en los móviles hay dos botones en la esquina superior derecha: **`🎵 Música`** y **`🔔 Sonidos`**.
- El navegador activará el audio automáticamente con el primer toque o clic en la pantalla.
- **Consejo para jugar en la misma habitación**: deja la música y los efectos activados en el ordenador/TV del **Host** y toca `🎵 OFF` en los móviles si preferís que el ambiente suene desde un único altavoz central.

### 4. Controles del Host durante la partida

- **`⚖️ Finalizar Votación`** *(fase de Día)*: cierra las urnas, resuelve las acusaciones (o empates) y aplica el veredicto.
- **`🌙 Hacer Caer la Noche`** *(tras el veredicto del Día)*: da paso a la siguiente noche.
- **`⏳ Forzar Fin de Fase`** *(fases nocturnas o disparo del Cazador)*: permite avanzar manualmente si algún jugador se queda sin batería o pierde la conexión.
- **`🔥 Reiniciar Villa`**: devuelve la sala al Lobby manteniendo la configuración de roles elegida.
- **`🔒 Sellar Host`**: cierra la sesión de administrador en ese navegador.

---

## 🐺 Roles disponibles y reglas

Ningún jugador puede votarse ni elegirse a sí mismo (salvo **Cupido** al formar pareja y la **Bruja** al usar su elixir de vida sobre sí misma). Además, durante el ataque nocturno de la manada, **los lobos no pueden elegir matar a otro lobo**.

| Rol | Bando | Habilidad y reglas en la partida |
| --- | :---: | --- |
| **Lobo** 🐺 | Lobos | Conoce a los demás lobos. Cada noche vota junto a la manada a qué habitante devorar (en caso de empate entre lobos, se elige al azar entre los más votados). |
| **Lobo Albino** 🐺❄️ | Solitario | Caza cada noche junto a los lobos normales, pero **solo gana si queda como único superviviente**. En las **noches pares** dispone de una segunda acción opcional para traicionar y matar a un Lobo normal. |
| **Vidente** 🔮 | Pueblo | Cada noche investiga en secreto a un jugador vivo y descubre su **rol exacto**. Todas sus visiones quedan anotadas en su carta durante el resto de la partida. |
| **Bruja** 🧙‍♀️ | Pueblo | Despierta al final de la noche sabiendo a quién han atacado los lobos. Tiene **1 Elixir de Vida** (salva a la víctima de esa noche, incluida ella misma) y **1 Filtro de Muerte** (envenena a cualquier otro jugador vivo) para toda la partida. Puede usar uno, ambos o ninguno en la misma noche. |
| **Cupido** 💘 | Pueblo / Pareja | En la **Noche 1** enamora a dos jugadores (puede incluirse). Ambos ven en su carta quién es su pareja. Si uno muere por cualquier causa, el otro **muere de pena inmediatamente**. |
| **Cazador** 🏹 | Pueblo | Cuando muere en cualquier momento (de noche, votado, envenenado o por pena de amor), la partida se pausa para que dispare su ballesta y elimine a un jugador vivo antes de continuar. |
| **Caballero de la Espada Oxidada** ⚔️ | Pueblo | Si muere **atacado por los lobos** durante la noche, infecta con tétanos al siguiente lobo vivo en el orden de la mesa, el cual muere automáticamente al final de la noche siguiente. |
| **Cabeza de Turco** 🐐 | Pueblo | Si la votación del día termina en **empate**, en lugar de salvarse todos, muere automáticamente el Cabeza de Turco. |
| **El Tonto del Pueblo** 🤡 | Pueblo | Si es el más votado durante el día, **no muere**: su carta queda revelada públicamente para todos y pierde su derecho a votar durante el resto de la partida (sigue pudiendo morir de noche). |
| **Aldeano-Aldeano** 👨‍🌾✨ | Pueblo | Aldeano cuya inocencia es conocida por toda la villa: su rol aparece como **carta pública** desde el primer instante tanto en el Host como en los móviles. |
| **Aldeano** 🧑‍🌾 | Pueblo | Habitante sin poderes nocturnos. Su arma es la deducción, el debate y su voto en la plaza pública. |

---

## 🏆 Condiciones de victoria

La partida concluye automáticamente (`GAME_OVER`) en cuanto se cumple una de estas condiciones (tras resolver muertes en cascada y posibles disparos del Cazador):

1. **Victoria del Pueblo**: no queda ningún lobo vivo (ni Lobos normales ni Lobo Albino).
2. **Victoria de los Lobos**: no queda Lobo Albino vivo y el número de Lobos normales vivos iguala o supera al de habitantes del pueblo vivos.
3. **Victoria del Lobo Albino**: queda como **único jugador con vida** en toda la villa.
4. **Victoria de los Enamorados**: quedan exactamente **2 jugadores vivos** y son la pareja unida por Cupido (incluso si uno era lobo y el otro aldeano).
5. **Empate total**: una muerte encadenada elimina a todos los habitantes restantes y no sobrevive nadie.

---

## 🌐 Jugar por Internet o probar en un solo ordenador

### Jugar a distancia por Internet

1. **Con túnel HTTPS (recomendado, sin abrir puertos en el router)**:
   - Arranca `app.py` normalmente y abre un túnel apuntando al puerto `5000`, por ejemplo con **Cloudflare Tunnel** (`cloudflared tunnel --url http://127.0.0.1:5000`) o **ngrok** (`ngrok http 5000`).
   - Comparte con los jugadores únicamente la URL pública raíz (`https://.../`), nunca `/host`, y usad Discord/Meet/WhatsApp para el debate de voz durante el día.
2. **Con IP pública directa (Port Forwarding)**:
   - Abre el puerto TCP `5000` en el firewall de tu sistema y redirígelo en tu router hacia la IP privada de tu PC (requiere que tu operadora no use CG-NAT). Los jugadores podrán entrar con la URL de **Tierras Lejanas (Internet)** mostrada en el lobby.

### Probar una partida tú solo en el mismo PC

Cada jugador guarda su identificador en `localStorage` para no perder la sesión en el móvil si recarga la página. Por tanto, si quieres simular 4 o más jugadores desde un mismo ordenador, abre `http://127.0.0.1:5000/` en contextos separados (ventana normal, ventana de incógnito, distintos perfiles de Chrome/Edge o distintos navegadores como Firefox/Edge/Chrome).

---

## 📁 Estructura del proyecto

```text
pueblo-duerme/
├── app.py                     # Servidor Flask, máquina de estados, reglas de los 11 roles y API REST
├── host.html                  # Interfaz medieval del Narrador (/host) protegida por clave
├── player.html                # Interfaz móvil del jugador (/) con carta 3D y censo en pergamino claro
├── static/
│   ├── village-banner.jpg     # Ilustración panorámica estilo grabado medieval (noche / alba)
│   ├── medieval-art.js        # Escudos SVG estilo xilografía para los 11 roles y sellos de lacre
│   └── medieval-audio.js      # Motor Web Audio de música medieval y efectos (lobo, campana, cuerno...)
├── .gitignore                 # Exclusiones de caché de Python y entornos virtuales
└── README.md                  # Documentación completa del proyecto
```

---

## 🛠️ Solución de problemas frecuentes

- **Los móviles en el mismo Wi-Fi no cargan la página**: asegúrate de que la red Wi-Fi esté configurada como *Red privada* en Windows y de permitir conexiones entrantes a Python/`uv` en el puerto `5000` en el Firewall de Windows Defender.
- **No suena la música al abrir la página**: por política de los navegadores modernos, el audio web permanece pausado hasta que haces el **primer clic o toque** en cualquier punto de la página; comprueba también que los botones `🎵 ON` y `🔔 ON` estén activos arriba a la derecha.
- **Un jugador cerró la pestaña por error**: basta con que vuelva a abrir la misma dirección en el mismo navegador; recuperará automáticamente su nombre, su rol y el estado actual de la partida.
