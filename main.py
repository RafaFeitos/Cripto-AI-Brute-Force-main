from tkinter import ttk, scrolledtext, filedialog, messagebox
import tkinter as tk
from train import treinar_modelo
from predict import testar_modelo
import threading

class CryptoAIGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CryptoAI - SHA Cracker")
        self.root.geometry("800x600")
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.setup_ui()
        
    def setup_ui(self):
        # Notebook (Abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Aba de Treinamento
        self.tab_train = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_train, text="Treinamento")
        
        # Aba de Ataque
        self.tab_attack = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_attack, text="Ataque")
        
        # Configuração da aba de treinamento
        self.setup_train_tab()
        self.setup_attack_tab()
        
        # Terminal de saída
        self.terminal = scrolledtext.ScrolledText(self.root, height=10, bg='black', fg='lime')
        self.terminal.pack(fill=tk.BOTH, expand=True)
        self.terminal.insert(tk.END, "CryptoAI SHA Cracker inicializado...\n")
        self.terminal.config(state=tk.DISABLED)
    
    def setup_train_tab(self):
        frame = ttk.Frame(self.tab_train, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Wordlist
        ttk.Label(frame, text="Wordlist de Treino:").grid(row=0, column=0, sticky=tk.W)
        self.wordlist_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.wordlist_path, width=50).grid(row=0, column=1)
        ttk.Button(frame, text="Procurar", command=self.browse_wordlist).grid(row=0, column=2)
        
        # Botão de Treinamento
        ttk.Button(frame, text="Treinar Modelo", command=self.start_training).grid(row=1, column=0, columnspan=3, pady=10)
        
        # Progress Bar
        self.progress = ttk.Progressbar(frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.progress.grid(row=2, column=0, columnspan=3, pady=10)
    
    def setup_attack_tab(self):
        frame = ttk.Frame(self.tab_attack, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Hash Alvo
        ttk.Label(frame, text="Hash SHA-256 Alvo:").grid(row=0, column=0, sticky=tk.W)
        self.target_hash = tk.StringVar()
        ttk.Entry(frame, textvariable=self.target_hash, width=70).grid(row=0, column=1)
        
        # Wordlist para Ataque
        ttk.Label(frame, text="Wordlist de Ataque:").grid(row=1, column=0, sticky=tk.W)
        self.attack_wordlist_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.attack_wordlist_path, width=50).grid(row=1, column=1)
        ttk.Button(frame, text="Procurar", command=self.browse_attack_wordlist).grid(row=1, column=2)
        
        # Botão de Ataque
        ttk.Button(frame, text="Iniciar Ataque", command=self.start_attack).grid(row=2, column=0, columnspan=3, pady=10)
        
        # Resultados
        ttk.Label(frame, text="Resultados:").grid(row=3, column=0, sticky=tk.W)
        self.results = scrolledtext.ScrolledText(frame, height=10, width=70)
        self.results.grid(row=4, column=0, columnspan=3)
        self.results.config(state=tk.DISABLED)
    
    def browse_wordlist(self):
        filename = filedialog.askopenfilename(title="Selecione a Wordlist de Treino")
        if filename:
            self.wordlist_path.set(filename)
    
    def browse_attack_wordlist(self):
        filename = filedialog.askopenfilename(title="Selecione a Wordlist para Ataque")
        if filename:
            self.attack_wordlist_path.set(filename)
    
    def start_training(self):
        wordlist_path = self.wordlist_path.get()
        self.log(f"Iniciando treinamento do modelo...")
        
        # Executar em thread separada para não travar a interface
        threading.Thread(target=self.train_model, args=(wordlist_path,), daemon=True).start()
    
    def train_model(self, wordlist_path):
        try:
            self.progress['value'] = 10
            self.root.update_idletasks()
            
            treinar_modelo(wordlist_path if wordlist_path else None)
            
            self.progress['value'] = 100
            self.log("Treinamento concluído com sucesso!")
        except Exception as e:
            self.log(f"Erro durante o treinamento: {str(e)}")
            messagebox.showerror("Erro", f"Ocorreu um erro durante o treinamento: {str(e)}")
    
    def start_attack(self):
        target_hash = self.target_hash.get().strip()
        wordlist_path = self.attack_wordlist_path.get()
        
        if not target_hash:
            messagebox.showwarning("Aviso", "Por favor, forneça um hash alvo.")
            return
            
        if len(target_hash) != 64 or not all(c in '0123456789abcdef' for c in target_hash):
            messagebox.showwarning("Aviso", "Hash inválido. Deve ter 64 caracteres hexadecimais.")
            return
            
        if not wordlist_path:
            messagebox.showwarning("Aviso", "Por favor, selecione uma wordlist para ataque.")
            return
        
        self.log(f"Iniciando ataque ao hash: {target_hash}")
        threading.Thread(target=self.launch_attack, args=(target_hash, wordlist_path), daemon=True).start()
    
    def launch_attack(self, target_hash, wordlist_path):
        try:
            correspondencias = testar_modelo(target_hash, wordlist_path)
            
            self.results.config(state=tk.NORMAL)
            self.results.delete(1.0, tk.END)
            
            if correspondencias:
                self.results.insert(tk.END, f"Hash quebrado com sucesso!\n")
                self.results.insert(tk.END, f"Senha encontrada: {correspondencias[0]}\n")
                self.log(f"Senha encontrada: {correspondencias[0]}")
            else:
                self.results.insert(tk.END, "Nenhuma correspondência encontrada na wordlist.\n")
                self.log("Ataque concluído - nenhuma correspondência encontrada.")
            
            self.results.config(state=tk.DISABLED)
        except Exception as e:
            self.log(f"Erro durante o ataque: {str(e)}")
            messagebox.showerror("Erro", f"Ocorreu um erro durante o ataque: {str(e)}")
    
    def log(self, message):
        self.terminal.config(state=tk.NORMAL)
        self.terminal.insert(tk.END, f"> {message}\n")
        self.terminal.see(tk.END)
        self.terminal.config(state=tk.DISABLED)
        self.root.update_idletasks()

if __name__ == '__main__':
    root = tk.Tk()
    app = CryptoAIGUI(root)
    root.mainloop()