from gtts import gTTS 
text=("Abhilasha Shrestha Bestuu")
tts=gTTS(text=text,lang="en")
tts.save("audio.mp3")
print("Audio saved!")