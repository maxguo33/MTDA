import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, font
from typing import Optional
import json
from datetime import datetime
import webbrowser

from dotenv import load_dotenv

from .stt import Recorder
from .translator import QwenTranslator


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("🎤 Mandarin → English Medicine Order Assistant")
        
        # Set window size and position
        window_width = 1000
        window_height = 700
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.resizable(True, True)
        
        # Color scheme - Modern and professional
        self.colors = {
            'bg': '#f5f6fa',
            'primary': '#4834df',
            'primary_hover': '#3c2eb8',
            'secondary': '#686de0',
            'success': '#26de81',
            'success_hover': '#20bf6b',
            'warning': '#fed330',
            'danger': '#fc5c65',
            'text_dark': '#2d3436',
            'text_light': '#636e72',
            'card_bg': '#ffffff',
            'input_bg': '#f8f9fa',
            'border': '#dfe6e9',
        }
        
        self.root.configure(bg=self.colors['bg'])

        load_dotenv()

        self.recorder = Recorder(
            vosk_model_path=os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-cn-0.22"),
            input_device_index=None,
        )
        self.translator = QwenTranslator(
            ollama_host=os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"),
            model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        )

        self.audio_path: Optional[str] = None
        self.is_recording = False
        self.is_live_transcribing = False
        self.live_text_buffer = []
        self.translation_history = []
        self.history_file = os.path.join(os.path.dirname(__file__), '..', 'translation_history.json')
        
        # Load existing history
        self._load_history()

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self) -> None:
        """Setup custom styles for ttk widgets"""
        style = ttk.Style()
        style.theme_use('default')
        
        # Configure button styles
        style.configure('Primary.TButton',
                       background=self.colors['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('SF Pro Display', 11, 'bold'))
        
        style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('SF Pro Display', 11, 'bold'))
        
        style.configure('Secondary.TButton',
                       background=self.colors['secondary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('SF Pro Display', 10))

    def _build_ui(self) -> None:
        # Main container with padding
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create left panel for history and main panel for content
        content_frame = tk.Frame(main_container, bg=self.colors['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left sidebar - History
        history_panel = tk.Frame(content_frame, bg=self.colors['card_bg'], width=200)
        history_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        self._add_shadow(history_panel)
        
        history_label = tk.Label(history_panel,
                                 text="📜 History",
                                 font=('SF Pro Display', 12, 'bold'),
                                 bg=self.colors['card_bg'],
                                 fg=self.colors['text_dark'])
        history_label.pack(pady=(15, 5), padx=10)
        
        # History listbox
        history_frame = tk.Frame(history_panel, bg=self.colors['card_bg'])
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 15))
        
        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_listbox = tk.Listbox(history_frame,
                                          font=('SF Pro Display', 9),
                                          bg=self.colors['input_bg'],
                                          fg=self.colors['text_dark'],
                                          relief=tk.FLAT,
                                          yscrollcommand=scrollbar.set,
                                          activestyle='none',
                                          selectbackground=self.colors['primary'],
                                          selectforeground='white')
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)
        
        self.history_listbox.bind('<<ListboxSelect>>', self._on_history_select)
        
        # Clear history button
        btn_clear_history = tk.Button(history_panel,
                                      text="🗑️ Clear History",
                                      command=self._clear_history,
                                      bg='#95a5a6',
                                      fg='black',
                                      font=('SF Pro Display', 9),
                                      relief=tk.FLAT,
                                      cursor='hand2')
        btn_clear_history.pack(pady=(0, 10), padx=10, fill=tk.X)
        self._add_hover_effect(btn_clear_history, '#95a5a6', '#7f8c8d')
        
        # Right side - Main content
        main_content = tk.Frame(content_frame, bg=self.colors['bg'])
        main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Header section
        header = tk.Frame(main_content, bg=self.colors['bg'])
        header.pack(fill=tk.X, pady=(0, 20))
        
        title = tk.Label(header, 
                        text="🎤 Mandarin to English Medicine Order",
                        font=('SF Pro Display', 24, 'bold'),
                        bg=self.colors['bg'],
                        fg=self.colors['text_dark'])
        title.pack()
        
        subtitle = tk.Label(header,
                           text="Record Mandarin speech → Transcribe → Translate to English",
                           font=('SF Pro Display', 12),
                           bg=self.colors['bg'],
                           fg=self.colors['text_light'])
        subtitle.pack(pady=(5, 0))
        
        # Button panel - Modern card style
        button_card = tk.Frame(main_content, bg=self.colors['card_bg'], 
                              relief=tk.FLAT, bd=0)
        button_card.pack(fill=tk.X, pady=(0, 20))
        
        # Add subtle shadow effect
        self._add_shadow(button_card)
        
        button_container = tk.Frame(button_card, bg=self.colors['card_bg'])
        button_container.pack(padx=25, pady=20)
        
        # Info label
        info_label = tk.Label(button_container,
                             text="💡 Tip: Use 'Live Transcribe' to see text appear as you speak!",
                             font=('SF Pro Display', 10, 'italic'),
                             bg=self.colors['card_bg'],
                             fg=self.colors['text_light'])
        info_label.pack(pady=(0, 10))
        
        # Row 1: Recording controls
        btn_row1 = tk.Frame(button_container, bg=self.colors['card_bg'])
        btn_row1.pack(pady=(0, 12))
        
        self.btn_live_transcribe = tk.Button(btn_row1, text="🎤 Live Transcribe", 
                                            width=18, height=2,
                                            command=self.toggle_live_transcribe,
                                            bg='#ff6b81',
                                            fg='black',
                                            font=('SF Pro Display', 12, 'bold'),
                                            relief=tk.FLAT,
                                            cursor='hand2',
                                            activebackground='#ff6b81',
                                            activeforeground='black')
        self.btn_live_transcribe.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_live_transcribe, '#ff6b81', '#ee5a6f')
        
        self.btn_record = tk.Button(btn_row1, text="🎙️ Record Only", 
                                    width=18, height=2,
                                    command=self.toggle_record,
                                    bg=self.colors['danger'],
                                    fg='black',
                                    font=('SF Pro Display', 12, 'bold'),
                                    relief=tk.FLAT,
                                    cursor='hand2',
                                    activebackground=self.colors['danger'],
                                    activeforeground='black')
        self.btn_record.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_record, self.colors['danger'], '#eb3b5a')
        
        self.btn_load = tk.Button(btn_row1, text="📁 Load WAV File", 
                                 width=18, height=2,
                                 command=self.load_wav,
                                 bg=self.colors['secondary'],
                                 fg='black',
                                 font=('SF Pro Display', 11, 'bold'),
                                 relief=tk.FLAT,
                                 cursor='hand2',
                                 activebackground=self.colors['secondary'],
                                 activeforeground='black')
        self.btn_load.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_load, self.colors['secondary'], self.colors['primary'])
        
        # Row 2: Processing controls
        btn_row2 = tk.Frame(button_container, bg=self.colors['card_bg'])
        btn_row2.pack()
        
        self.btn_transcribe = tk.Button(btn_row2, text="🔤 Transcribe Recording", 
                                        width=18, height=2,
                                        command=self.transcribe,
                                        bg=self.colors['primary'],
                                        fg='black',
                                        font=('SF Pro Display', 11, 'bold'),
                                        relief=tk.FLAT,
                                        cursor='hand2',
                                        activebackground=self.colors['primary'],
                                        activeforeground='black')
        self.btn_transcribe.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_transcribe, self.colors['primary'], self.colors['primary_hover'])
        
        self.btn_translate = tk.Button(btn_row2, text="🌐 Translate to English", 
                                       width=18, height=2,
                                       command=self.translate,
                                       bg=self.colors['success'],
                                       fg='black',
                                       font=('SF Pro Display', 12, 'bold'),
                                       relief=tk.FLAT,
                                       cursor='hand2',
                                       activebackground=self.colors['success'],
                                       activeforeground='black')
        self.btn_translate.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_translate, self.colors['success'], self.colors['success_hover'])
        
        self.btn_clear = tk.Button(btn_row2, text="🗑️ Clear All", 
                                   width=18, height=2,
                                   command=self.clear_all,
                                   bg='#95a5a6',
                                   fg='black',
                                   font=('SF Pro Display', 11, 'bold'),
                                   relief=tk.FLAT,
                                   cursor='hand2',
                                   activebackground='#95a5a6',
                                   activeforeground='black')
        self.btn_clear.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_clear, '#95a5a6', '#7f8c8d')
        
        # Row 3: Save and Export buttons
        btn_row3 = tk.Frame(button_container, bg=self.colors['card_bg'])
        btn_row3.pack(pady=(12, 0))
        
        self.btn_save = tk.Button(btn_row3, text="💾 Save to File", 
                                  width=18, height=2,
                                  command=self.save_to_file,
                                  bg='#3498db',
                                  fg='black',
                                  font=('SF Pro Display', 11, 'bold'),
                                  relief=tk.FLAT,
                                  cursor='hand2',
                                  activebackground='#3498db',
                                  activeforeground='black')
        self.btn_save.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_save, '#3498db', '#2980b9')
        
        self.btn_doordash = tk.Button(btn_row3, text="🚪 Open DoorDash", 
                                      width=18, height=2,
                                      command=self.open_doordash,
                                      bg='#e74c3c',
                                      fg='black',
                                      font=('SF Pro Display', 11, 'bold'),
                                      relief=tk.FLAT,
                                      cursor='hand2',
                                      activebackground='#e74c3c',
                                      activeforeground='black')
        self.btn_doordash.pack(side=tk.LEFT, padx=8)
        self._add_hover_effect(self.btn_doordash, '#e74c3c', '#c0392b')
        
        # Text areas section
        text_container = tk.Frame(main_content, bg=self.colors['bg'])
        text_container.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Mandarin
        left_panel = tk.Frame(text_container, bg=self.colors['card_bg'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self._add_shadow(left_panel)
        
        lbl_mandarin = tk.Label(left_panel, 
                               text="📝 Mandarin Text (ASR)",
                               font=('SF Pro Display', 14, 'bold'),
                               bg=self.colors['card_bg'],
                               fg=self.colors['text_dark'],
                               anchor='w')
        lbl_mandarin.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        # Text widget with custom styling
        mandarin_frame = tk.Frame(left_panel, bg=self.colors['card_bg'])
        mandarin_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        self.txt_mandarin = tk.Text(mandarin_frame, 
                                    wrap="word",
                                    font=('SF Pro Display', 13),
                                    bg=self.colors['input_bg'],
                                    fg=self.colors['text_dark'],
                                    relief=tk.FLAT,
                                    padx=15,
                                    pady=15,
                                    insertbackground=self.colors['primary'])
        self.txt_mandarin.pack(fill=tk.BOTH, expand=True)
        
        # Right panel - English
        right_panel = tk.Frame(text_container, bg=self.colors['card_bg'])
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        self._add_shadow(right_panel)
        
        english_header = tk.Frame(right_panel, bg=self.colors['card_bg'])
        english_header.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        lbl_english = tk.Label(english_header, 
                              text="🇺🇸 English Translation",
                              font=('SF Pro Display', 14, 'bold'),
                              bg=self.colors['card_bg'],
                              fg=self.colors['text_dark'],
                              anchor='w')
        lbl_english.pack(side=tk.LEFT)
        
        self.btn_copy = tk.Button(english_header, text="📋 Copy", 
                                  width=10,
                                  command=self.copy_english,
                                  bg=self.colors['warning'],
                                  fg=self.colors['text_dark'],
                                  font=('SF Pro Display', 10, 'bold'),
                                  relief=tk.FLAT,
                                  cursor='hand2')
        self.btn_copy.pack(side=tk.RIGHT)
        self._add_hover_effect(self.btn_copy, self.colors['warning'], '#ffa502')
        
        english_frame = tk.Frame(right_panel, bg=self.colors['card_bg'])
        english_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        self.txt_english = tk.Text(english_frame, 
                                   wrap="word",
                                   font=('SF Pro Display', 13),
                                   bg=self.colors['input_bg'],
                                   fg=self.colors['text_dark'],
                                   relief=tk.FLAT,
                                   padx=15,
                                   pady=15,
                                   insertbackground=self.colors['success'])
        self.txt_english.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_bar = tk.Label(main_content,
                                   text="Ready to record",
                                   font=('SF Pro Display', 10),
                                   bg=self.colors['bg'],
                                   fg=self.colors['text_light'],
                                   anchor='w')
        self.status_bar.pack(fill=tk.X, pady=(15, 0))
        
        # Update history display
        self._update_history_display()
    
    def _add_shadow(self, widget):
        """Add a subtle shadow effect to widgets"""
        widget.configure(highlightbackground=self.colors['border'], 
                        highlightthickness=1)
    
    def _add_hover_effect(self, button, normal_color, hover_color):
        """Add hover effect to buttons"""
        def on_enter(e):
            button['bg'] = hover_color
        
        def on_leave(e):
            button['bg'] = normal_color
        
        button.bind('<Enter>', on_enter)
        button.bind('<Leave>', on_leave)
    
    def _update_status(self, message, color=None):
        """Update status bar message"""
        self.status_bar['text'] = message
        if color:
            self.status_bar['fg'] = color

    def toggle_record(self) -> None:
        if not self.recorder.is_active:
            try:
                # Update UI immediately on the main thread
                self.btn_record.config(text="⏹️ Stop Recording", bg='#eb3b5a', fg='black')
                self.root.update_idletasks()  # Force UI update
                self.is_recording = True
                self._update_status("🎙️ Recording... Click Stop when done", self.colors['danger'])
                threading.Thread(target=self._record_thread, daemon=True).start()
            except Exception as exc:  # noqa: BLE001
                self.btn_record.config(text="🎙️ Start Recording", bg=self.colors['danger'], fg='black')
                self.is_recording = False
                self._update_status("❌ Recording failed", self.colors['danger'])
                messagebox.showerror("Recording Error", f"Failed to start recording: {exc}")
        else:
            self.btn_record.config(text="🎙️ Start Recording", bg=self.colors['danger'], fg='black')
            self.is_recording = False
            self._update_status("✓ Recording saved", self.colors['success'])
            self.recorder.stop()

    def _record_thread(self) -> None:
        try:
            self.audio_path = self.recorder.start()
            # Keep thread alive while recording
            while self.recorder.is_active:
                import time
                time.sleep(0.1)
        except Exception as exc:  # noqa: BLE001
            import traceback
            error_msg = f"{exc}\n\nDetails:\n{traceback.format_exc()}"
            # Schedule UI update on main thread
            self.root.after(0, lambda: self._update_status("❌ Recording error", self.colors['danger']))
            self.root.after(0, lambda: messagebox.showerror("Recording Error", error_msg))
            self.root.after(0, lambda: self.btn_record.config(text="🎙️ Start Recording", bg=self.colors['danger'], fg='black'))
            self.is_recording = False

    def load_wav(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if path:
            self.audio_path = path
            self._update_status(f"✓ Loaded: {os.path.basename(path)}", self.colors['success'])
            messagebox.showinfo("File Loaded", f"Successfully loaded:\n{os.path.basename(path)}")

    def transcribe(self) -> None:
        if not self.audio_path:
            self._update_status("⚠️ No audio to transcribe", self.colors['warning'])
            messagebox.showwarning("No Audio", "Please record or load a WAV file first.")
            return
        try:
            self._update_status("🔤 Transcribing...", self.colors['primary'])
            self.root.update()
            text = self.recorder.transcribe(self.audio_path)
            self.txt_mandarin.delete("1.0", tk.END)
            self.txt_mandarin.insert(tk.END, text)
            self._update_status("✓ Transcription complete", self.colors['success'])
        except Exception as exc:  # noqa: BLE001
            self._update_status("❌ Transcription failed", self.colors['danger'])
            messagebox.showerror("Transcription Error", str(exc))

    def translate(self) -> None:
        mandarin = self.txt_mandarin.get("1.0", tk.END).strip()
        if not mandarin:
            self._update_status("⚠️ No text to translate", self.colors['warning'])
            messagebox.showwarning("No Mandarin Text", "Please transcribe audio first.")
            return
        try:
            self._update_status("🌐 Translating with AI...", self.colors['primary'])
            self.root.update()
            english = self.translator.translate_and_compose(mandarin)
            self.txt_english.delete("1.0", tk.END)
            self.txt_english.insert(tk.END, english)
            self._update_status("✓ Translation complete - Ready to copy!", self.colors['success'])
            
            # Save to history
            self._add_to_history(mandarin, english)
            
        except Exception as exc:  # noqa: BLE001
            self._update_status("❌ Translation failed", self.colors['danger'])
            messagebox.showerror("Translation Error", str(exc))

    def copy_english(self) -> None:
        english = self.txt_english.get("1.0", tk.END).strip()
        if not english:
            self._update_status("⚠️ Nothing to copy", self.colors['warning'])
            messagebox.showwarning("Nothing to Copy", "Please translate first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(english)
        self._update_status("📋 Copied to clipboard! Ready to paste in DoorDash", self.colors['success'])
        messagebox.showinfo("Copied!", "English text copied to clipboard.\nYou can now paste it in DoorDash!")
    
    def clear_all(self) -> None:
        """Clear both text areas"""
        self.txt_mandarin.delete("1.0", tk.END)
        self.txt_english.delete("1.0", tk.END)
        self.live_text_buffer = []
        self._update_status("🗑️ Cleared all text", self.colors['text_light'])
    
    def toggle_live_transcribe(self) -> None:
        """Toggle live transcription mode"""
        if not self.is_live_transcribing:
            # Start live transcription
            try:
                self.btn_live_transcribe.config(text="⏹️ Stop Live", bg='#ee5a6f', fg='black')
                self.root.update_idletasks()
                self.is_live_transcribing = True
                self.live_text_buffer = []
                self.txt_mandarin.delete("1.0", tk.END)
                self._update_status("🎤 Live transcribing... Speak now!", '#ff6b81')
                
                # Start live transcription with callback
                self.recorder.start_live_transcribe(self._live_transcribe_callback)
                
            except Exception as exc:
                self.btn_live_transcribe.config(text="🎤 Live Transcribe", bg='#ff6b81', fg='black')
                self.is_live_transcribing = False
                self._update_status("❌ Live transcription failed", self.colors['danger'])
                import traceback
                messagebox.showerror("Live Transcription Error", 
                                   f"Failed to start live transcription:\n{exc}\n\n{traceback.format_exc()}")
        else:
            # Stop live transcription
            try:
                final_text = self.recorder.stop_live_transcribe()
                # Update with any final text
                if final_text and final_text not in ' '.join(self.live_text_buffer):
                    self.live_text_buffer.append(final_text)
                
                # Combine all text
                complete_text = ' '.join(self.live_text_buffer)
                self.txt_mandarin.delete("1.0", tk.END)
                self.txt_mandarin.insert("1.0", complete_text)
                
                self.btn_live_transcribe.config(text="🎤 Live Transcribe", bg='#ff6b81', fg='black')
                self.is_live_transcribing = False
                self._update_status("✓ Live transcription complete", self.colors['success'])
            except Exception as exc:
                self.btn_live_transcribe.config(text="🎤 Live Transcribe", bg='#ff6b81', fg='black')
                self.is_live_transcribing = False
                self._update_status("❌ Error stopping transcription", self.colors['danger'])
                messagebox.showerror("Error", f"Failed to stop live transcription: {exc}")
    
    def _live_transcribe_callback(self, text: str, final: bool) -> None:
        """Callback for live transcription updates"""
        def update_ui():
            if final:
                # Final text for this segment
                if text and text not in self.live_text_buffer:
                    self.live_text_buffer.append(text)
                complete_text = ' '.join(self.live_text_buffer)
                self.txt_mandarin.delete("1.0", tk.END)
                self.txt_mandarin.insert("1.0", complete_text)
            else:
                # Partial text (preview while speaking)
                complete_text = ' '.join(self.live_text_buffer)
                if complete_text:
                    complete_text += ' '
                preview_text = complete_text + text + ' ...'
                self.txt_mandarin.delete("1.0", tk.END)
                self.txt_mandarin.insert("1.0", preview_text)
        
        # Schedule UI update on main thread
        self.root.after(0, update_ui)
    
    def save_to_file(self) -> None:
        """Save English translation to a file"""
        english = self.txt_english.get("1.0", tk.END).strip()
        if not english:
            self._update_status("⚠️ Nothing to save", self.colors['warning'])
            messagebox.showwarning("Nothing to Save", "Please translate first.")
            return
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%I-%M%p")
        default_filename = f"doordash_order_{timestamp}.txt"
        
        # Ask user for save location
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=default_filename
        )
        
        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"DoorDash Medicine Order\n")
                    f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}\n")
                    f.write(f"{'-' * 50}\n\n")
                    
                    # Add Mandarin if available
                    mandarin = self.txt_mandarin.get("1.0", tk.END).strip()
                    if mandarin:
                        f.write(f"Mandarin:\n{mandarin}\n\n")
                    
                    f.write(f"English:\n{english}\n")
                
                self._update_status(f"💾 Saved to {os.path.basename(filepath)}", self.colors['success'])
                messagebox.showinfo("Saved!", f"Order saved to:\n{filepath}")
            except Exception as e:
                self._update_status("❌ Save failed", self.colors['danger'])
                messagebox.showerror("Save Error", f"Failed to save file:\n{e}")
    
    def open_doordash(self) -> None:
        """Open DoorDash website with order text copied"""
        english = self.txt_english.get("1.0", tk.END).strip()
        if not english:
            self._update_status("⚠️ No order to send", self.colors['warning'])
            messagebox.showwarning("No Order", "Please translate your order first.")
            return
        
        # Copy to clipboard first
        self.root.clipboard_clear()
        self.root.clipboard_append(english)
        
        # Open DoorDash website
        try:
            webbrowser.open("https://www.doordash.com")
            self._update_status("🚪 DoorDash opened - Order text copied to clipboard!", self.colors['success'])
            messagebox.showinfo("DoorDash Opened", 
                              "DoorDash website is opening in your browser.\n\n"
                              "Your order text has been copied to clipboard.\n"
                              "Paste it in the special instructions or chat!")
        except Exception as e:
            self._update_status("❌ Failed to open DoorDash", self.colors['danger'])
            messagebox.showerror("Error", f"Could not open DoorDash:\n{e}\n\n"
                               "Your text is still copied to clipboard.")
    
    def _add_to_history(self, mandarin: str, english: str) -> None:
        """Add translation to history"""
        entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %I:%M %p'),
            'mandarin': mandarin[:50] + '...' if len(mandarin) > 50 else mandarin,
            'english': english[:100] + '...' if len(english) > 100 else english,
            'mandarin_full': mandarin,
            'english_full': english
        }
        
        self.translation_history.insert(0, entry)  # Add to beginning
        
        # Keep only last 20
        if len(self.translation_history) > 20:
            self.translation_history = self.translation_history[:20]
        
        self._save_history()
        self._update_history_display()
    
    def _save_history(self) -> None:
        """Save history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.translation_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save history: {e}")
    
    def _load_history(self) -> None:
        """Load history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.translation_history = json.load(f)
        except Exception as e:
            print(f"Failed to load history: {e}")
            self.translation_history = []
    
    def _update_history_display(self) -> None:
        """Update the history listbox"""
        if not hasattr(self, 'history_listbox'):
            return
            
        self.history_listbox.delete(0, tk.END)
        for entry in self.translation_history:
            display_text = f"{entry['timestamp']}\n{entry['mandarin'][:30]}..."
            self.history_listbox.insert(tk.END, display_text)
    
    def _on_history_select(self, event) -> None:
        """Handle history item selection"""
        selection = self.history_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self.translation_history):
            entry = self.translation_history[idx]
            
            # Load the full text
            self.txt_mandarin.delete("1.0", tk.END)
            self.txt_mandarin.insert("1.0", entry['mandarin_full'])
            
            self.txt_english.delete("1.0", tk.END)
            self.txt_english.insert("1.0", entry['english_full'])
            
            self._update_status(f"📜 Loaded history from {entry['timestamp']}", self.colors['primary'])
    
    def _clear_history(self) -> None:
        """Clear translation history"""
        if not self.translation_history:
            messagebox.showinfo("History Empty", "No history to clear.")
            return
        
        response = messagebox.askyesno("Clear History", 
                                      "Are you sure you want to clear all translation history?")
        if response:
            self.translation_history = []
            self._save_history()
            self._update_history_display()
            self._update_status("🗑️ History cleared", self.colors['text_light'])


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

