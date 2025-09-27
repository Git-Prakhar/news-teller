from kokoro import KPipeline
import soundfile as sf
import numpy as np
from pathlib import Path
from datetime import datetime

# Gtts
from gtts import gTTS

pipeline = KPipeline(lang_code="a")

def tts_generation(llm_response, voice_model, voice="af_heart", language="en", audio_output_path=None):
    try:
        language = 'en' if language == 'easy en' else language
        if voice_model == "kokoro":
            generator = pipeline(llm_response, voice=voice)
            combined_audio = []
            for i, (gs, ps, audio) in enumerate(generator):
                print(i, gs, ps)
                combined_audio.append(audio)
            full_audio = np.concatenate(combined_audio)

            if audio_output_path == None:
                # date_year : "Aug_29_2023" format
                date_year = datetime.now().strftime("%b_%d_%Y")
                audio_output_path = Path(__file__).parent.parent / "audio_files" / f"TTS_{date_year}.wav"
            sf.write(audio_output_path, full_audio, 24000)
            return full_audio, audio_output_path
        elif voice_model == "gtts":
            tts = gTTS(text=llm_response, lang=language)
            if audio_output_path == None:
                # date_year : "Aug_29_2023" format
                date_year = datetime.now().strftime("%b_%d_%Y")
                audio_output_path = Path(__file__).parent.parent / "audio_files" / f"TTS_{date_year}.mp3"
            tts.save(audio_output_path)
            return None, audio_output_path
        else:
            raise ValueError(f"Unsupported voice model: {voice_model}. Please select either 'kokoro' or 'gtts'.")    
    except Exception as e:
        print(f"Error in TTS generation: {e}")
        raise e