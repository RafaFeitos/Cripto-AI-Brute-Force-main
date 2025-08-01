import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, Embedding, Bidirectional
from tensorflow.keras.optimizers import Adam
import numpy as np
import os
import random
import hashlib

ALFABETO = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
char_to_idx = {c: i for i, c in enumerate(ALFABETO)}
idx_to_char = {i: c for i, c in enumerate(ALFABETO)}

class CryptoModel:
    def __init__(self, max_length=18):
        self.max_length = max_length
        self.model = self._build_model()
        
    def _build_model(self):
        model = Sequential([
            Embedding(len(ALFABETO), 64, input_length=self.max_length),
            Bidirectional(LSTM(256, return_sequences=True)),
            Bidirectional(LSTM(256)),
            Dense(512, activation='relu'),
            Dense(256, activation='relu'),
            Dense(1, activation='linear')
        ])
        model.compile(
            optimizer=Adam(learning_rate=0.0005),
            loss='mse',
            metrics=['mae']
        )
        return model
    
    def _preprocess(self, texts):
        sequences = []
        for text in texts:
            seq = [char_to_idx.get(c, 0) for c in text]
            if len(seq) < self.max_length:
                seq += [0] * (self.max_length - len(seq))
            sequences.append(seq[:self.max_length])
        return np.array(sequences)
    
    def train(self, X, y, epochs=20, batch_size=1024, validation_split=0.1):
        X_encoded = self._preprocess(X)
        history = self.model.fit(
            X_encoded, 
            y, 
            epochs=epochs, 
            batch_size=batch_size,
            validation_split=validation_split
        )
        return history
    
    def save(self, path='model/crypto_model.keras'):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.model.save(path)
    
    def load(self, path='model/crypto_model.keras'):
        if os.path.exists(path):
            self.model = tf.keras.models.load_model(path)
            return True
        return False
    
    def generate_candidates(self, target_hash, wordlist_path, top_n=100):
        # Converter hash alvo para valor normalizado (usando primeiros 4 bytes)
        hash_bytes = bytes.fromhex(target_hash[:8])
        target_value = int.from_bytes(hash_bytes, 'big') / (2**32)
        
        # Carregar wordlist de ataque
        with open(wordlist_path, 'r') as f:
            palavras = [linha.strip() for linha in f]
        
        # Para cada palavra, gerar várias combinações de chave/salt
        candidates = []
        for palavra in palavras:
            # Gerar 5 combinações diferentes por palavra
            for _ in range(5):
                chave = ''.join(random.choices(ALFABETO, k=6))
                salt = ''.join(random.choices(ALFABETO, k=4))
                full_str = palavra + chave + salt
                candidates.append((palavra, full_str))
        
        # Predição em batch
        candidate_texts = [c[1] for c in candidates]
        X_candidates = self._preprocess(candidate_texts)
        predictions = self.model.predict(X_candidates, batch_size=1024)
        
        # Calcular proximidade ao valor alvo
        diff = np.abs(predictions.flatten() - target_value)
        
        # Selecionar as top_n mais próximas
        top_indices = np.argsort(diff)[:top_n]
        
        # Agrupar por palavra e somar os scores
        palavra_scores = {}
        for idx in top_indices:
            palavra = candidates[idx][0]
            score = diff[idx]
            if palavra not in palavra_scores or score < palavra_scores[palavra]:
                palavra_scores[palavra] = score
        
        # Ordenar palavras por score
        candidatas_ordenadas = sorted(palavra_scores.items(), key=lambda x: x[1])
        
        # DEBUG
        PALAVRA_ALVO = "SECRETO"
        print(f"\nDEBUG - Top 10 candidatas:")
        for i, (palavra, score) in enumerate(candidatas_ordenadas[:10]):
            print(f"{i+1}. {palavra} (score: {score:.6f})")
        
        if PALAVRA_ALVO in [p[0] for p in candidatas_ordenadas]:
            print(f"DEBUG: '{PALAVRA_ALVO}' está entre as candidatas!")
        else:
            print(f"DEBUG: '{PALAVRA_ALVO}' NÃO encontrada nas candidatas")
        
        return [p[0] for p in candidatas_ordenadas[:top_n]]
        
        # return candidatas_msg