import os, sys, time, subprocess, json, queue, webbrowser, urllib.parse
BASE = os.path.dirname(os.path.abspath(__file__))
os.environ["OLLAMA_MODELS"] = os.path.join(BASE, "ollama_models")

import pyttsx3, ollama, sounddevice as sd
from vosk import Model, KaldiRecognizer

ollama_bin = os.path.join(BASE, "ollama", "ollama.exe")
if os.path.exists(ollama_bin):
    subprocess.Popen([ollama_bin, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000)
    time.sleep(2)

tts = pyttsx3.init()
tts.setProperty('rate', 190)

def speak(text):
    print(f"\nДжарвис: {text}")
    try:
        tts.say(text)
        tts.runAndWait()
    except Exception:
        pass

history = [{"role": "system", "content": "Ты — Джарвис, голосовой ИИ-ассистент. Твой создатель — ученик Лев. Отвечай живо, с юмором, 1-2 предложения, строго на русском языке."}]

def ask_ai(prompt):
    history.append({"role": "user", "content": prompt + " (Ответь строго на русском языке, без английских предложений!)"})
    try:
        res = ollama.chat(model="qwen2.5:1.5b", messages=history[-8:])
        ans = res["message"]["content"].strip()
        history.append({"role": "assistant", "content": ans})
        return ans
    except Exception as e:
        return f"Ошибка нейросети: {e}"

def web_search(q):
    import urllib.request, urllib.parse, re, html
    s = chr(47)
    try:
        if "погод" in q.lower():
            city = urllib.parse.quote("Химки" if "химк" in q.lower() else "Москва")
            url = "https:" + s + s + "wttr.in" + s + city + "?format=3&lang=ru"
            req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
            w = urllib.request.urlopen(req, timeout=5).read().decode("utf-8").strip()
            return f"По актуальным данным метеослужбы: {w}"
        rss_url = "https:" + s + s + "lenta.ru" + s + "rss" + s + "news"
        req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
        raw_xml = urllib.request.urlopen(req, timeout=6).read().decode("utf-8", errors="ignore")
        titles = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>|<title>(.*?)</title>", raw_xml)
        clean = [html.unescape(t[0] or t[1]).strip() for t in titles if (t[0] or t[1]) and "Lenta.ru" not in (t[0] or t[1])][:4]
        info = "; ".join(clean)
        return ask_ai(f"Вот 4 свежих заголовка новостей прямо сейчас: {info}. Коротко перескажи их Льву в 2 предложениях на русском без отговорок.")
    except Exception as e:
        return f"Ошибка сети: {e}"

def handle_cmd(cmd):
    c = cmd.lower().strip()
    if not c: return
    if "блокнот" in c: os.system("start notepad"); return speak("Открываю блокнот, Лев.")
    if "калькулятор" in c: os.system("start calc"); return speak("Запускаю калькулятор.")
    if any(w in c for w in ["проводник", "мой компьютер", "папк"]): os.system("start explorer"); return speak("Открываю проводник.")
    if any(w in c for w in ["браузер", "мос ру", "мос.ру", "дневник", "мэш", "меш"]): webbrowser.open("https:" + chr(47) + chr(47) + "school.mos.ru"); return speak("Открываю Мос ру в браузере.")
    if "вк" in c or "видео" in c:
        q = c.replace("джарвис", "").replace("открой", "").replace("видео", "").replace("вк", "").strip()
        webbrowser.open("https://vkvideo.ru" + urllib.parse.quote(q or "глент"))
        return speak(f"Ищу в ВК Видео {q}")
    if any(w in c for w in ["загугли", "новости", "что нового", "в интернете", "поищи", "погод"]):
        return speak(web_search(cmd))
    speak(ask_ai(cmd))

speak("Школьный модуль Джарвис запущен. Создатель Лев на связи.")

has_mic = False
try:
    sd.check_input_settings()
    has_mic = True
except Exception:
    has_mic = False

if has_mic:
    print("\n[Микрофон найден! Говори 'Джарвис...' или нажми Ctrl+C для ввода текстом]")
    try:
        vosk_model = Model(os.path.join(BASE, "model"))
        rec = KaldiRecognizer(vosk_model, 16000)
        q = queue.Queue()
        def cb(indata, frames, time_info, status):
            q.put(bytes(indata))
        with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=cb):
            while True:
                data = q.get()
                if rec.AcceptWaveform(data):
                    txt = json.loads(rec.Result()).get("text", "")
                    if txt:
                        print(f"Ты сказал: {txt}")
                        if "джарвис" in txt or "джервис" in txt:
                            handle_cmd(txt)
    except KeyboardInterrupt:
        print("\n[Переключено на ввод с клавиатуры!]")

print("\n[Режим ввода с клавиатуры активен — пиши любой вопрос или команду!]")
while True:
    try:
        txt = input("\nНапиши команду Джарвису: ")
        handle_cmd(txt)
    except KeyboardInterrupt:
        break

