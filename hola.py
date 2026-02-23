import time
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
from pynput import mouse, keyboard

class MacroInfinita:
    def __init__(self, root):
        self.root = root
        self.root.title("Macro F2/F3 Pro Ultimate")
        self.root.geometry("400x520")
        self.root.configure(bg="#1e1e2e")  # Fondo oscuro moderno
        self.root.attributes("-topmost", True)

        # Configuración de estilos para botones modernos
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", padding=6, font=("Segoe UI", 10))
        style.configure("TScale", background="#1e1e2e")

        # Estados de control
        self.events = []
        self.is_recording = False
        self.is_playing = False
        self.start_time = 0
        self.loop_count = 0
        self.speed_factor = tk.DoubleVar(value=1.0)

        # --- HEADER ---
        header_frame = tk.Frame(root, bg="#1e1e2e")
        header_frame.pack(pady=20)
        
        tk.Label(header_frame, text="🚀 MACRO PRO", font=("Segoe UI", 20, "bold"), 
                 fg="#cba6f7", bg="#1e1e2e").pack()
        tk.Label(header_frame, text="Bucle Infinito & Control de Velocidad", 
                 font=("Segoe UI", 9), fg="#a6adc8", bg="#1e1e2e").pack()

        # --- PANEL DE CONTROL (TECLAS) ---
        control_frame = tk.LabelFrame(root, text=" Atajos de Teclado ", font=("Segoe UI", 9, "bold"),
                                     bg="#1e1e2e", fg="#89b4fa", padx=10, pady=10, bd=1, relief="flat")
        control_frame.pack(fill="x", padx=30, pady=10)

        self.lbl_record = tk.Label(control_frame, text="F2: INICIAR GRABACIÓN", fg="#f38ba8", 
                                   bg="#1e1e2e", font=("Segoe UI", 10, "bold"))
        self.lbl_record.pack(anchor="w")
        
        self.lbl_play = tk.Label(control_frame, text="F3: REPRODUCIR BUCLE", fg="#94e2d5", 
                                 bg="#1e1e2e", font=("Segoe UI", 10, "bold"))
        self.lbl_play.pack(anchor="w")

        # --- VELOCIDAD ---
        speed_frame = tk.Frame(root, bg="#1e1e2e")
        speed_frame.pack(fill="x", padx=30, pady=10)
        
        tk.Label(speed_frame, text="Velocidad de reproducción", font=("Segoe UI", 10), 
                 fg="#cdd6f4", bg="#1e1e2e").pack(anchor="w")
        
        self.speed_slider = tk.Scale(speed_frame, from_=0.1, to=5.0, resolution=0.1, 
                                     orient=tk.HORIZONTAL, variable=self.speed_factor,
                                     bg="#1e1e2e", fg="#cdd6f4", highlightthickness=0,
                                     troughcolor="#313244", activebackground="#cba6f7")
        self.speed_slider.pack(fill="x", pady=5)

        # --- ESTADO Y CONTADOR ---
        status_frame = tk.Frame(root, bg="#313244", height=80)
        status_frame.pack(fill="x", padx=30, pady=15)
        status_frame.pack_propagate(False)

        self.status = tk.Label(status_frame, text="Estado: LISTO", font=("Segoe UI", 12, "bold"), 
                               fg="#89b4fa", bg="#313244")
        self.status.pack(expand=True)
        
        self.counter_label = tk.Label(status_frame, text="Ciclos completados: 0", font=("Segoe UI", 9), 
                                      fg="#a6adc8", bg="#313244")
        self.counter_label.pack(side="bottom", pady=5)

        # --- BOTONES DE ARCHIVO ---
        btn_frame = tk.Frame(root, bg="#1e1e2e")
        btn_frame.pack(pady=10)

        self.btn_save = tk.Button(btn_frame, text="💾 GUARDAR", command=self.save_macro,
                                  bg="#f38ba8", fg="white", font=("Segoe UI", 9, "bold"),
                                  relief="flat", width=12, cursor="hand2")
        self.btn_save.grid(row=0, column=0, padx=10)

        self.btn_load = tk.Button(btn_frame, text="📂 CARGAR", command=self.load_macro,
                                  bg="#89b4fa", fg="white", font=("Segoe UI", 9, "bold"),
                                  relief="flat", width=12, cursor="hand2")
        self.btn_load.grid(row=0, column=1, padx=10)

        # Controladores de hardware
        self.m_controller = mouse.Controller()
        self.k_controller = keyboard.Controller()

        # Listeners
        self.key_listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.key_listener.start()
        self.mouse_listener.start()

    def update_ui_status(self, text, color, label_type=None):
        def update():
            self.status.config(text=f"Estado: {text.upper()}", fg=color)
            if label_type == "record":
                self.lbl_record.config(fg="#f38ba8" if self.is_recording else "#585b70")
            elif label_type == "play":
                self.lbl_play.config(fg="#94e2d5" if self.is_playing else "#585b70")
            self.counter_label.config(text=f"Ciclos completados: {self.loop_count}")
        self.root.after(0, update)

    def on_click(self, x, y, button, pressed):
        if self.is_recording:
            elapsed = time.time() - self.start_time
            self.events.append(('mouse', x, y, str(button), pressed, elapsed))

    def on_press(self, key):
        if key == keyboard.Key.f2:
            if not self.is_recording:
                self.start_recording()
            else:
                self.stop_recording()
            return
        if key == keyboard.Key.f3:
            if not self.is_playing:
                if self.events:
                    self.is_playing = True
                    self.is_recording = False
                    self.loop_count = 0
                    threading.Thread(target=self.play_loop, daemon=True).start()
                else:
                    self.update_ui_status("⚠️ Nada grabado", "#fab387")
            else:
                self.is_playing = False
            return
        if self.is_recording:
            elapsed = time.time() - self.start_time
            self.events.append(('key_press', self.key_to_str(key), elapsed))

    def on_release(self, key):
        if self.is_recording and key not in [keyboard.Key.f2, keyboard.Key.f3]:
            elapsed = time.time() - self.start_time
            self.events.append(('key_release', self.key_to_str(key), elapsed))

    def key_to_str(self, key):
        if isinstance(key, keyboard.Key):
            return f"Key.{key.name}"
        return getattr(key, 'char', str(key))

    def str_to_key(self, key_str):
        if key_str.startswith("Key."):
            return getattr(keyboard.Key, key_str.split(".")[1])
        return key_str

    def start_recording(self):
        self.events = []
        self.start_time = time.time()
        self.is_recording = True
        self.is_playing = False
        self.update_ui_status("GRABANDO...", "#f38ba8", "record")

    def stop_recording(self):
        self.is_recording = False
        self.update_ui_status(f"Grabado: {len(self.events)} pasos", "#a6e3a1", "record")

    def play_loop(self):
        self.update_ui_status("REPRODUCIENDO...", "#94e2d5", "play")
        
        while self.is_playing:
            start_play_time = time.time()
            
            for event in self.events:
                if not self.is_playing:
                    break
                
                target_time = event[-1] / self.speed_factor.get()
                current_elapsed = time.time() - start_play_time
                wait_time = target_time - current_elapsed
                
                if wait_time > 0:
                    time.sleep(wait_time)
                
                try:
                    if event[0] == 'mouse':
                        self.m_controller.position = (event[1], event[2])
                        btn = getattr(mouse.Button, event[3].split(".")[-1])
                        if event[4]: self.m_controller.press(btn)
                        else: self.m_controller.release(btn)
                            
                    elif event[0] == 'key_press':
                        self.k_controller.press(self.str_to_key(event[1]))
                    elif event[0] == 'key_release':
                        self.k_controller.release(self.str_to_key(event[1]))
                except:
                    pass 

            self.loop_count += 1
            self.update_ui_status("REPRODUCIENDO...", "#94e2d5", "play")
            time.sleep(0.05)

        self.update_ui_status("Listo", "#89b4fa", "play")

    def save_macro(self):
        if not self.events:
            messagebox.showwarning("Error", "No hay nada grabado para guardar.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if file_path:
            with open(file_path, 'w') as f:
                json.dump(self.events, f)
            messagebox.showinfo("Éxito", "Macro guardada correctamente.")

    def load_macro(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_path:
            with open(file_path, 'r') as f:
                self.events = json.load(f)
            self.update_ui_status(f"Cargado: {len(self.events)} pasos", "#a6e3a1")

if __name__ == "__main__":
    root = tk.Tk()
    app = MacroInfinita(root)
    root.mainloop()
