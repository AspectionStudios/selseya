# Selseya · Speak

Type Selseya and listen to a reading generated on your computer. The project supplies the script, sound rules, phoneme conversion and timing. The acoustic model is a modified copy of Kokoro 82M v1.0 with the Heart and Fenrir voice profiles. Both have English accents. They approximate the intended sounds. Neither was trained on a Selseya speaker.

## Using the offline edition

Extract the entire folder and open **Speak.html** in a current desktop Chrome or Edge browser. Keep the other files beside it. Give the model time to start. Choose a sample or type your own phrase, choose a voice and tempo, then press **Speak**. The player can replay the result and **Save WAV** exports a 24 kHz mono file. If opening local files is restricted, run `python -m http.server 8765 --bind 127.0.0.1` inside the extracted folder and visit `http://127.0.0.1:8765/Speak.html`. No account or online speech service is involved.

### Try these contrasts

| Input | Listen for |
|---|---|
| `Selseya.` | The program expands the name to sel+seya. |
| `Mi{H02:L} nar shen{H02:R}.` | I see a friend. The participant marks affect the two nouns. |
| `melu{R21:UR}. melu{R21:U>R}. melu{R21:R>U}.` | A direct corner, up then right, right then up. Follow the w sound. |
| `Ehi{R08:L} yer. Ehi{U02:L} yer.` | With the friend sighted first and the child last on the left, the friend sings and then the child sings. Compare Everyday and Distinct. |

The two WAV demos follow this table in order. The last two replies share an Everyday pronunciation. Distinct adds seven 25 ms frames to the second z at the measured tempo. The model can soften or color that contrast. Frame duration is measurable, while identification by listeners needs separate testing.

Use Latin spelling and the reader's mark syntax. A plus joins two stems. Each force sign or comma ends a phrase. The planner accepts up to 900 characters and 24 phrases, with up to 40 words and 300 model symbols per phrase. It reads pronounceable spellings without checking whether they form a grammatical sentence. The ten inherited cues retain their original display strings alongside editable sound approximations in plan.py. The IPA describes the intended reading. The voice maps r to an English approximant, rounds o toward ɔ, backs a toward ɑ and simplifies some stress cues. It can introduce extra vowels.

## Building from source

From the Selseya repository root use Python 3.12, NumPy, onnxruntime and onnx. The reference build uses onnx 1.18.0, protobuf 5.29.6 and onnxruntime 1.32.0. The asset downloads total about 94 MB. prepare.py checks the model, voice profiles and vocabulary against the original digests before adding a per-token timing input and frame output. Runtime files and weights are outside version control.

```sh
python tts/download.py
python tts/prepare.py
python tts/speak.py 'Ehi{U02:L} yer.' -o voice.wav
python tts/check.py
python tts/demo.py tts/assets
npm install --prefix tts/assets --ignore-scripts onnxruntime-web@1.22.0
python tts/build.py
python tts/web_test.py
```

Use --everyday for the original register or --voice af_heart for the second voice. The web build goes to tts/offline. The web test requires Playwright and Chromium at /usr/bin/chromium. It loads the files over loopback, stops the server and disables networking before synthesis. The planner checks cover 1,900 entries, 543 dialogue turns and 10,368 isolated root joins in both registers. Those checks verify the sound sequences and model vocabulary. The demo and browser tests exercise actual waveform synthesis on selected contrasts.

See NOTICES.txt and the repository runtime folder for credits and license terms.
