import io
import wave
import edge_tts
import miniaudio
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import StreamingResponse

app = FastAPI()
VOICE = "uk-UA-PolinaNeural"

@app.get("/")
def health_check():
    return {"status": "ok", "voice": VOICE, "format": "wav"}

@app.get("/tts")
async def text_to_speech(
    text: str = Query(..., min_length=1),
    voice: str = Query(VOICE),
    rate: str = Query("+0%")
):
    try:
        communicate = edge_tts.Communicate(text, voice, rate=rate)
        mp3_bytes = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3_bytes.extend(chunk["data"])

        decoded = miniaudio.decode(
            bytes(mp3_bytes),
            output_format=miniaudio.SampleFormat.SIGNED16,
            nchannels=1,
            sample_rate=24000
        )

        wav_stream = io.BytesIO()
        with wave.open(wav_stream, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(decoded.samples.tobytes())

        wav_stream.seek(0)
        return StreamingResponse(wav_stream, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
