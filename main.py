import requests
import json
import os
import threading

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window

Window.clearcolor = (0.05, 0.05, 0.08, 1)

API_KEY = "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"
MEMORY_FILE = "memory.json"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# =========================
# MEMORIA SEGURA
# =========================

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_memory(mem):
    # 🔥 evita que crezca infinito (IMPORTANTE EN ANDROID)
    mem = mem[-30:]
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem, f, indent=2, ensure_ascii=False)

def add(mem, role, content):
    mem.append({"role": role, "content": content})
    return mem

# =========================
# IA
# =========================

def ask_jarvis(msg, memory):

    context = memory[-12:]

    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {
                "role": "system",
                "content": """
Eres JARVIS, asistente futurista tipo Iron Man.

Reglas:
- Respuestas cortas
- Precisas
- Inteligentes
"""
            },
            *context,
            {"role": "user", "content": msg}
        ]
    }

    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=20
        )

        return r.json()["choices"][0]["message"]["content"]

    except:
        return "Error: sin conexión con IA"

# =========================
# UI
# =========================

class Jarvis(BoxLayout):

    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)

        self.memory = load_memory()

        # 🔵 estado
        self.status = Label(
            text="🟢 JARVIS ONLINE",
            size_hint=(1, 0.05),
            color=(0, 1, 0, 1)
        )
        self.add_widget(self.status)

        # chat
        self.scroll = ScrollView(size_hint=(1, 0.7))

        self.chat_label = Label(
            text="🤖 JARVIS LISTO\n",
            size_hint_y=None,
            markup=True,
            valign="top"
        )
        self.chat_label.bind(texture_size=self.update_height)

        self.scroll.add_widget(self.chat_label)
        self.add_widget(self.scroll)

        # input
        self.input = TextInput(
            size_hint=(1, 0.1),
            multiline=False,
            hint_text="Escribe a JARVIS..."
        )
        self.add_widget(self.input)

        # botones
        btn_box = BoxLayout(size_hint=(1, 0.15))

        send_btn = Button(text="ENVIAR", background_color=(0.1, 0.6, 1, 1))
        send_btn.bind(on_press=self.send)

        clear_btn = Button(text="LIMPIAR", background_color=(1, 0.3, 0.3, 1))
        clear_btn.bind(on_press=self.clear_chat)

        btn_box.add_widget(send_btn)
        btn_box.add_widget(clear_btn)

        self.add_widget(btn_box)

    # =========================
    # UI HELPERS
    # =========================

    def update_height(self, *args):
        self.chat_label.height = self.chat_label.texture_size[1]

    def add_text(self, role, text):

        if role == "user":
            self.chat_label.text += f"[color=00ffcc]🧑 TÚ:[/color] {text}\n"
        else:
            self.chat_label.text += f"[color=00aaff]🤖 JARVIS:[/color] {text}\n"

        self.scroll.scroll_y = 0

    # =========================
    # FUNCIONES
    # =========================

    def clear_chat(self, instance):
        self.chat_label.text = "🤖 JARVIS LIMPIO\n"

    def send(self, instance):

        msg = self.input.text
        self.input.text = ""

        if not msg:
            return

        self.add_text("user", msg)
        self.memory = add(self.memory, "user", msg)

        self.status.text = "🟡 JARVIS THINKING..."

        threading.Thread(target=self.process, args=(msg,)).start()

    def process(self, msg):

        response = ask_jarvis(msg, self.memory)

        self.add_text("assistant", response)

        self.memory = add(self.memory, "assistant", response)
        save_memory(self.memory)

        self.status.text = "🟢 JARVIS ONLINE"

# =========================
# APP
# =========================

class JarvisApp(App):
    def build(self):
        return Jarvis()

JarvisApp().run()
