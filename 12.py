import pygame
import tkinter as tk
from tkinter import filedialog, ttk
import os
import time
from mutagen.mp3 import MP3
import threading

class AudioPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Reproductor de Audio")
        self.root.geometry("500x400")
        self.root.configure(bg="#2c3e50")
        
        # Inicializar pygame mixer
        pygame.mixer.init()
        
        # Variables
        self.current_file = None
        self.paused = False
        self.playing = False
        self.playlist = []
        self.current_index = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Información de la canción
        self.song_info = tk.Label(main_frame, text="No hay canción seleccionada", 
                                 bg="#2c3e50", fg="white", font=("Arial", 12))
        self.song_info.pack(pady=10)
        
        # Duración
        self.time_label = tk.Label(main_frame, text="00:00 / 00:00", 
                                  bg="#2c3e50", fg="white", font=("Arial", 10))
        self.time_label.pack()
        
        # Progress bar
        self.progress = ttk.Scale(main_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                 command=self.on_progress_change)
        self.progress.pack(fill=tk.X, pady=10, padx=20)
        
        # Controles
        controls_frame = tk.Frame(main_frame, bg="#2c3e50")
        controls_frame.pack(pady=20)
        
        # Botones
        btn_style = {"bg": "#3498db", "fg": "white", "font": ("Arial", 10), "bd": 0, "padx": 15, "pady": 8}
        
        self.prev_btn = tk.Button(controls_frame, text="⏮", command=self.previous_song, **btn_style)
        self.prev_btn.grid(row=0, column=0, padx=5)
        
        self.play_btn = tk.Button(controls_frame, text="▶", command=self.play_pause, **btn_style)
        self.play_btn.grid(row=0, column=1, padx=5)
        
        self.pause_btn = tk.Button(controls_frame, text="⏸", command=self.pause, **btn_style)
        self.pause_btn.grid(row=0, column=2, padx=5)
        
        self.stop_btn = tk.Button(controls_frame, text="⏹", command=self.stop, **btn_style)
        self.stop_btn.grid(row=0, column=3, padx=5)
        
        self.next_btn = tk.Button(controls_frame, text="⏭", command=self.next_song, **btn_style)
        self.next_btn.grid(row=0, column=4, padx=5)
        
        # Volumen
        volume_frame = tk.Frame(main_frame, bg="#2c3e50")
        volume_frame.pack(pady=10)
        
        tk.Label(volume_frame, text="Volumen:", bg="#2c3e50", fg="white").pack(side=tk.LEFT)
        
        self.volume = ttk.Scale(volume_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                               command=self.set_volume)
        self.volume.set(70)  # Volumen por defecto
        self.volume.pack(side=tk.LEFT, padx=10)
        
        # Lista de reproducción
        playlist_frame = tk.Frame(main_frame, bg="#2c3e50")
        playlist_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(playlist_frame, text="Lista de reproducción:", 
                bg="#2c3e50", fg="white").pack(anchor=tk.W)
        
        self.playlist_box = tk.Listbox(playlist_frame, bg="#34495e", fg="white", 
                                     selectbackground="#3498db")
        self.playlist_box.pack(fill=tk.BOTH, expand=True)
        self.playlist_box.bind('<<ListboxSelect>>', self.on_playlist_select)
        
        # Botones de archivo
        file_frame = tk.Frame(main_frame, bg="#2c3e50")
        file_frame.pack(pady=5)
        
        tk.Button(file_frame, text="Abrir archivo", command=self.open_file, **btn_style).pack(side=tk.LEFT, padx=5)
        tk.Button(file_frame, text="Abrir carpeta", command=self.open_folder, **btn_style).pack(side=tk.LEFT, padx=5)
        
        # Iniciar thread para actualizar el tiempo
        self.update_time()
    
    def open_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Archivos de audio", "*.mp3 *.wav *.ogg")]
        )
        if file_path:
            self.playlist = [file_path]
            self.current_index = 0
            self.load_song(file_path)
            self.update_playlist()
    
    def open_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.playlist = []
            for file in os.listdir(folder_path):
                if file.endswith(('.mp3', '.wav', '.ogg')):
                    self.playlist.append(os.path.join(folder_path, file))
            
            if self.playlist:
                self.current_index = 0
                self.load_song(self.playlist[0])
                self.update_playlist()
    
    def update_playlist(self):
        self.playlist_box.delete(0, tk.END)
        for song in self.playlist:
            self.playlist_box.insert(tk.END, os.path.basename(song))
    
    def on_playlist_select(self, event):
        if self.playlist_box.curselection():
            index = self.playlist_box.curselection()[0]
            self.current_index = index
            self.load_song(self.playlist[index])
    
    def load_song(self, file_path):
        self.current_file = file_path
        pygame.mixer.music.load(file_path)
        
        # Obtener información del archivo
        if file_path.endswith('.mp3'):
            try:
                audio = MP3(file_path)
                duration = audio.info.length
            except:
                duration = 0
        else:
            duration = 0
        
        self.song_length = duration
        self.song_info.config(text=os.path.basename(file_path))
        self.progress.config(to=duration)
        
    def play_pause(self):
        if not self.playing:
            self.play()
        else:
            self.pause()
    
    def play(self):
        if self.current_file:
            if self.paused:
                pygame.mixer.music.unpause()
                self.paused = False
            else:
                pygame.mixer.music.play()
                self.playing = True
            self.play_btn.config(text="⏸")
    
    def pause(self):
        if self.playing and not self.paused:
            pygame.mixer.music.pause()
            self.paused = True
            self.play_btn.config(text="▶")
    
    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False
        self.paused = False
        self.play_btn.config(text="▶")
        self.progress.set(0)
        self.time_label.config(text="00:00 / 00:00")
    
    def set_volume(self, val):
        volume = float(val) / 100
        pygame.mixer.music.set_volume(volume)
    
    def on_progress_change(self, val):
        if self.playing and not self.paused:
            pygame.mixer.music.set_pos(float(val))
    
    def previous_song(self):
        if len(self.playlist) > 1:
            self.current_index = (self.current_index - 1) % len(self.playlist)
            self.load_song(self.playlist[self.current_index])
            self.play()
    
    def next_song(self):
        if len(self.playlist) > 1:
            self.current_index = (self.current_index + 1) % len(self.playlist)
            self.load_song(self.playlist[self.current_index])
            self.play()
    
    def update_time(self):
        if self.playing and not self.paused:
            current_time = pygame.mixer.music.get_pos() / 1000  # Convertir a segundos
            
            # Formatear tiempo
            current_min = int(current_time // 60)
            current_sec = int(current_time % 60)
            total_min = int(self.song_length // 60)
            total_sec = int(self.song_length % 60)
            
            time_str = f"{current_min:02d}:{current_sec:02d} / {total_min:02d}:{total_sec:02d}"
            self.time_label.config(text=time_str)
            
            # Actualizar progress bar
            if current_time <= self.song_length:
                self.progress.set(current_time)
        
        # Verificar si la canción terminó
        if not pygame.mixer.music.get_busy() and self.playing:
            self.next_song()
        
        # Programar próxima actualización
        self.root.after(1000, self.update_time)
    
    def format_time(self, seconds):
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"

# Instalación de dependencias requeridas
def install_dependencies():
    try:
        import pygame
        import mutagen
    except ImportError:
        print("Instalando dependencias...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame", "mutagen"])
        print("Dependencias instaladas correctamente.")

if __name__ == "__main__":
    # Instalar dependencias si es necesario
    install_dependencies()
    
    # Crear ventana principal
    root = tk.Tk()
    player = AudioPlayer(root)
    root.mainloop()