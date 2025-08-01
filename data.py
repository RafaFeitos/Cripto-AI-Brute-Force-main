import pandas as pd
import numpy as np
import hashlib
import os
import random

DATASET_PATH = 'dataset/dados.csv'
ALFABETO = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def gerar_string_aleatoria(tamanho=8):
    return ''.join(random.choices(ALFABETO, k=tamanho))

def criptografar(mensagem, chave='', salt=''):
    """
    Gera hash criptografado (SHA-256) e retorna valor normalizado
    para treinamento do modelo (entre 0-1)
    """
    combinado = mensagem + chave + salt
    hash_obj = hashlib.sha256(combinado.encode())
    hash_digest = hash_obj.digest()
    numero = int.from_bytes(hash_digest[:4], 'big')  # 32 bits
    return numero / (2**32)  # Normalizado para 0-1

def gerar_dataset(qtd_amostras=100000, caminho_saida=DATASET_PATH, wordlist=None):
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)

    mensagens = []
    chaves = []
    salts = []
    criptografadas = []

    if wordlist:
        with open(wordlist, 'r') as f:
            palavras = [linha.strip() for linha in f]
        
        qtd_amostras = min(qtd_amostras, len(palavras))
        
        for i in range(qtd_amostras):
            mensagem = palavras[i]
            # Mensagens podem ter tamanhos variados
            chave = gerar_string_aleatoria(6)
            salt = gerar_string_aleatoria(4)

            hash_norm = criptografar(mensagem, chave, salt)

            mensagens.append(mensagem)
            chaves.append(chave)
            salts.append(salt)
            criptografadas.append(hash_norm)

    df = pd.DataFrame({
        'mensagem': mensagens,
        'chave': chaves,
        'salt': salts,
        'hash_normalizado': criptografadas
    })

    df['input'] = df['mensagem'] + df['chave'] + df['salt']
    
    df.to_csv(caminho_saida, index=False)
    print(f"[✓] Dataset salvo em {caminho_saida} com {qtd_amostras} entradas.")
    return df

def carregar_dados(caminho_csv):
    df = pd.read_csv(caminho_csv)
    X = df['input'].values
    y = df['hash_normalizado'].values
    return X, y