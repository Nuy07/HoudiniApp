"""Ajustes del servidor. Es el único lugar que lee variables de entorno."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).parents[1]


@dataclass(frozen=True)
class Configuracion:
    url_bd: str
    conexiones: int = 5
    puerto: int = 8000
    clave_ia: str = ""  # sin clave, la app usa solo la IA del teléfono
    modelo_ia: str = "claude-opus-5-5"
    clave_voces: str = ""  # sin clave, la llamada usa las voces del teléfono
    modelo_voces: str = "eleven_multilingual_v2"
    # Sin clave de ElevenLabs se usa un modelo abierto y gratis en Hugging Face.
    espacio_voces: str = "ResembleAI/Chatterbox-Multilingual-TTS"
    token_hf: str = ""  # opcional: una cuenta gratis de Hugging Face da más cuota
    tras_proxy: bool = False  # en Render la dirección real del cliente llega en una cabecera

    @classmethod
    def desde_entorno(cls) -> "Configuracion":
        # En Render la variable ya existe; en tu computadora se lee de servidor/.env.
        load_dotenv(RAIZ / ".env")
        url = os.environ.get("DATABASE_URL", "").strip()
        if not url or "[YOUR" in url:
            raise SystemExit("Falta DATABASE_URL. Copia .env.example como .env y pon tu cadena de Supabase.")
        return cls(url_bd=url, conexiones=int(os.environ.get("BD_CONEXIONES", 5)),
                   clave_ia=os.environ.get("ANTHROPIC_API_KEY", "").strip(),
                   modelo_ia=os.environ.get("IA_MODELO", "").strip() or cls.modelo_ia,
                   clave_voces=os.environ.get("ELEVENLABS_API_KEY", "").strip(),
                   modelo_voces=os.environ.get("VOCES_MODELO", "").strip() or cls.modelo_voces,
                   espacio_voces=os.environ.get("VOCES_ESPACIO", "").strip() or cls.espacio_voces,
                   token_hf=os.environ.get("HF_TOKEN", "").strip(),
                   puerto=int(os.environ.get("PORT", 8000)), tras_proxy=bool(os.environ.get("RENDER")))
