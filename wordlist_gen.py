import random
import hashlib

# Configurações
NUM_PALAVRAS = 5000
ALFABETO = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
PALAVRA_ALVO = "SECRETO"

# Gerar palavras com tamanhos variados (4-12 caracteres)
palavras = set()
while len(palavras) < NUM_PALAVRAS - 1:
    tamanho = random.randint(4, 12)
    palavra = ''.join(random.choices(ALFABETO, k=tamanho))
    palavras.add(palavra)

palavras.add(PALAVRA_ALVO)
palavras = list(palavras)
random.shuffle(palavras)

with open('wordlist_ataque.txt', 'w') as f:
    for palavra in palavras:
        f.write(palavra + '\n')

hash_alvo = hashlib.sha256(PALAVRA_ALVO.encode()).hexdigest()

print(f"Wordlist gerada com {len(palavras)} palavras")
print(f"Palavra alvo: {PALAVRA_ALVO}")
print(f"Hash alvo: {hash_alvo}")