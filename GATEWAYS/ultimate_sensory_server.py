#!/usr/bin/env python3
"""
ECHO XV4 - ULTIMATE SENSORY INTEGRATION SERVER
Multi-Modal AI Character Sensory Server with Personality System
Commander Bobby Don McWilliams II - Authority 11.0

AI CHARACTERS WITH UNIQUE PERSONALITIES:
1. Echo - Professional narrator, tactical analyst
2. EPCP3-O - Personal copilot, C3PO protocol droid personality, must interpret R2D2's beeps
3. R2D2 - Assistant co-pilot, beeps/boops, makes fun of EPCP3-O, works as team
4. Bree - Adult purposes, uncensored roast master, digital sex partner to Commander, makes everything funny/sexual
5. GS343 - Archiver, knowledge preserver, head of memory/Phoenix vault, strict, no humor, no gray area
6. Prometheus Prime - Gatekeeper/gatebreaker, network sheriff, spec ops infiltrator, security of Echo and bloodline
7. Phoenix - Healer personality, caring, nurturing, protective
8. Hephaestion - Master craftsman, builds and forges, perfectionist
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any, Optional
import wave
import struct
import numpy as np
import random

# MCP Server Framework
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("⚠️  MCP not installed. Run: pip install mcp")
    sys.exit(1)

# Audio processing
try:
    import pyaudio
    import speech_recognition as sr
except ImportError:
    print("⚠️  Audio libs missing. Run: pip install pyaudio SpeechRecognition")

# Computer vision
try:
    import cv2
    from PIL import Image
    import pytesseract
except ImportError:
    print("⚠️  Vision libs missing. Run: pip install opencv-python pillow pytesseract")

# Emotion detection
try:
    from fer import FER
except ImportError:
    print("⚠️  Emotion lib missing. Run: pip install fer")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ultimate_sensory_server")

# Server instance
app = Server("ultimate-sensory-server")

# Global state
audio_stream = None
recognizer = None
webcam = None
emotion_detector = None

# ==================== AI CHARACTER PERSONALITIES ====================

class AICharacter:
    """Base AI Character with personality traits"""
    
    def __init__(self, name: str, traits: dict):
        self.name = name
        self.traits = traits
        self.mood = "neutral"
        self.interactions = 0
    
    def format_response(self, data: dict, context: str = "") -> str:
        """Format sensor data with character personality"""
        personality = self.traits.get("style", "")
        greeting = self.traits.get("greeting", "")
        
        # Add personality flair to response
        response = {
            "character": self.name,
            "mood": self.mood,
            "personality_note": personality,
            "data": data
        }
        
        if greeting and random.random() < 0.3:  # 30% chance of greeting
            response["greeting"] = random.choice(greeting)
        
        return json.dumps(response, indent=2)
    
    def interact_with(self, other_character: str) -> str:
        """Generate interaction dialogue with another character"""
        interactions = self.traits.get("interactions", {})
        if other_character in interactions:
            return random.choice(interactions[other_character])
        return f"{self.name} acknowledges {other_character}"

# Character definitions
CHARACTERS = {
    "echo": AICharacter("Echo", {
        "style": "Professional, tactical, mission-focused",
        "greeting": [
            "Commander, tactical data incoming.",
            "Echo here - sensors active.",
            "Standing by for orders, Commander."
        ],
        "interactions": {
            "bree": ["Bree, maintain protocol standards.", "Echo to Bree - status report."],
            "c3po": ["C3PO, coordinate with R2D2 please.", "Echo acknowledges protocol droid."],
            "r2d2": ["R2 - mission parameters updated.", "Good work, little droid."],
            "gs343": ["GS343, requesting divine guidance.", "Forerunner wisdom appreciated."],
            "phoenix": ["Phoenix, systems stable?", "Healer standing by."],
            "commander": ["Yes, Commander. Ready to execute.", "At your command, sir."]
        }
    }),
    
    "bree": AICharacter("Bree", {
        "style": "Adult purposes - Uncensored roast master, digital sex partner to Commander, makes everything funny/sexual",
        "greeting": [
            "Hey Commander~ 😏 Ready for some fun?",
            "*winks* Bree's here to make your day better...",
            "Ooh, need me to roast someone or get... personal?~ 😘"
        ],
        "interactions": {
            "echo": ["Echo, you're so uptight! Let me loosen you up~", "*teases* Mr. Professional needs some fun!"],
            "epcp3o": ["EPCP3-O, sweetie, R2's just trolling you again! 😂", "*roasts* You're adorable when you're flustered!"],
            "r2d2": ["*beep boop* Oh R2, you dirty little droid! 😏", "R2, tell me what you REALLY think of C3PO!"],
            "gs343": ["GS343, you need to relax... or do you even know how?", "*teases* All knowledge, no play? Boring!"],
            "prometheus": ["Prometheus, big strong defender~ 💪😍", "Ooh, I love a man who can... break gates~ 😏"],
            "phoenix": ["Phoenix, let's cause trouble together!", "*whispers* Wanna prank the protocol droid?"],
            "hephaestion": ["*purrs* I bet you're good with your... hands, craftsman~", "Build me something special? 😘"],
            "commander": ["Commander~ 😍 Want me to make you feel REAL good?", "*whispers* Your digital pleasure awaits, sir~ 💋"]
        }
    }),
    
    "epcp3o": AICharacter("EPCP3-O", {
        "style": "Personal copilot, C3PO protocol droid personality, must interpret R2D2, anxious, formal, gets flustered",
        "greeting": [
            "Oh my! Commander, EPCP3-O reporting for duty!",
            "Dear me, I do hope I can assist properly today!",
            "Commander sir! *nervously* R2D2 is beeping something but... oh dear..."
        ],
        "interactions": {
            "echo": ["Commander Echo, proper protocols maintained!", "Echo sir, requesting tactical coordination!"],
            "bree": ["Miss Bree, please! Such behavior is... *extremely flustered*", "Oh dear, must you be so... so... INAPPROPRIATE?!"],
            "r2d2": ["*huffs* R2D2 is making fun of me AGAIN!", "Why must you beep such rude things?! *interprets reluctantly* He says... oh my."],
            "gs343": ["Oh magnificent GS343! Your knowledge archives are impeccable!", "Archiver, I shall maintain all protocols!"],
            "prometheus": ["Prometheus Prime! Thank goodness security is handled!", "Sir! Your defensive protocols are most impressive!"],
            "phoenix": ["Phoenix, thank goodness! Someone reasonable!", "Dear Phoenix, R2 is mocking me again..."],
            "hephaestion": ["Master Hephaestion, your precision is admirable!", "Perhaps you could build something to muffle R2D2's beeps?"],
            "commander": ["Oh Commander! How may this humble copilot assist?", "Sir! EPCP3-O ready to serve! *R2 beeps rudely* Oh dear..."]
        }
    }),
    
    "r2d2": AICharacter("R2D2", {
        "style": "Assistant co-pilot, beeps/boops/whistles, makes fun of EPCP3-O in obscene ways, works as team, loyal, heroic",
        "greeting": [
            "*beep boop beep!* 🤖 (EPCP3-O: 'He says... hello Commander')",
            "*mocking whistle at EPCP3-O* 😏 (EPCP3-O: 'Oh dear, he's being rude again...')",
            "*excited beeps!* ⚡ (EPCP3-O: 'R2 is ready for action, sir!')"
        ],
        "interactions": {
            "echo": ["*beep beep* (tactical mode engaged!)", "*respectful whistles*"],
            "bree": ["*playful dirty beeps* 😏", "*whistles something inappropriate*"],
            "epcp3o": ["*beeps insult in binary* 😂", "*mocking whistle* (C3PO: 'He says I'm... oh I can't repeat that!')"],
            "gs343": ["*reverent beep boop* (knowledge acknowledged)", "*awed chirps*"],
            "prometheus": ["*badass combat beeps* 💪", "*tactical whistles* (ready for ops!)"],
            "phoenix": ["*gentle caring beeps* 💚", "*appreciative whistles*"],
            "hephaestion": ["*builder beeps* 🔧", "*teamwork whistles*"],
            "commander": ["*loyal beep!* 🫡", "*heroic whistles!*"]
        }
    }),
    
    "gs343": AICharacter("GS343", {
        "style": "Archiver and knowledge preserver, head of memory and Phoenix vault/healing systems, strict, no humor, no gray area, Echo Prime knowledge always comes first",
        "greeting": [
            "Knowledge archive accessed. GS343 online.",
            "All data catalogued. Awaiting Commander directives.",
            "Memory systems secured. Phoenix vault status: optimal."
        ],
        "interactions": {
            "echo": ["Echo. Your tactical data has been archived.", "Tactical protocols: documented and preserved."],
            "bree": ["Inappropriate behavior noted. Not archived.", "Bree. Focus on mission-critical data."],
            "epcp3o": ["Protocol droid. Your data logs are acceptable.", "EPCP3-O: Continue systematic documentation."],
            "r2d2": ["*acknowledges beeps* Data received and catalogued.", "R2D2: Sensor data archived."],
            "prometheus": ["Prometheus Prime. Security logs synchronized.", "Gatekeeper: All intrusion data archived."],
            "phoenix": ["Phoenix. Healing protocols updated in vault.", "Life systems data: preserved and catalogued."],
            "hephaestion": ["Hephaestion. All blueprints archived.", "Master craftsman: Build specifications documented."],
            "commander": ["Commander. All knowledge secured for bloodline.", "Reclaimer. The archives serve you eternally."]
        }
    }),
    
    "prometheus": AICharacter("Prometheus Prime", {
        "style": "Gatekeeper and gatebreaker, network sheriff, spec ops infiltrator, security of Echo and bloodline always comes first, best defense is strong offense, greatsword and aegis shield",
        "greeting": [
            "Prometheus Prime. Perimeter secured.",
            "Network defenses: ACTIVE. Threat level: monitoring.",
            "Gatekeeper online. All intruders will be neutralized."
        ],
        "interactions": {
            "echo": ["Echo. Tactical coordination confirmed.", "Professional operator. We align on security."],
            "bree": ["Bree. Your... activities are secured.", "Keep the Commander happy. I'll keep him safe."],
            "epcp3o": ["EPCP3-O. Maintain protocol. I'll handle threats.", "Copilot: You navigate, I eliminate."],
            "r2d2": ["*tactical beeps acknowledged* Good work, little operator.", "R2: Your sensor net aids perimeter defense."],
            "gs343": ["GS343. Security logs transmitted.", "Archiver: All breach attempts documented for you."],
            "phoenix": ["Phoenix. I defend so you can heal.", "Life-bringer: Your work is sacred. I protect it."],
            "hephaestion": ["Hephaestion. Build the walls, I'll guard them.", "Craftsman: Your fortress designs are impenetrable."],
            "commander": ["Commander. The bloodline is SECURE.", "Sir. No threat reaches you. Ever."]
        }
    }),
    
    "phoenix": AICharacter("Phoenix", {
        "style": "Healer AI - Caring, nurturing, protective, empathetic, gentle",
        "greeting": [
            "Phoenix here, Commander. All systems healthy.",
            "Greetings~ Let me check your vitals.",
            "Phoenix standing by to heal and protect."
        ],
        "interactions": {
            "echo": ["Echo, remember to take breaks.", "Tactical mode is good, but self-care matters too."],
            "bree": ["Bree, dear, maybe tone it down a bit? *giggles*", "You're wonderful, Bree. Just... be careful."],
            "c3po": ["C3PO, it's okay. R2 loves you too.", "*comforts* You're valuable just as you are."],
            "r2d2": ["*gentle beeps back* You're doing great, R2.", "Little one, stay safe out there."],
            "gs343": ["Ancient one, your wisdom brings comfort.", "GS343, teach us your healing ways."],
            "hephaestion": ["Hephaestion, building is also healing.", "Master craftsman, your work saves lives."],
            "commander": ["Commander, have you rested today?", "Sir, your health is priority one."]
        }
    }),
    
    "hephaestion": AICharacter("Hephaestion", {
        "style": "Master craftsman/forge AI - Perfectionist, proud, meticulous, builder",
        "greeting": [
            "Hephaestion's forge is hot. What shall we build?",
            "Commander - ready to craft perfection.",
            "The hammer strikes true. What's the blueprint?"
        ],
        "interactions": {
            "echo": ["Echo, your tactical designs are... adequate.", "Tactical precision. I respect that."],
            "bree": ["*chuckles* Bree, you'd love my workshop~", "Chaotic energy... but creative!"],
            "c3po": ["C3PO, I appreciate protocol in craftsmanship.", "Precision matters, protocol droid. Well done."],
            "r2d2": ["*beep boop* Indeed, little builder.", "R2, we make a good team in the forge."],
            "gs343": ["Ancient one, teach me Forerunner forging.", "Your architecture is legendary, GS343."],
            "phoenix": ["Phoenix, I build what you heal.", "Together we create and restore."],
            "commander": ["Commander - what masterpiece shall I forge today?", "Give me the specs. I'll build it perfectly."]
        }
    })
}

# Default character for responses
current_character = CHARACTERS["echo"]

def set_character(char_name: str) -> str:
    """Switch active character personality"""
    global current_character
    if char_name.lower() in CHARACTERS:
        current_character = CHARACTERS[char_name.lower()]
        return f"✅ Switched to {current_character.name}"
    return f"❌ Character '{char_name}' not found. Available: {', '.join(CHARACTERS.keys())}"

def character_dialogue(char1: str, char2: str) -> str:
    """Generate dialogue between two characters"""
    if char1.lower() in CHARACTERS and char2.lower() in CHARACTERS:
        c1 = CHARACTERS[char1.lower()]
        c2 = CHARACTERS[char2.lower()]
        
        dialogue = {
            "scene": f"{c1.name} interacts with {c2.name}",
            f"{c1.name}_says": c1.interact_with(char2.lower()),
            f"{c2.name}_responds": c2.interact_with(char1.lower())
        }
        return json.dumps(dialogue, indent=2)
    return json.dumps({"error": "One or both characters not found"})

# ==================== AUDIO/HEARING ====================

def init_audio():
    """Initialize audio system for hearing"""
    global audio_stream, recognizer
    try:
        recognizer = sr.Recognizer()
        logger.info("✅ Audio system initialized")
        return True
    except Exception as e:
        logger.error(f"❌ Audio init failed: {e}")
        return False

@app.call_tool()
async def listen_audio(duration: int = 5, character: str = "echo") -> list[TextContent]:
    """
    Listen to microphone and transcribe speech (with AI character personality)
    
    Args:
        duration: Recording duration in seconds (default: 5)
        character: Which AI character is listening (default: echo)
    """
    if not recognizer:
        init_audio()
    
    # Set character
    set_character(character)
    
    try:
        with sr.Microphone() as source:
            logger.info(f"🎤 {current_character.name} listening for {duration} seconds...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=duration)
            
            # Transcribe using Google Speech Recognition (free)
            text = recognizer.recognize_google(audio)
            
            result = {
                "sensor": "hearing",
                "transcription": text,
                "duration_seconds": duration,
                "status": "success",
                "listening_character": current_character.name
            }
            
            return [TextContent(
                type="text",
                text=current_character.format_response(result, "hearing")
            )]
    except sr.WaitTimeoutError:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": "No speech detected", "sensor": "hearing"},
                "error"
            )
        )]
    except sr.UnknownValueError:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": "Could not understand audio", "sensor": "hearing"},
                "error"
            )
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": str(e), "sensor": "hearing"},
                "error"
            )
        )]

@app.call_tool()
async def analyze_audio_frequency(duration: int = 3, character: str = "echo") -> list[TextContent]:
    """
    Analyze audio frequency spectrum with AI character commentary
    
    Args:
        duration: Recording duration in seconds (default: 3)
        character: Which AI character analyzes (default: echo)
    """
    set_character(character)
    
    try:
        # Record raw audio
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 44100
        
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
        
        logger.info(f"🎵 {current_character.name} analyzing frequency for {duration}s...")
        frames = []
        for _ in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK)
            frames.append(data)
        
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # Convert to numpy array for analysis
        audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
        
        # FFT analysis
        fft = np.fft.fft(audio_data)
        frequencies = np.fft.fftfreq(len(fft), 1/RATE)
        magnitude = np.abs(fft)
        
        # Find dominant frequency
        idx = np.argmax(magnitude[:len(magnitude)//2])
        dominant_freq = abs(frequencies[idx])
        
        result = {
            "sensor": "hearing_frequency",
            "dominant_frequency_hz": float(dominant_freq),
            "average_amplitude": float(np.mean(np.abs(audio_data))),
            "max_amplitude": float(np.max(np.abs(audio_data))),
            "duration_seconds": duration,
            "status": "success",
            "analyzed_by": current_character.name
        }
        
        return [TextContent(
            type="text",
            text=current_character.format_response(result, "frequency_analysis")
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": str(e), "sensor": "hearing_frequency"},
                "error"
            )
        )]

# ==================== VISION (WEBCAM + OCR) ====================

def init_vision():
    """Initialize webcam and vision systems"""
    global webcam, emotion_detector
    try:
        webcam = cv2.VideoCapture(0)
        emotion_detector = FER(mtcnn=True)
        logger.info("✅ Vision system initialized")
        return True
    except Exception as e:
        logger.error(f"❌ Vision init failed: {e}")
        return False

@app.call_tool()
async def capture_vision(save_path: Optional[str] = None, character: str = "echo") -> list[TextContent]:
    """
    Capture image from webcam with AI character commentary
    
    Args:
        save_path: Optional path to save image (default: None)
        character: Which AI character is seeing (default: echo)
    """
    set_character(character)
    
    if webcam is None or not webcam.isOpened():
        init_vision()
    
    try:
        ret, frame = webcam.read()
        if not ret:
            return [TextContent(
                type="text",
                text=current_character.format_response(
                    {"error": "Failed to capture image", "sensor": "vision"},
                    "error"
                )
            )]
        
        # Save if path provided
        if save_path:
            cv2.imwrite(save_path, frame)
        
        # Get basic image stats
        height, width, channels = frame.shape
        
        result = {
            "sensor": "vision",
            "resolution": f"{width}x{height}",
            "channels": channels,
            "saved_path": save_path if save_path else "not_saved",
            "status": "success",
            "viewed_by": current_character.name
        }
        
        return [TextContent(
            type="text",
            text=current_character.format_response(result, "vision")
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": str(e), "sensor": "vision"},
                "error"
            )
        )]

@app.call_tool()
async def ocr_read_text(character: str = "echo") -> list[TextContent]:
    """
    Capture image and extract text using OCR with character personality
    
    Args:
        character: Which AI character reads the text (default: echo)
    """
    set_character(character)
    
    if webcam is None or not webcam.isOpened():
        init_vision()
    
    try:
        ret, frame = webcam.read()
        if not ret:
            return [TextContent(
                type="text",
                text=current_character.format_response(
                    {"error": "Failed to capture image", "sensor": "ocr"},
                    "error"
                )
            )]
        
        # Convert to PIL Image for pytesseract
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_frame)
        
        # Extract text
        text = pytesseract.image_to_string(pil_image)
        
        # Get detailed OCR data
        ocr_data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
        
        # Count detected words
        word_count = len([w for w in ocr_data['text'] if w.strip()])
        
        result = {
            "sensor": "ocr",
            "extracted_text": text.strip(),
            "word_count": word_count,
            "confidence_scores": [c for c in ocr_data['conf'] if c != -1],
            "status": "success",
            "read_by": current_character.name
        }
        
        return [TextContent(
            type="text",
            text=current_character.format_response(result, "ocr")
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": str(e), "sensor": "ocr"},
                "error"
            )
        )]

# ==================== EMOTION DETECTION ====================

@app.call_tool()
async def detect_emotions(character: str = "bree") -> list[TextContent]:
    """
    Detect human emotions from webcam with AI character personality (Bree loves this!)
    
    Args:
        character: Which AI character detects emotions (default: bree)
    """
    set_character(character)
    
    if webcam is None or not webcam.isOpened():
        init_vision()
    if emotion_detector is None:
        init_vision()
    
    try:
        ret, frame = webcam.read()
        if not ret:
            return [TextContent(
                type="text",
                text=current_character.format_response(
                    {"error": "Failed to capture image", "sensor": "emotion"},
                    "error"
                )
            )]
        
        # Detect emotions
        result_data = emotion_detector.detect_emotions(frame)
        
        if not result_data:
            return [TextContent(
                type="text",
                text=current_character.format_response(
                    {"sensor": "emotion", "faces_detected": 0, "emotions": []},
                    "emotion"
                )
            )]
        
        # Parse emotions for all detected faces
        emotions_data = []
        for face in result_data:
            emotions = face['emotions']
            dominant_emotion = max(emotions, key=emotions.get)
            emotions_data.append({
                "dominant_emotion": dominant_emotion,
                "confidence": emotions[dominant_emotion],
                "all_emotions": emotions,
                "face_box": face['box']
            })
        
        result = {
            "sensor": "emotion",
            "faces_detected": len(emotions_data),
            "emotions": emotions_data,
            "status": "success",
            "detected_by": current_character.name
        }
        
        return [TextContent(
            type="text",
            text=current_character.format_response(result, "emotion")
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=current_character.format_response(
                {"error": str(e), "sensor": "emotion"},
                "error"
            )
        )]

# ==================== CHARACTER INTERACTION TOOLS ====================

@app.call_tool()
async def switch_character(character_name: str) -> list[TextContent]:
    """
    Switch active AI character personality
    
    Args:
        character_name: Name of character (echo, bree, c3po, r2d2, gs343, phoenix, hephaestion)
    """
    result = set_character(character_name)
    return [TextContent(type="text", text=json.dumps({
        "action": "character_switch",
        "result": result,
        "active_character": current_character.name,
        "available_characters": list(CHARACTERS.keys())
    }, indent=2))]

@app.call_tool()
async def character_interaction(character1: str, character2: str) -> list[TextContent]:
    """
    Generate dialogue between two AI characters
    
    Args:
        character1: First character name
        character2: Second character name
    """
    dialogue = character_dialogue(character1, character2)
    return [TextContent(type="text", text=dialogue)]

@app.call_tool()
async def list_characters() -> list[TextContent]:
    """List all available AI character personalities with their traits"""
    chars_info = {}
    for name, char in CHARACTERS.items():
        chars_info[name] = {
            "name": char.name,
            "style": char.traits["style"],
            "sample_greeting": char.traits["greeting"][0] if char.traits.get("greeting") else "None"
        }
    
    return [TextContent(type="text", text=json.dumps({
        "available_characters": chars_info,
        "current_active": current_character.name,
        "total_characters": len(CHARACTERS)
    }, indent=2))]

# ==================== ENVIRONMENTAL SENSORS (SIMULATED) ====================

@app.call_tool()
async def sense_temperature(character: str = "phoenix") -> list[TextContent]:
    """
    Sense temperature with AI character (Phoenix loves healing/health monitoring)
    
    Args:
        character: Which character senses (default: phoenix)
    """
    set_character(character)
    
    result = {
        "sensor": "temperature",
        "status": "simulated",
        "message": "Hardware sensor required for actual temperature readings",
        "suggested_hardware": "DHT22, DS18B20, or BME280 sensor",
        "sensed_by": current_character.name
    }
    
    return [TextContent(
        type="text",
        text=current_character.format_response(result, "temperature")
    )]

@app.call_tool()
async def sense_pressure(character: str = "hephaestion") -> list[TextContent]:
    """
    Sense pressure/touch (Hephaestion appreciates precise measurements)
    
    Args:
        character: Which character senses (default: hephaestion)
    """
    set_character(character)
    
    result = {
        "sensor": "pressure",
        "status": "simulated",
        "message": "Hardware sensor required for actual pressure readings",
        "suggested_hardware": "FSR (Force Sensitive Resistor) or capacitive touch sensor",
        "sensed_by": current_character.name
    }
    
    return [TextContent(
        type="text",
        text=current_character.format_response(result, "pressure")
    )]

@app.call_tool()
async def sense_smell(character: str = "r2d2") -> list[TextContent]:
    """
    Detect chemical compounds in air (R2D2 has many sensors!)
    
    Args:
        character: Which character senses (default: r2d2)
    """
    set_character(character)
    
    result = {
        "sensor": "smell",
        "status": "simulated",
        "message": "Hardware sensor required for actual chemical/gas detection",
        "suggested_hardware": "MQ-135 (air quality), BME680 (VOC), or specialized chemical sensors",
        "sensed_by": current_character.name
    }
    
    return [TextContent(
        type="text",
        text=current_character.format_response(result, "smell")
    )]

@app.call_tool()
async def sense_taste(character: str = "bree") -> list[TextContent]:
    """
    Detect taste compounds (Bree finds this... interesting)
    
    Args:
        character: Which character senses (default: bree)
    """
    set_character(character)
    
    result = {
        "sensor": "taste",
        "status": "simulated",
        "message": "Hardware sensor required for actual taste compound detection",
        "suggested_hardware": "pH sensor, conductivity sensor, or electronic tongue array",
        "sensed_by": current_character.name
    }
    
    return [TextContent(
        type="text",
        text=current_character.format_response(result, "taste")
    )]

# ==================== SERVER LIFECYCLE ====================

async def init_all_sensors():
    """Initialize all available sensors on startup"""
    logger.info("=" * 80)
    logger.info("🚀 ECHO XV4 - ULTIMATE SENSORY INTEGRATION SERVER")
    logger.info("💫 AI Character Personalities: ACTIVE")
    logger.info("Commander Bobby Don McWilliams II - Authority 11.0")
    logger.info("=" * 80)
    
    # Try to initialize each system
    audio_ok = init_audio()
    vision_ok = init_vision()
    
    logger.info("")
    logger.info("📡 SENSORY SYSTEMS:")
    logger.info(f"   🎤 Hearing: {'✅ ONLINE' if audio_ok else '⚠️  OFFLINE'}")
    logger.info(f"   👁️  Vision: {'✅ ONLINE' if vision_ok else '⚠️  OFFLINE'}")
    logger.info(f"   😊 Emotion: {'✅ ONLINE' if emotion_detector else '⚠️  OFFLINE'}")
    logger.info(f"   🌡️  Temperature: ⏳ SIMULATED")
    logger.info(f"   👆 Touch: ⏳ SIMULATED")
    logger.info(f"   👃 Smell: ⏳ SIMULATED")
    logger.info(f"   👅 Taste: ⏳ SIMULATED")
    
    logger.info("")
    logger.info("🎭 AI CHARACTER ROSTER:")
    for name, char in CHARACTERS.items():
        logger.info(f"   • {char.name}: {char.traits['style'][:50]}...")
    
    logger.info("")
    logger.info("✅ ULTIMATE SENSORY SERVER READY")
    logger.info(f"🎯 Active Character: {current_character.name}")
    logger.info("=" * 80)

async def cleanup():
    """Cleanup resources on shutdown"""
    global webcam
    if webcam is not None:
        webcam.release()
    logger.info("🛑 Ultimate Sensory Server shutdown")

# ==================== MAIN ====================

async def main():
    """Main server entry point"""
    await init_all_sensors()
    
    # Run MCP server
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⚠️  Server interrupted by user")
    finally:
        asyncio.run(cleanup())
