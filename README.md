# HoudiniApp

Tu escape social inteligente a un solo toque.

- `movil/`: app en Expo (React Native). Guarda en el teléfono, con SQLite, los perfiles, reglas e historial.
- `servidor/`: API en Python (FastAPI) con base de datos en Supabase.
- `web_anterior/`: primera versión web, solo como referencia.

## Arquitectura

Las dos partes usan las mismas capas. Las de afuera conocen a las de adentro, nunca al revés.

| Capa | Qué contiene | Back (`servidor/app/`) | App (`movil/src/`) |
|---|---|---|---|
| Dominio | Entidades, reglas y contratos. Sin librerías | `dominio/` | `dominio/` |
| Servicios | Qué hace la app, en clases | `servicios/` | `servicios/` |
| Infraestructura | Base de datos, internet, sensores | `infraestructura/` | `infraestructura/` |
| Entrada | Lo que usa la persona o la app | `api/` (rutas, esquemas, errores) | `vistas/`, `estilos/`, `estado/` |
| Contenedor | Arma todas las piezas | `contenedor.py` | `contenedor.ts` |

### Back

    servidor/
      main.py               arranque
      bd/                   esquema y datos de Supabase
      app/
        dominio/            entidades, errores, contratos (puertos)
        servicios/          cuentas, sesiones, respaldos, tienda, cómplices, alertas, asistente
        infraestructura/    conexión, huellas, WebSocket y repositorios/
        api/                rutas/, esquemas, errores, dependencias
      pruebas/

### App

    movil/
      App.tsx               arranque
      src/
        dominio/            modelos, contratos (puertos), reglas puras e ia/
        servicios/          asistente/ (IA), escapes/, gatillos/, llamada/, nube/
        infraestructura/    local/ (SQLite), nube/ (API), dispositivo/ (sensores, audio)
        estado/             navegación, avisos y formulario abierto
        estilos/            tema (colores) y estilos de cada vista
        vistas/             pantallas/, capas/, componentes/, formularios/, ganchos/, navegacion/

### SOLID

- **S, una responsabilidad:** cada clase hace una cosa. `Temporizador` programa, `Narrador` habla, `TiendaPostgres` consulta.
- **O, abierto a crecer:** un escape nuevo es una clase que cumple `Escape` y se registra en el contenedor. `Lanzador` no cambia. Igual con `VALIDADORES` en el back.
- **L, sustitución:** `VocesSqlite`, `PerfilesSqlite` y demás se usan como cualquier `Coleccion`. En las pruebas, los repositorios en memoria reemplazan a los de PostgreSQL.
- **I, contratos pequeños:** `Vibrador`, `Sonidos` o `RegistroEscapes` tienen solo lo necesario.
- **D, depender de contratos:** los servicios reciben contratos en su constructor. Solo el contenedor conoce Expo, SQLite o PostgreSQL.

## Inteligencia artificial: Houdini IA

La persona cuenta su situación y la IA arma el escape: quién llama, qué dice, qué mensajes llegan y un consejo.

1. **IA del teléfono.** Clasificador de texto Naive Bayes multinomial, con suavizado, escrito desde cero en `movil/src/dominio/ia/`. Se entrena al abrir con 112 frases y un léxico de 8 situaciones, muestra su certeza y aprende de los planes que se usan. Funciona gratis, sin internet y sin enviar nada. `npm run ia` la evalúa: 20 de 24 (83%) en frases nuevas, escritas aparte. La validación cruzada da 88%, pero es optimista porque el léxico comparte palabras con las frases.
2. **IA generativa.** Con sesión iniciada, la API pide el plan a Claude (`servidor/app/infraestructura/ia_claude.py`) con salida JSON obligatoria y la valida. La clave vive solo en Render. Hay límite por persona y por día.

Si la nube no responde o no está activada, contesta la IA del teléfono. Ante señales de peligro no se espera a internet y se ofrece marcar al 911.

Para activar la nube agrega `ANTHROPIC_API_KEY` en Render > Environment. `IA_MODELO` es opcional.

## Voces y gatillos

- **Voces del teléfono:** cada voz puede usar una voz distinta del sistema. Por defecto, la más natural que funcione sin internet.
- **Voz con IA:** en Perfiles > Voces > Clonar con IA se graban o eligen audios de una persona, **con su permiso**. Por defecto la API usa **Chatterbox Multilingual**, un modelo abierto y gratis que corre en Hugging Face (`servidor/app/infraestructura/voces_chatterbox.py`). La muestra se guarda en Supabase y el modelo clona la voz en cada frase. Con `ELEVENLABS_API_KEY` en Render se usa ElevenLabs, que es de pago. El audio de cada frase se descarga al teléfono, así la llamada funciona sin internet.
- **Agitar con la app cerrada y teclas de volumen** (solo Android y solo en el APK): módulo nativo en `movil/modules/gatillos-fondo/`. Un servicio en primer plano vigila el acelerómetro. Un servicio de accesibilidad, que la persona activa, detecta bajar, subir y bajar el volumen. La sensibilidad de agitar se elige en Reglas.

Al actualizar, vuelve a ejecutar `servidor/bd/esquema.sql` en Supabase: agrega la tabla `voces_ia` sin tocar los datos.

## API en tu computadora

    cd servidor
    pip install -r requirements.txt
    copy .env.example .env
    python main.py

Pon tu cadena de Supabase en `.env` antes de ejecutar. La base se crea con `bd/esquema.sql` y `bd/datos.sql`.

## App

    cd movil
    npm install
    npx expo start

La app usa la API en https://houdiniapp-api.onrender.com. Se puede cambiar en Configuración.

## Pruebas

    cd servidor
    python -m unittest          (servicios y capas, sin base de datos)
    cd ../movil
    npm run revisar             (tipos y capas)
    npm run ia                  (evalúa la IA del teléfono)

`python -m pruebas.integracion` prueba la API completa. Necesita `pip install -r requirements-dev.txt` y `DATABASE_URL_PRUEBA` con una base PostgreSQL vacía.

## API en Render

New > Blueprint, elige este repositorio y escribe `DATABASE_URL` cuando la pida. Usa `render.yaml`.
