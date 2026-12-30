# Día 1 / Day 1

## Español

Hoy construyes la biblioteca de herramientas desde el principio, en los dos carriles a la vez.

- `A/` es el carril A: un chat largo en Autopilot, con la petición pegada tal cual.
- `B/` es el carril B: un chat nuevo en cada paso, y el peldaño del paso antes de pegar.

Abre el chat **dentro** de cada carpeta, en su propia ventana de VS Code, y no lo apuntes a otras carpetas del disco. Cada carril tiene su propio `.venv`.

Desde la carpeta del repositorio clonado:

| Orden | Qué hace |
|---|---|
| `.\scripts\rung.bat N` | Copia el peldaño del paso N en el carril B |
| `.\scripts\judge.bat N` | Puntúa los dos carriles en el paso N (pide la contraseña de la diapositiva una vez) |
| `.\scripts\rescue.bat N` | Pone el carril B al principio del paso N, guardando lo que había en un commit |
| `.\scripts\open.bat day1` | Vuelve a abrir las dos ventanas |

## English

Today you build the tool library from the start, in both workshop lanes at once.

- `A/` is lane A: one long chat on Autopilot, with the request pasted as it is.
- `B/` is lane B: a new chat at every step, and the step's rung before you paste.

Open the chat **inside** each folder, in its own VS Code window, and do not point it at other folders on the disk. Each lane has its own `.venv`.

From the cloned repository's folder:

| Command | What it does |
|---|---|
| `.\scripts\rung.bat N` | Copies step N's rung into lane B |
| `.\scripts\judge.bat N` | Scores both lanes at step N (asks for the slide's password once) |
| `.\scripts\rescue.bat N` | Puts lane B at the start of step N, keeping what was there in a commit |
| `.\scripts\open.bat day1` | Opens the two windows again |
