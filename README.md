# iberian-club-tapes
From the dance floors of Spain, 1979⁠–⁠2010  8,556 sessions recorded at 1,048 clubs and festivals, from Barraca and Chocolate to Catalan Makina, the tapes of the Basque Country, the Techno of Madrid and Fraga, and the first festivals.


## Cómo funciona este repositorio

La web se genera a partir de los archivos de `fuente/`. Cada cambio que llega a `main` la vuelve a generar y la publica en GitHub Pages.

| Archivo | Qué es |
|---|---|
| `fuente/cintas.json` | Salas, cintas y canales de origen |
| `fuente/template.html` | La página: diseño, textos en español e inglés y código |
| `fuente/logos/` y `fuente/logos.json` | Logotipos de las salas; `logos/fuentes.json` dice de dónde sale cada uno |
| `fuente/mapa.json` | Mapa y localidades, generado por `fuente/mapa/` |
| `fuente/build.py` | Une todo y escribe la web en `fuente/sitio/` |
| `fuente/seo.py` | Da una dirección a cada idioma, discoteca, zona, año y DJ, con títulos, descripciones y mapa del sitio |
| `fuente/pagina.js` | Reproductor y guardadas de esas páginas |
| `fuente/imagenes/` | Icono e imagen que sale al compartir un enlace |
| `fuente/dj.json` | DJ con página publicada, para que no la pierdan. Se completa sola al generar; hay que subirla con los datos nuevos |
| `fuente/rutas.json` | Dirección de cada sala, para que no cambie una vez publicada. Se completa sola al generar; hay que subirla con los datos nuevos |
| `fuente/web.json` | Dirección pública de la web y códigos de verificación de Google y Bing |

Para verla en tu ordenador:

```
pip install -r fuente/requirements.txt
python fuente/build.py
python -m http.server -d fuente/sitio
```

Si se añaden localidades nuevas, antes hay que rehacer el mapa: `cd fuente/mapa && npm install && npm run build`.

## Cambiar de dominio

Escribe la dirección nueva en `url`, dentro de `fuente/web.json`, y ponla también en los ajustes de Pages. Los enlaces de la web son relativos; de ahí salen las direcciones completas que leen los buscadores.

Aquí no hay audio. Solo las cintas de Internet Archive, iVoox y Mixcloud suenan dentro de la web, con el reproductor de cada una; las de YouTube y SoundCloud se abren en su canal original. Los logotipos pertenecen a sus dueños.
