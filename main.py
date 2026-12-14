import io
import static_ffmpeg
static_ffmpeg.add_paths()

import edge_tts
from pydub import AudioSegment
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
        mp3_stream = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3_stream.write(chunk["data"])
        mp3_stream.seek(0)

        audio = AudioSegment.from_file(mp3_stream, format="mp3")
        audio = audio.set_frame_rate(24000).set_channels(1).set_sample_width(2)
        wav_stream = io.BytesIO()
        audio.export(wav_stream, format="wav")
        wav_stream.seek(0)

        return StreamingResponse(wav_stream, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
