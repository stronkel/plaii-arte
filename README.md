# Arte de consolas y juegos para Plaii

Imágenes que [Plaii](https://stronkel.github.io/plaii-versiones) descarga al usarse, igual que las carátulas de libretro-thumbnails. Plaii no lleva nada de esto dentro: cada equipo lo baja a su caché. Con esto no hacen falta claves de iiDB ni de SteamGridDB; lo que no esté aquí se busca en libretro.

## Estructura

```
sistemas/<consola>.png        icono de la consola (collage + logo), 1024×1024
heroes/<consola>.jpg          fondo ancho (collage), 1920×1080 (.png también vale)
logos/<consola>.svg           logo de la consola en vectorial
marcos/<consola>.png          marco sobre los iconos de juego, 1024×1024, con transparencia

juegos/<consola>/cajas/<Juego>.png    carátula (caja)
juegos/<consola>/iconos/<Juego>.png   icono cuadrado del juego (sirve también de foto de perfil)
juegos/<consola>/logos/<Juego>.png    logo del juego, fondo transparente
juegos/<consola>/banners/<Juego>.jpg  fondo ancho del juego (16:9)
juegos/<consola>/sonidos/<Juego>.ogg  clip de audio del juego (soundbite de iiDB, hasta 15 s, Ogg Vorbis)
juegos/todas/cajas|iconos|logos|banners|sonidos/   lo mismo sin separar por consola (se busca por nombre)

colecciones/colecciones.json         sagas: qué juegos van juntos (de las colecciones de iiDB)
colecciones/<slug>.png               portada de la carpeta de cada saga

indice.json, juegos/<consola>/lista.json    huellas; las rehace la acción «Índice», no tocar a mano
```

`<consola>` es el identificador de Plaii en minúsculas: `gba`, `snes`, `ps2`, `switch`, `3ds`, `dc`, `md`, `n64`… (lista en `herramientas/indice.py`). Las imágenes de juego pueden ser `.png` o `.jpg`.

Cada plataforma de iiDB tiene su carpeta, también las que Plaii aún no emula (`ps4`, `ps5`, `psvita`, `xbox`, `xbox360`, `xboxone`, `xboxseries`, `switch2`, `android`, `ios`, `mac`, `amiga`, `c64`…; la tabla completa está en `preparar-plaii-arte.ps1`). **`pc`** reúne todos los juegos de PC: Plaii debe buscar ahí para Steam, Epic, GOG y Windows. `todas` queda solo para juegos sin ninguna plataforma en iiDB.

Si un juego está en la carpeta de su consola y en `todas`, manda el de su consola. En `todas` dos juegos de consolas distintas con el mismo nombre (Tetris de Game Boy y de NES) comparten imagen; para separarlos, pon el de una consola en su carpeta.

## Colecciones (sagas)

`colecciones/colecciones.json` lo genera `descargar-colecciones-juegos.ps1` con la API de iiDB y lo copia `preparar-plaii-arte.ps1 -Solo colecciones`:

```json
{ "version": 1, "colecciones": [
  { "id": 1, "nombre": "Sonic", "slug": "sonic", "icono": "sonic.png",
    "juegos": [ { "id": 39788, "titulo": "Sonic Jam", "anio": 1997, "consolas": ["saturn"] } ] } ] }
```

`id` es el del juego en iiDB; `consolas` usa los identificadores de Plaii (`pc` = cualquier juego de PC: Steam, Epic, GOG, Windows) y puede ir vacío si el juego no sale en ninguna consola de Plaii. Plaii empareja por id de iiDB si lo conoce y, si no, por título normalizado (como el arte) y consola.

## Cómo se llaman los juegos

Lo ideal es el nombre **No-Intro / Redump**, el mismo que usa libretro y el que suelen tener las ROMs:

```
juegos/gba/cajas/Metroid Fusion (Europe) (En,Fr,De,Es,It).png
juegos/snes/cajas/Super Metroid (Japan, USA) (En,Ja).png
```

Plaii prueba primero el nombre exacto del archivo del juego. Si no está, compara sin paréntesis, mayúsculas ni signos, así que `Metroid Fusion.png` también vale para cualquier región. Si hay varias regiones del mismo juego, elige la preferida del usuario (Europa por defecto). Los caracteres `& * / : < > ? \ | "` van como `_`, igual que en libretro.

## Prioridad en Plaii

- **Consolas:** lo del usuario en su biblioteca (`temas/…`) → paquete completo (versiones privadas) → **este repositorio** → marcos incluidos en la versión pública.
- **Juegos:** lo elegido a mano en Plaii → **este repositorio** → libretro → iiDB / SteamGridDB (solo si alguien puso su clave).
- **Icono del juego:** si aquí hay icono, se usa tal cual (estilo «automático» e «icono»); si no, la caja recortada.

Se puede apagar en Ajustes → Pantalla → «Iconos y fondos de consola del repositorio de arte de Plaii».

## Añadir o cambiar imágenes

1. Súbelas a su carpeta: desde la web de GitHub (arrastrar y «Commit changes»; hasta 100 archivos y 25 MB por archivo en cada tanda) o con git / GitHub Desktop (sin límite de archivos, 100 MB por archivo).
2. La acción «Índice» comprueba los nombres y rehace los índices en un minuto. Si algo está mal nombrado, la acción falla y su registro dice qué archivo es.
3. Plaii lo ve la próxima vez que arranca: baja el arte de consola y las listas; las imágenes de cada juego, cuando hacen falta. Lo cambiado se vuelve a bajar y lo borrado de aquí deja de usarse.

Revisar antes de subir: `python herramientas/indice.py --comprobar`.

## Aviso

Los logos de consola son dibujos propios que recuerdan a los originales; no son los oficiales. Las marcas, los juegos y sus carátulas son de sus dueños. Si eres titular de algún derecho y quieres que se retire una imagen, abre una incidencia en este repositorio y se quitará.
