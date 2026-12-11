# FreeLaserCut — © 2026 fringuello79 — GPL-3.0-or-later
"""Archivo español de Lucio: respuestas basadas en las descripciones españolas de la guía."""
import json
import re
from importlib import reload
from pathlib import Path

from freelasercut import i18n
from freelasercut.ui import help_texts

from . import schede_it

LINGUA = "es"
_CATALOGO = json.loads((Path(__file__).resolve().parents[1] / "locale" / "es.json").read_text(encoding="utf-8"))

if i18n.language() == "es":
    HELP = help_texts.HELP
else:
    _idioma_anterior = i18n.language()
    i18n.set_language("es")
    try:
        reload(help_texts)
        HELP = help_texts.HELP
    finally:
        i18n.set_language(_idioma_anterior)
        reload(help_texts)


def _referencias(s):
    entradas = []
    textos = []
    for ref in s.get("refs", []):
        tipo, _, clave = ref.partition(":")
        if tipo in ("H", "A") and clave in HELP:
            entrada = HELP[clave]
            if entrada not in entradas:
                entradas.append(entrada)
        elif tipo == "T":
            texto = _CATALOGO.get(clave, clave)
            if texto != clave:
                textos.append(texto)
    return entradas, textos


_MODELOS_PREGUNTAS = (
    "cómo se usa {0}",
    "cómo puedo utilizar {0}",
    "dónde encuentro {0}",
    "dónde está {0}",
    "para qué sirve {0}",
    "necesito ayuda con {0}",
    "quiero saber cómo usar {0}",
    "explícame {0}",
    "cómo hago {0}",
    "quiero cambiar {0}",
    "ayuda sobre {0}",
    "qué puedo hacer con {0}",
)

SCHEDE = []
for _original in schede_it.SCHEDE:
    _entradas, _textos = _referencias(_original)
    _titulo = next((e[0] for e in _entradas if e[0]), None) or next(
        iter(_textos), "Ayuda de FreeLaserCut"
    )
    _partes = [e[1] for e in _entradas if e[1]]
    _partes.extend(f"En la interfaz: «{t}»." for t in _textos)
    _respuesta = " ".join(_partes) or (
        "Consulta la ayuda contextual y revisa esta opción antes de iniciar el trabajo."
    )
    _nombre = _titulo.rstrip("…:").strip()
    _cantidad = max(5, (len(_original.get("domande", [])) * 3 + 4) // 5)
    _preguntas = [plantilla.format(_nombre) for plantilla in _MODELOS_PREGUNTAS[:_cantidad]]
    _tarjeta = {
        "id": _original["id"],
        "titolo": _titulo,
        "risposta": _respuesta,
        "refs": list(_original.get("refs", [])),
        "domande": _preguntas,
    }
    if _original.get("controlla"):
        _tarjeta["controlla"] = True
    SCHEDE.append(_tarjeta)
del _original, _entradas, _textos, _titulo, _partes, _respuesta, _nombre, _cantidad, _preguntas, _tarjeta

DOMANDE_COMANDI = {}
for _clave in schede_it.DOMANDE_COMANDI:
    _entrada = HELP.get(_clave)
    _nombre = _entrada[0].rstrip("…:").strip() if _entrada else ""
    DOMANDE_COMANDI[_clave] = [
        f"cómo se usa {_nombre}" if _nombre else "cómo se usa este comando",
        f"dónde encuentro {_nombre}" if _nombre else "dónde está esta opción",
        f"para qué sirve {_nombre}" if _nombre else "para qué sirve este comando",
        f"necesito ayuda con {_nombre}" if _nombre else "necesito ayuda con este comando",
    ]
del _clave, _entrada, _nombre

SINONIMI = {
    "grabar": "incidir",
    "grabado": "incidir",
    "grabadora": "laser",
    "cortar": "corte",
    "cortado": "corte",
    "capa": "nivel",
    "capas": "nivel",
    "lamina": "material",
    "foto": "imagen",
    "fotografia": "imagen",
    "fotografias": "imagen",
    "dibujos": "dibujo",
    "maquina": "laser",
    "maquinas": "laser",
    "cabezal": "cabeza",
    "velocidades": "velocidad",
    "potencias": "potencia",
    "parametros": "ajuste",
    "ajustes": "ajuste",
    "configuracion": "ajuste",
    "configuraciones": "ajuste",
    "archivo": "fichero",
    "archivos": "fichero",
    "ordenador": "pc",
    "computadora": "pc",
    "wifi": "wifi",
    "wi": "wifi",
    "fi": "wifi",
    "usb": "usb",
    "gcode": "gcode",
}

PAROLE_VUOTE = [
    "a", "al", "algo", "algunos", "algunas", "ante", "antes", "aquel", "aquella", "aquello", "aquellos",
    "aqui", "asi", "aunque", "bajo", "bien", "cada", "casi", "como", "con", "contra", "cual", "cuando",
    "cuanto", "de", "del", "desde", "donde", "dos", "el", "ella", "ellas", "ello", "ellos", "en", "entre",
    "era", "erais", "eran", "eras", "eres", "es", "esa", "esas", "ese", "eso", "esos", "esta", "estaba",
    "estaban", "estado", "estais", "estamos", "estan", "estar", "estas", "este", "esto", "estos", "estoy",
    "fue", "fueron", "fui", "fuimos", "ha", "habia", "habian", "hace", "hacen", "hacer", "hacia", "han",
    "hasta", "hay", "la", "las", "le", "les", "lo", "los", "mas", "me", "menos", "mi", "mis", "mismo",
    "mucho", "muy", "nada", "ni", "no", "nos", "nosotros", "nuestra", "nuestro", "nuestras", "nuestros",
    "o", "otra", "otras", "otro", "otros", "para", "pero", "poco", "por", "porque", "que", "quien",
    "quienes", "se", "sea", "ser", "si", "sin", "sobre", "solo", "somos", "son", "soy", "su", "sus",
    "tambien", "tanto", "te", "tener", "tengo", "ti", "tiene", "tienen", "todo", "todos", "tu", "tus",
    "un", "una", "uno", "unos", "unas", "usted", "ustedes", "va", "vamos", "van", "y", "ya", "yo",
]

_SUFIJOS = ("amientos", "imientos", "amiento", "imiento", "aciones", "adores", "adoras", "acion", "mente",
            "idades", "idad", "ando", "iendo", "ados", "adas", "idos", "idas", "es", "os", "as", "s")


def radice(palabra):
    for sufijo in _SUFIJOS:
        if len(palabra) > len(sufijo) + 2 and palabra.endswith(sufijo):
            return palabra[:-len(sufijo)]
    return palabra


SPLIT = re.compile(r"\?|;|\. |\bademás\b|\bdespués\b|\btambién\b(?= cómo)| y (?=(?:cómo|poner|después|también|puedo|por qué|dónde))")
SEGUITO = re.compile(
    r"\b(lo mismo|la misma|el mismo|eso|esa|ese|esto|esta|también|en cambio|todavía|aún|y si|y para|y con|"
    r"qué pasa con|y cómo|y dónde)\b|^y\b",
    re.I,
)
SFOGO = re.compile(r"\b(maldita?\w*|mierda|joder|coño|carajo|hostia|diablos|rayos)\b", re.I)

APERTURE = ("", "", "", "Buena pregunta.", "Vamos al grano.", "Veamos qué podemos hacer.")
APERTURE_SFOGO = (
    "Entiendo la frustración; vamos paso a paso.",
    "Respira: revisemos el problema con calma.",
    "Lo anoto. Veamos cómo resolverlo.",
)
APERTURE_NON_SO = (
    "No tengo una respuesta segura y prefiero no inventarla.",
    "No lo sé con certeza; es mejor no adivinar.",
    "Esta pregunta se me escapa. No voy a inventar una respuesta.",
)
APERTURE_FORSE = (
    "No estoy seguro de haber entendido. ¿Quizá buscas una de estas opciones?",
    "Tengo algunas posibilidades. ¿Te refieres a alguna de estas?",
)
MODELLI = ("dónde está {0}", "cómo se usa {0}", "para qué sirve {0}")

FRASI = {
    "Dove: {0}. ": "Dónde: {0}. ",
    " (tasto {0})": " (atajo {0})",
    "barra degli strumenti da disegno → «{0}»": "barra de herramientas de dibujo → «{0}»",
    "strumento «Modifica nodi», tasto destro su un nodo → «{0}»": "herramienta «Editar nodos», clic derecho en un nodo → «{0}»",
    "il laser non è collegato. Scheda Laser → «Collega».": "el láser no está conectado. Pestaña Láser → «Conectar».",
    "le forme stanno su {0}, che ha «Incidi» spento. Rimetti la spunta nella tabella dei Livelli.":
        "las formas están en {0}, donde «Grabar» está desactivado. Actívalo de nuevo en la tabla de capas.",
    "sul piano non c'è niente da incidere.": "no hay nada que grabar en el área de trabajo.",
    "la potenza di {0} è a 0 %. Un laser molto zen, ma così non incide: alza la potenza.":
        "la potencia de {0} está al 0 %. Así el láser no graba: aumenta la potencia.",
    "ci sono forme fuori dal piano: spostale dentro, oppure usa «Solo gli oggetti selezionati».":
        "hay formas fuera del área de trabajo: muévelas dentro o usa «Solo los objetos seleccionados».",
    "Chiudi (Esc)": "Cerrar (Esc)",
    "Scrivi la tua domanda, con parole tue…": "Escribe tu pregunta con tus propias palabras…",
    "Chiedi": "Preguntar",
    "Manda": "Enviar",
    "Sì": "Sí",
    "Lucio è un assistente automatico: risponde dalle schede di FreeLaserCut, non è una persona.":
        "Lucio es un asistente automático: responde a partir de las guías de FreeLaserCut; no es una persona.",
    "Buongiorno. Sono Lucio, testa laser a riposo e assistente di FreeLaserCut.<br>Chiedimi come si fa qualcosa, con parole "
    "tue: se la so te la mostro, se non la so te lo dico.":
        "Hola. Soy Lucio, el cabezal láser en su tiempo libre y el asistente de FreeLaserCut.<br>Pregúntame cómo hacer algo "
        "con tus propias palabras: si lo sé, te lo mostraré; si no, te lo diré.",
    "Allora questa mi manca. Riprova con altre parole, oppure usa «Cerca un comando» (Ctrl+F).":
        "Esa respuesta aún no la tengo. Prueba con otras palabras o usa «Buscar un comando» (Ctrl+F).",
    "Mi spiace, non era quella. Riprova con altre parole, oppure usa «Cerca un comando» (Ctrl+F).":
        "Lo siento, esa no era. Prueba con otras palabras o usa «Buscar un comando» (Ctrl+F).",
    "Prova a dirlo con altre parole, oppure usa «Cerca un comando» (Ctrl+F).":
        "Prueba a expresarlo con otras palabras o usa «Buscar un comando» (Ctrl+F).",
    "Nessuna di queste": "Ninguna de estas opciones",
    "Ti è stata utile?": "¿Te ha resultado útil?",
    "👉 Mostrami": "👉 Muéstramelo",
    "<br><br><i>Lieto di essere stato utile.</i>": "<br><br><i>Encantado de haber sido útil.</i>",
    "<br><br><i>Mentre il laser lavora non apro menu e non svolazzo: te lo mostro appena ha finito.</i>":
        "<br><br><i>Mientras trabaja el láser no abro menús ni vuelo por la pantalla; te lo mostraré cuando termine.</i>",
    "<b>Ho dato un'occhiata io:</b> {0}<br><br><span style='color:gray'>Se non basta:</span> {1}":
        "<b>He echado un vistazo:</b> {0}<br><br><span style='color:gray'>Si no basta:</span> {1}",
    "✉ Manda la domanda a chi sviluppa (anonima)…": "✉ Enviar la pregunta al equipo de desarrollo (anónima)…",
    "Mandare la domanda a chi sviluppa FreeLaserCut?": "¿Enviar la pregunta al equipo de desarrollo de FreeLaserCut?",
    "La domanda parte <b>anonima</b>: nessun nome, nessun indirizzo, nessun file. Serve a insegnare a Lucio le risposte che ancora non sa. Non potremo risponderti di persona.":
        "La pregunta se envía de forma <b>anónima</b>: no se envían nombres, direcciones ni archivos. Ayuda a enseñar a Lucio respuestas que aún no conoce. No podremos responderte personalmente.",
    "Questo è il testo che parte (lo puoi correggere):": "Este es el texto que se enviará (puedes corregirlo):",
    "Insieme partono solo: lingua (italiano), versione {0}, interfaccia {1}":
        "También se envían: idioma (español), versión {0} e interfaz {1}",
    ", le risposte che Lucio aveva proposto ({0})": ", las respuestas que Lucio había propuesto ({0})",
    ", quella che hai scelto ({0})": ", la que has elegido ({0})",
    ".<br>Non scrivere nomi di persone, indirizzi o numeri di telefono.":
        ".<br>No escribas nombres de personas, direcciones ni números de teléfono.",
    "<a href='{0}#lucio'>Informativa sulla privacy</a>": "<a href='{0}#lucio'>Política de privacidad</a>",
    "Non propormelo più": "No volver a sugerirlo",
    "Non mandare": "No enviar",
    "Spedisco…": "Enviando…",
    "Spedita, grazie. Alla prossima versione proverò a saperla.":
        "Enviada, gracias. Intentaré saber la respuesta en la próxima versión.",
    "Non sono riuscito a spedirla ({0}). Nessun dato è partito.":
        "No se pudo enviar ({0}). No se ha enviado ningún dato.",
}
