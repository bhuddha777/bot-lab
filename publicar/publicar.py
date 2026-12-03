"""Envia um vídeo pro YouTube como PRIVADO, com miniatura, legenda e textos do envio_NN.md.

Uso: python3 publicar.py <pasta> [--agendar 2026-12-05T18:00:00-03:00] [--teste]
  <pasta> contém: videoNN.mp4, videoNN.srt, miniatura.jpg, envio_NN.md
  --teste   só mostra o que seria enviado (não precisa de credenciais)
  --agendar o vídeo fica privado e o YouTube publica sozinho na data

Credenciais (variáveis de ambiente, nunca no código):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
O vídeo sempre sobe privado: você revisa no Studio e publica.
"""
import argparse
import os
import pathlib
import re
import sys


def ler_envio(md):
    texto = md.read_text()
    secoes = dict(re.findall(r"^## ([^\n(]+?)\s*(?:\([^)]*\))?\n(.*?)(?=^## |\Z)", texto, re.M | re.S))
    titulo = secoes["Título"].strip()
    descricao = secoes["Descrição"].strip()
    tags = [t.strip() for t in secoes["Tags"].split(",") if t.strip()]
    if len(titulo) > 100 or len(descricao) > 5000 or len(", ".join(tags)) > 500:
        sys.exit("título, descrição ou tags acima do limite do YouTube")
    return titulo, descricao, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--agendar")
    ap.add_argument("--teste", action="store_true")
    a = ap.parse_args()
    pasta = pathlib.Path(a.pasta)
    video = next(pasta.glob("video*.mp4"))
    srt = next(pasta.glob("video*.srt"), None)
    thumb = pasta / "miniatura.jpg"
    titulo, descricao, tags = ler_envio(next(pasta.glob("envio_*.md")))

    corpo = {
        "snippet": {"title": titulo, "description": descricao, "tags": tags,
                    "categoryId": "28",  # Ciência e tecnologia
                    "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                   "embeddable": True, "license": "youtube"},
    }
    if a.agendar:
        corpo["status"]["publishAt"] = a.agendar
    print(f"vídeo:     {video.name} ({video.stat().st_size / 1e6:.1f} MB)")
    print(f"título:    {titulo}")
    print(f"tags:      {len(tags)}  descrição: {len(descricao)} caracteres")
    print(f"miniatura: {thumb.name if thumb.exists() else 'NÃO ENCONTRADA'}  legenda: {srt.name if srt else 'nenhuma'}")
    print(f"status:    privado" + (f", publica sozinho em {a.agendar}" if a.agendar else ""))
    if a.teste:
        return

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    cred = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                       client_id=os.environ["YT_CLIENT_ID"],
                       client_secret=os.environ["YT_CLIENT_SECRET"],
                       token_uri="https://oauth2.googleapis.com/token")
    yt = build("youtube", "v3", credentials=cred)

    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(str(video), chunksize=8 << 20, resumable=True))
    resp = None
    while resp is None:
        prog, resp = req.next_chunk()
        if prog:
            print(f"  enviando... {prog.progress():.0%}")
    vid = resp["id"]
    print(f"vídeo enviado: https://studio.youtube.com/video/{vid}/edit")

    if thumb.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
            print("miniatura ok")
        except Exception as e:  # canal sem verificação por telefone não aceita miniatura
            print(f"miniatura falhou (o canal está verificado por telefone?): {e}")
    if srt:
        yt.captions().insert(part="snippet", body={"snippet": {
            "videoId": vid, "language": "pt-BR", "name": "Português", "isDraft": False}},
            media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()
        print("legenda ok")
    real = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    print(f"status no YouTube: {real['privacyStatus']} ({real.get('uploadStatus')})")


if __name__ == "__main__":
    main()
