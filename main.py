import io
import edge_tts
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import StreamingResponse

app = FastAPI()

VOICE = "uk-UA-PolinaNeural"

@app.get("/")
def health_check():
    return {"status": "ok", "voice": VOICE}

@app.get("/tts")
async def text_to_speech(
    text: str = Query(..., min_length=1, description="Текст для озвучення"),
    voice: str = Query(VOICE, description="Голос Edge TTS"),
    rate: str = Query("+0%", description="Швидкість мовлення, наприклад +10% або -10%")
):
    try:
        communicate = edge_tts.Communicate(text, voice, rate=rate)
        audio_stream = io.BytesIO()
        
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_stream.write(chunk["data"])
                
        audio_stream.seek(0)
        return StreamingResponse(audio_stream, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
