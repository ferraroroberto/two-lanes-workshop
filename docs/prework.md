# Pre-work / Preparación previa

Do this one week before the workshop, on the laptop you will bring. It takes about 20 minutes. / Hazlo una semana antes del taller, en el portátil que vas a traer. Son unos 20 minutos.

- [Español](#español): [pasos](#pasos), [si una línea falla](#si-una-línea-falla), [proxy](#proxy)
- [English](#english): [steps](#steps), [if a line fails](#if-a-line-fails), [proxy section](#proxy-section)

## Español

**De qué va el taller.** Una petición de cambio siempre deja reglas que nadie escribió. Verás qué reglas descubre un agente que pregunta antes de construir, y cuánto cuesta. En tres ejecuciones grabadas de 75 cambios cada una, el carril que pregunta acertó 42, 39 y 40 de 57 reglas no escritas, y el que no pregunta 30, 29 y 32. Costó el doble de premium requests (150 frente a 75) y entre 158 y 180 minutos de agente, frente a entre 76 y 100. Son tres ejecuciones con un solo modelo ligero, y una petición (la 54) favorece un poco al carril que pregunta. No demuestran que el código desordenado cueste más de mantener ([datos y límites, en inglés](dry-run.md#what-asking-caught-and-what-it-cost)).

Necesitas Windows, [Git](https://git-scm.com/download/win), [Python](https://www.python.org/downloads/windows/) 3.11 o posterior y [VS Code](https://code.visualstudio.com/) con tu cuenta de GitHub Copilot. Instálalo con tiempo.

### Pasos

1. Abre una terminal en una carpeta que no se sincronice con la nube y clona el repositorio:

   ```
   git clone https://github.com/ferraroroberto/two-lanes-workshop
   cd two-lanes-workshop
   ```

2. Ejecuta `.\setup.bat`. Instala el entorno y descarga una vez los paquetes de la app, para que el día del taller nada necesite la red.
3. Ejecuta `.\scripts\open.bat day1`. Crea los dos carriles del Día 1, `day1\A` y `day1\B`, en la carpeta `two-lanes` de tu usuario, cada uno con su propio entorno, y abre dos ventanas de VS Code. Si sale la bienvenida de VS Code, inicia sesión en GitHub Copilot desde ahí. En cada ventana, confía en la carpeta: pulsa **Restricted Mode** en la barra de abajo y luego **Trust**. Si VS Code te pregunta antes, responde que confías en los autores. Hasta entonces el agente está apagado.
4. Ejecuta `.\scripts\selfcheck.bat`. Primero comprueba el portátil solo; después te hace tres preguntas que solo tú puedes contestar. Contesta `sí` únicamente a lo que hayas visto.
5. Abre `selfcheck-result.txt`, en la carpeta del repositorio, copia **todo** su contenido y pégalo en el formulario cuyo enlace tienes en el correo. Envíalo aunque diga `NOT READY`: así sabemos a quién ayudar.

La última línea es `READY` solo si todas las demás dicen `pass` o `confirmed by the person`. `not confirmed` significa que no se ha podido comprobar, y cuenta como pendiente. Puedes repetir `.\scripts\selfcheck.bat` las veces que quieras.

### Si una línea falla

| Línea | Qué hacer |
|---|---|
| `Git and Python 3.11+` | Instala o actualiza Git y Python, abre una terminal nueva y repite. |
| `pip through the proxy` | Sigue la sección [proxy](#proxy). |
| `App packages downloaded` | Repite `.\setup.bat` con red; si falla, sigue la sección [proxy](#proxy). |
| `The app runs locally` | Si el puerto 8765 está ocupado, cierra el programa que lo usa. Si no, copia lo que sale en la terminal y pide ayuda. |
| `VS Code and Copilot Chat` | Instala o actualiza VS Code e inicia sesión en GitHub Copilot. |
| `Lane commits (git hooks)` | Un hook de git o la firma de commits de tu portátil rechaza el commit del taller, y `.\scripts\open.bat` se parará. El mensaje está en la terminal: pide ayuda con él. Si `.\scripts\open.bat` se paró, no deja nada a medias: puedes repetirlo. |
| `Lane B questions (chat.autoReply)` | En VS Code, abre los ajustes de usuario, busca `chat.autoReply` y desactívalo. |
| `Model visible`, `Autopilot allowed` | Puede ser un ajuste de tu portátil. Envía el resultado tal cual y lo vemos antes del taller. |
| `Premium request budget` | Envía el resultado tal cual; en el taller puedes compartir con otra persona. |

### Proxy

En una red con proxy, `pip` suele necesitar ese proxy o un índice de paquetes privado. Se nota en mensajes como `ProxyError`, `ConnectTimeoutError`, `Retrying`, `CERTIFICATE_VERIFY_FAILED` o `No matching distribution found`.

**Dónde está la configuración de pip en Windows:**

| Alcance | Archivo |
|---|---|
| Tu usuario | `%APPDATA%\pip\pip.ini` |
| Todo el equipo | `C:\ProgramData\pip\pip.ini` |
| Solo este entorno | `.venv\pip.ini`, dentro del repositorio |

`py -m pip config debug` lista los archivos que pip lee y dice cuáles existen; `py -m pip config list` muestra los valores en vigor.

**Cómo averiguar el valor correcto:** pregunta a quien administre tu red ("proxy para pip" o "índice privado de paquetes Python"). También ayudan `echo %HTTPS_PROXY%`, `netsh winhttp show proxy`, Configuración → Red e Internet → Proxy, o el `pip config list` de alguien a quien pip le funcione.

**Cómo ponerlo** (cambia las partes en mayúsculas):

```
py -m pip config set global.proxy http://SERVIDOR:PUERTO
```

Si en vez de proxy hay un índice privado:

```
py -m pip config set global.index-url https://SERVIDOR/simple
```

Si el error es de certificado, pide a quien administre tu red su certificado raíz y ponlo con `py -m pip config set global.cert RUTA\certificado.pem`. No desactives la verificación de certificados.

Después repite `.\scripts\selfcheck.bat`. Si `git clone` también falla por el proxy: `git config --global http.proxy http://SERVIDOR:PUERTO`.

Si tu proxy lleva usuario y contraseña, no los pegues en el formulario ni en un correo. `selfcheck-result.txt` no los contiene.

## English

**What the workshop is about.** A change request always leaves rules that nobody wrote down. You will see which of them an agent catches when it asks before it builds, and what that costs. In three recorded runs of 75 changes each, the lane that asks got 42, 39 and 40 of 57 unwritten rules right, and the one that does not got 30, 29 and 32. It cost twice the premium requests (150 against 75) and 158 to 180 minutes of agent time against 76 to 100. That is three runs with one light model, and one request (54) slightly favours the asking lane. They do not show that messy code is harder to maintain ([the numbers and their limits](dry-run.md#what-asking-caught-and-what-it-cost)).

You need Windows, [Git](https://git-scm.com/download/win), [Python](https://www.python.org/downloads/windows/) 3.11 or newer and [VS Code](https://code.visualstudio.com/) with your GitHub Copilot account. Install them early.

### Steps

1. Open a terminal in a folder that is not synced to the cloud and clone the repository:

   ```
   git clone https://github.com/ferraroroberto/two-lanes-workshop
   cd two-lanes-workshop
   ```

2. Run `.\setup.bat`. It installs the environment and downloads the app's packages once, so that nothing on the day needs the network.
3. Run `.\scripts\open.bat day1`. It makes Day 1's two workshop lanes, `day1\A` and `day1\B`, in the `two-lanes` folder of your user folder, each with its own environment, and opens two VS Code windows. If VS Code's welcome page comes up, sign in to GitHub Copilot from there. In each window, trust the folder: press **Restricted Mode** in the bottom bar, then **Trust**. If VS Code asks first, answer that you trust the authors. Until then the agent is off.
4. Run `.\scripts\selfcheck.bat`. It first checks the laptop by itself, then asks three questions only you can answer. Answer `yes` only to what you have seen.
5. Open `selfcheck-result.txt` in the repository folder, copy **all** of it and paste it into the form linked in the email. Send it even when it says `NOT READY`: that is how we know who needs help.

The last line is `READY` only when every other line says `pass` or `confirmed by the person`. `not confirmed` means it could not be checked, and counts as still open. Run `.\scripts\selfcheck.bat` as often as you like.

### If a line fails

| Line | What to do |
|---|---|
| `Git and Python 3.11+` | Install or update Git and Python, open a new terminal and run it again. |
| `pip through the proxy` | Follow the [proxy section](#proxy-section). |
| `App packages downloaded` | Run `.\setup.bat` again with the network; if it fails, follow the [proxy section](#proxy-section). |
| `The app runs locally` | If port 8765 is in use, close the program using it. Otherwise copy what the terminal shows and ask for help. |
| `VS Code and Copilot Chat` | Install or update VS Code and sign in to GitHub Copilot. |
| `Lane commits (git hooks)` | A git hook or commit signing on your laptop rejects the workshop's commit, and `.\scripts\open.bat` will stop. The message is in the terminal: ask for help with it. When `.\scripts\open.bat` stops it leaves nothing half made, so you can run it again. |
| `Lane B questions (chat.autoReply)` | In VS Code, open your user settings, search for `chat.autoReply` and switch it off. |
| `Model visible`, `Autopilot allowed` | It may be a setting on your laptop. Send the result as it is and we sort it out before the day. |
| `Premium request budget` | Send the result as it is; on the day you can pair with someone. |

### Proxy section

On a network with a proxy, `pip` usually needs that proxy or a private package index. The signs are messages such as `ProxyError`, `ConnectTimeoutError`, `Retrying`, `CERTIFICATE_VERIFY_FAILED` or `No matching distribution found`.

**Where pip's configuration lives on Windows:**

| Scope | File |
|---|---|
| Your user | `%APPDATA%\pip\pip.ini` |
| The whole machine | `C:\ProgramData\pip\pip.ini` |
| This environment only | `.venv\pip.ini`, inside the repository |

`py -m pip config debug` lists the files pip reads and says which exist; `py -m pip config list` shows the values in effect.

**How to find the right value:** ask whoever runs your network ("proxy for pip" or "private Python package index"). `echo %HTTPS_PROXY%`, `netsh winhttp show proxy`, Settings → Network & internet → Proxy, or the `pip config list` of someone whose pip works also help.

**How to set it** (replace the upper-case parts):

```
py -m pip config set global.proxy http://HOST:PORT
```

If there is a private index instead of a proxy:

```
py -m pip config set global.index-url https://HOST/simple
```

For a certificate error, ask whoever runs your network for its root certificate and set it with `py -m pip config set global.cert PATH\certificate.pem`. Do not switch certificate verification off.

Then run `.\scripts\selfcheck.bat` again. If `git clone` fails on the proxy too: `git config --global http.proxy http://HOST:PORT`.

If your proxy needs a user name and password, do not paste them into the form or an email. `selfcheck-result.txt` does not contain them.
