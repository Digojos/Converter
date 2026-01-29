import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import PyPDF2
import os
import azure.cognitiveservices.speech as speechsdk

class MultiConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor Multifuncional")
        self.root.geometry("900x700")
        
        # Criar abas
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: PDF para Texto
        self.pdf_tab = tk.Frame(self.notebook)
        self.notebook.add(self.pdf_tab, text="PDF → Texto")
        self.setup_pdf_tab()
        
        # Aba 2: Texto para Fala (TTS)
        self.tts_tab = tk.Frame(self.notebook)
        self.notebook.add(self.tts_tab, text="Texto → Fala (TTS)")
        self.setup_tts_tab()
        
        # Aba 3: Fala para Texto (STT)
        self.stt_tab = tk.Frame(self.notebook)
        self.notebook.add(self.stt_tab, text="Fala → Texto (STT)")
        self.setup_stt_tab()
        
        # Variáveis
        self.current_text = ""
        self.azure_key = ""
        self.azure_region = ""
    
    def setup_pdf_tab(self):
        # Frame para botões
        btn_frame = tk.Frame(self.pdf_tab)
        btn_frame.pack(pady=10)
        
        # Botão para selecionar PDF
        self.select_btn = tk.Button(btn_frame, text="Selecionar PDF", command=self.select_pdf, width=20)
        self.select_btn.pack(side=tk.LEFT, padx=5)
        
        # Botão para salvar texto
        self.save_btn = tk.Button(btn_frame, text="Salvar como TXT", command=self.save_text, width=20)
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        # Label com nome do arquivo
        self.file_label = tk.Label(self.pdf_tab, text="Nenhum arquivo selecionado", fg="gray")
        self.file_label.pack(pady=5)
        
        # Área de texto para exibir o conteúdo
        self.pdf_text_area = scrolledtext.ScrolledText(self.pdf_tab, wrap=tk.WORD, width=100, height=30)
        self.pdf_text_area.pack(padx=10, pady=10)
    
    def setup_tts_tab(self):
        # Frame para configurações Azure
        config_frame = tk.LabelFrame(self.tts_tab, text="Configurações Azure", padx=10, pady=10)
        config_frame.pack(pady=10, padx=10, fill='x')
        
        tk.Label(config_frame, text="Azure Key:").grid(row=0, column=0, sticky='w', pady=5)
        self.azure_key_entry = tk.Entry(config_frame, width=50, show="*")
        self.azure_key_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(config_frame, text="Azure Region:").grid(row=1, column=0, sticky='w', pady=5)
        self.azure_region_entry = tk.Entry(config_frame, width=50)
        self.azure_region_entry.insert(0, "brazilsouth")
        self.azure_region_entry.grid(row=1, column=1, padx=5)
        
        # Frame para opções de voz
        voice_frame = tk.LabelFrame(self.tts_tab, text="Opções de Voz", padx=10, pady=10)
        voice_frame.pack(pady=10, padx=10, fill='x')
        
        tk.Label(voice_frame, text="Idioma/Voz:").grid(row=0, column=0, sticky='w', pady=5)
        self.voice_combo = ttk.Combobox(voice_frame, width=47, state='readonly')
        self.voice_combo['values'] = (
            'pt-BR-FranciscaNeural (Feminino)',
            'pt-BR-AntonioNeural (Masculino)',
            'en-US-JennyNeural (Feminino)',
            'en-US-GuyNeural (Masculino)'
        )
        self.voice_combo.current(0)
        self.voice_combo.grid(row=0, column=1, padx=5)
        
        # Área de texto
        tk.Label(self.tts_tab, text="Digite ou cole o texto para converter em fala:").pack(pady=5)
        self.tts_text_area = scrolledtext.ScrolledText(self.tts_tab, wrap=tk.WORD, width=100, height=20)
        self.tts_text_area.pack(padx=10, pady=10)
        
        # Botões
        btn_frame = tk.Frame(self.tts_tab)
        btn_frame.pack(pady=10)
        
        self.tts_file_btn = tk.Button(btn_frame, text="Carregar TXT", command=self.load_text_file, width=20)
        self.tts_file_btn.pack(side=tk.LEFT, padx=5)
        
        self.tts_convert_btn = tk.Button(btn_frame, text="Converter para Áudio", command=self.text_to_speech, width=20, bg='#4CAF50', fg='white')
        self.tts_convert_btn.pack(side=tk.LEFT, padx=5)
    
    def setup_stt_tab(self):
        # Frame para configurações Azure
        config_frame = tk.LabelFrame(self.stt_tab, text="Configurações Azure", padx=10, pady=10)
        config_frame.pack(pady=10, padx=10, fill='x')
        
        tk.Label(config_frame, text="Azure Key:").grid(row=0, column=0, sticky='w', pady=5)
        self.stt_azure_key_entry = tk.Entry(config_frame, width=50, show="*")
        self.stt_azure_key_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(config_frame, text="Azure Region:").grid(row=1, column=0, sticky='w', pady=5)
        self.stt_azure_region_entry = tk.Entry(config_frame, width=50)
        self.stt_azure_region_entry.insert(0, "brazilsouth")
        self.stt_azure_region_entry.grid(row=1, column=1, padx=5)
        
        tk.Label(config_frame, text="Idioma:").grid(row=2, column=0, sticky='w', pady=5)
        self.stt_lang_combo = ttk.Combobox(config_frame, width=47, state='readonly')
        self.stt_lang_combo['values'] = ('pt-BR', 'en-US', 'es-ES')
        self.stt_lang_combo.current(0)
        self.stt_lang_combo.grid(row=2, column=1, padx=5)
        
        # Botões
        btn_frame = tk.Frame(self.stt_tab)
        btn_frame.pack(pady=20)
        
        self.stt_mic_btn = tk.Button(btn_frame, text="🎤 Gravar do Microfone", command=self.speech_to_text_mic, width=25, bg='#2196F3', fg='white', font=('Arial', 10, 'bold'))
        self.stt_mic_btn.pack(side=tk.LEFT, padx=5)
        
        self.stt_file_btn = tk.Button(btn_frame, text="📁 Transcrever Arquivo", command=self.speech_to_text_file, width=25)
        self.stt_file_btn.pack(side=tk.LEFT, padx=5)
        
        # Status
        self.stt_status_label = tk.Label(self.stt_tab, text="Pronto para transcrever", fg="gray")
        self.stt_status_label.pack(pady=5)
        
        # Área de texto para resultado
        tk.Label(self.stt_tab, text="Texto transcrito:").pack(pady=5)
        self.stt_text_area = scrolledtext.ScrolledText(self.stt_tab, wrap=tk.WORD, width=100, height=20)
        self.stt_text_area.pack(padx=10, pady=10)
        
        # Botão para salvar
        self.stt_save_btn = tk.Button(self.stt_tab, text="Salvar Transcrição", command=self.save_transcription, width=20)
        self.stt_save_btn.pack(pady=10)
    
    # Métodos PDF
    def select_pdf(self):
        file_path = filedialog.askopenfilename(
            title="Selecione um arquivo PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                text = self.extract_text_from_pdf(file_path)
                self.pdf_text_area.delete(1.0, tk.END)
                self.pdf_text_area.insert(1.0, text)
                self.current_text = text
                self.file_label.config(text=f"Arquivo: {os.path.basename(file_path)}", fg="green")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao ler PDF: {str(e)}")
    
    def extract_text_from_pdf(self, pdf_path):
        text = ""
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n\n"
        return text
    
    def save_text(self):
        if not self.current_text:
            messagebox.showwarning("Aviso", "Nenhum texto para salvar!")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(self.current_text)
                messagebox.showinfo("Sucesso", "Arquivo salvo com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")
    
    # Métodos TTS
    def load_text_file(self):
        file_path = filedialog.askopenfilename(
            title="Selecione um arquivo de texto",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    text = file.read()
                    self.tts_text_area.delete(1.0, tk.END)
                    self.tts_text_area.insert(1.0, text)
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar arquivo: {str(e)}")
    
    def text_to_speech(self):
        azure_key = self.azure_key_entry.get().strip()
        azure_region = self.azure_region_entry.get().strip()
        text = self.tts_text_area.get(1.0, tk.END).strip()
        
        if not azure_key or not azure_region:
            messagebox.showerror("Erro", "Preencha as credenciais do Azure!")
            return
        
        if not text:
            messagebox.showerror("Erro", "Digite ou carregue um texto!")
            return
        
        # Mapear voz selecionada
        voice_map = {
            'pt-BR-FranciscaNeural (Feminino)': 'pt-BR-FranciscaNeural',
            'pt-BR-AntonioNeural (Masculino)': 'pt-BR-AntonioNeural',
            'en-US-JennyNeural (Feminino)': 'en-US-JennyNeural',
            'en-US-GuyNeural (Masculino)': 'en-US-GuyNeural'
        }
        selected_voice = voice_map[self.voice_combo.get()]
        
        # Salvar arquivo de áudio
        file_path = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("WAV files", "*.wav"), ("MP3 files", "*.mp3")]
        )
        
        if file_path:
            try:
                speech_config = speechsdk.SpeechConfig(subscription=azure_key, region=azure_region)
                speech_config.speech_synthesis_voice_name = selected_voice
                
                audio_config = speechsdk.audio.AudioOutputConfig(filename=file_path)
                synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)
                
                result = synthesizer.speak_text_async(text).get()
                
                if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                    messagebox.showinfo("Sucesso", f"Áudio gerado com sucesso!\n{file_path}")
                else:
                    messagebox.showerror("Erro", f"Erro na síntese: {result.reason}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar áudio: {str(e)}")
    
    # Métodos STT
    def speech_to_text_mic(self):
        azure_key = self.stt_azure_key_entry.get().strip()
        azure_region = self.stt_azure_region_entry.get().strip()
        language = self.stt_lang_combo.get()
        
        if not azure_key or not azure_region:
            messagebox.showerror("Erro", "Preencha as credenciais do Azure!")
            return
        
        try:
            speech_config = speechsdk.SpeechConfig(subscription=azure_key, region=azure_region)
            speech_config.speech_recognition_language = language
            
            audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
            recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
            
            self.stt_status_label.config(text="🎤 Gravando... Fale agora!", fg="red")
            self.root.update()
            
            result = recognizer.recognize_once_async().get()
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                self.stt_text_area.insert(tk.END, result.text + "\n")
                self.stt_status_label.config(text="✓ Transcrição concluída!", fg="green")
            elif result.reason == speechsdk.ResultReason.NoMatch:
                self.stt_status_label.config(text="Nenhuma fala detectada", fg="orange")
            else:
                self.stt_status_label.config(text="Erro na transcrição", fg="red")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao transcrever: {str(e)}")
            self.stt_status_label.config(text="Erro", fg="red")
    
    def speech_to_text_file(self):
        azure_key = self.stt_azure_key_entry.get().strip()
        azure_region = self.stt_azure_region_entry.get().strip()
        language = self.stt_lang_combo.get()
        
        if not azure_key or not azure_region:
            messagebox.showerror("Erro", "Preencha as credenciais do Azure!")
            return
        
        file_path = filedialog.askopenfilename(
            title="Selecione um arquivo de áudio",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                speech_config = speechsdk.SpeechConfig(subscription=azure_key, region=azure_region)
                speech_config.speech_recognition_language = language
                
                audio_config = speechsdk.audio.AudioConfig(filename=file_path)
                recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
                
                self.stt_status_label.config(text="⏳ Transcrevendo arquivo...", fg="blue")
                self.root.update()
                
                result = recognizer.recognize_once_async().get()
                
                if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    self.stt_text_area.insert(tk.END, result.text + "\n")
                    self.stt_status_label.config(text="✓ Transcrição concluída!", fg="green")
                else:
                    self.stt_status_label.config(text="Erro na transcrição", fg="red")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao transcrever: {str(e)}")
                self.stt_status_label.config(text="Erro", fg="red")
    
    def save_transcription(self):
        text = self.stt_text_area.get(1.0, tk.END).strip()
        
        if not text:
            messagebox.showwarning("Aviso", "Nenhuma transcrição para salvar!")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(text)
                messagebox.showinfo("Sucesso", "Transcrição salva com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MultiConverterGUI(root)
    root.mainloop()
