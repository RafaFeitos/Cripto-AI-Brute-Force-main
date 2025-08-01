from model import CryptoModel
import hashlib

def calcular_hash_parcial(mensagem):
    """Calcula hash SHA-256 e retorna apenas os primeiros 4 bytes (valor normalizado)"""
    hash_obj = hashlib.sha256(mensagem.encode())
    hash_digest = hash_obj.digest()
    numero = int.from_bytes(hash_digest[:4], 'big')  # 32 bits
    return numero / (2**32)  # Normalizado para 0-1

def testar_modelo(target_hash, wordlist_path):
    model = CryptoModel()
    if not model.load():
        raise Exception("Modelo não carregado. Treine primeiro o modelo.")
    
    # Gerar candidatas diretamente da wordlist de ataque
    candidatas = model.generate_candidates(target_hash, wordlist_path, 50)
    
    # Verificação final
    correspondencias = []
    for candidata in candidatas:
        hash_calculado = hashlib.sha256(candidata.encode()).hexdigest()
        if hash_calculado == target_hash:
            correspondencias.append(candidata)
    
    return correspondencias