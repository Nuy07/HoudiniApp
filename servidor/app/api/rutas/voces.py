from typing import Annotated

from fastapi import APIRouter, File, Form, Response, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.dependencias import Voces, Yo
from app.api.esquemas import Frase
from app.dominio.entidades import ArchivoAudio

router = APIRouter(prefix="/voces", tags=["Voces con IA"])
MAX_ID = 2**63


@router.get("")
def listar(yo: Yo, voces: Voces):
    return voces.listar(yo)


@router.post("", status_code=201)
async def clonar(yo: Yo, voces: Voces, nombre: Annotated[str, Form(max_length=100)],
                 consentimiento: Annotated[bool, Form()], archivos: Annotated[list[UploadFile], File()]):
    audios = [ArchivoAudio(a.filename or "audio", await a.read(), a.content_type or "") for a in archivos[:10]]
    return await run_in_threadpool(voces.clonar, yo, nombre, consentimiento, audios)


@router.post("/{id_voz}/hablar")
def hablar(id_voz: int, f: Frase, yo: Yo, voces: Voces):
    audio = voces.hablar(yo, id_voz if 0 < id_voz < MAX_ID else 0, f.texto)
    return Response(audio, media_type="audio/wav" if audio[:4] == b"RIFF" else "audio/mpeg")


@router.delete("/{id_voz}", status_code=204)
def borrar(id_voz: int, yo: Yo, voces: Voces):
    voces.borrar(yo, id_voz if 0 < id_voz < MAX_ID else 0)
