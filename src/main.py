# src/main.py

import time
import pygame
import threading
import queue
import os
import concurrent.futures
from src import lm_studio_handler
from src import tts_handler
from src.avatar_display import MiraiOrb, HUD, draw_vignette

# Shared State
audio_queue = queue.Queue()
user_input_queue = queue.Queue()
is_speaking = False
current_sentence = ""
state_lock = threading.Lock()

# Global HUD reference for history updates from audio_worker
hud_ref = None

def audio_worker():
    """
    Background worker with dynamic frequency adjustment and speaking status.
    """
    global is_speaking, current_sentence, hud_ref
    print("[AudioWorker] Started.")
    pygame.mixer.init()
    speech_channel = pygame.mixer.Channel(0)
    
    while True:
        item = audio_queue.get()
        if item is None: 
            with state_lock:
                is_speaking = False
            break
            
        file_path = item['file_path']
        text = item['text']
        
        try:
            with state_lock:
                is_speaking = True
                current_sentence = text
                if hud_ref:
                    hud_ref.update_mirai_text(text)
            
            sound = pygame.mixer.Sound(file_path)
            speech_channel.play(sound)
            
            while speech_channel.get_busy():
                time.sleep(0.01)
            
            if os.path.exists(file_path):
                try: os.remove(file_path)
                except: pass
                
        except Exception as e:
            print(f"[AudioWorker] Error: {e}")
        finally:
            audio_queue.task_done()
            if audio_queue.empty():
                with state_lock:
                    is_speaking = False

class LogicManager:
    def __init__(self):
        self.user_name = "NISUSS"
        self.chat_history = []
        self.tts_executor = concurrent.futures.ThreadPoolExecutor(max_workers=4)
        self.running = True

    def run(self):
        print("[LogicManager] Started.")
        while self.running:
            try:
                user_input = user_input_queue.get(timeout=1)
            except queue.Empty:
                continue

            if user_input.lower() in ['exit', 'quit']:
                self.running = False
                break

            self.chat_history.append({"role": "user", "content": user_input})
            if len(self.chat_history) > 20:
                self.chat_history = [self.chat_history[0]] if self.chat_history and self.chat_history[0]["role"] == "system" else []
                self.chat_history += self.chat_history[-19:]

            print(f"Mirai thinking about: {user_input}")
            full_response_content = ""
            llm_generator = lm_studio_handler.get_llm_response(self.chat_history)
            
            sequence = [0]
            pending_results = {}
            results_lock = threading.Lock()

            def make_callback(index, sentence_text):
                def callback(future):
                    try:
                        audio_data = future.result()
                        if audio_data:
                            with results_lock:
                                pending_results[index] = {
                                    'file_path': audio_data["file_path"],
                                    'text': sentence_text
                                }
                                while sequence[0] in pending_results:
                                    audio_queue.put(pending_results.pop(sequence[0]))
                                    sequence[0] += 1
                    except Exception as e:
                        print(f"Callback Error: {e}")
                return callback

            sentence_idx = 0
            for sentence in llm_generator:
                sentence = sentence.strip()
                if not sentence or len(sentence) < 3: continue
                
                full_response_content += sentence + " "
                
                current_speed = 1.0
                if audio_queue.qsize() > 3: current_speed = 1.10
                elif audio_queue.qsize() > 1: current_speed = 1.05

                future = self.tts_executor.submit(tts_handler.generate_speech, sentence, speed=current_speed)
                future.add_done_callback(make_callback(sentence_idx, sentence))
                sentence_idx += 1

            # Wait for all sentences to be queued
            while True:
                with results_lock:
                    if sequence[0] == sentence_idx: break
                time.sleep(0.1)

            if full_response_content.strip():
                self.chat_history.append({"role": "assistant", "content": full_response_content.strip()})

def main():
    global hud_ref
    pygame.init()
    
    WIDTH, HEIGHT = 900, 700
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE | pygame.DOUBLEBUF | pygame.HWSURFACE)
    pygame.display.set_caption("Mirai AI Avatar V2")
    clock = pygame.time.Clock()
    
    orb = MiraiOrb()
    hud = HUD()
    hud_ref = hud
    
    logic = LogicManager()
    logic_thread = threading.Thread(target=logic.run, daemon=True)
    logic_thread.start()
    
    worker_thread = threading.Thread(target=audio_worker, daemon=True)
    worker_thread.start()
    
    current_typing = ""
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE | pygame.DOUBLEBUF | pygame.HWSURFACE)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4: # Scroll Up
                    hud.scroll(1)
                elif event.button == 5: # Scroll Down
                    hud.scroll(-1)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if current_typing.strip():
                        hud.add_to_history("YOU", current_typing)
                        user_input_queue.put(current_typing)
                        current_typing = ""
                elif event.key == pygame.K_BACKSPACE:
                    current_typing = current_typing[:-1]
                else:
                    current_typing += event.unicode
        
        screen.fill((5, 5, 12))
        draw_vignette(screen)
        
        with state_lock:
            active_speaking = is_speaking
            q_size = audio_queue.qsize()
            
        orb.draw(screen, active_speaking, queue_size=q_size)
        hud.draw(screen, current_typing)
        
        pygame.display.flip()
        clock.tick(60)

    print("Shutting down...")
    logic.running = False
    audio_queue.put(None)
    pygame.quit()

if __name__ == "__main__":
    main()
