from model import CryptoModel
from data import carregar_dados, gerar_dataset

def treinar_modelo(wordlist=None):
    # Gerar ou carregar dataset
    if wordlist:
        df = gerar_dataset(50000, wordlist=wordlist)
    else:
        df = gerar_dataset(100000)
    
    # Preparar dados
    X = df['input'].values
    y = df['hash_normalizado'].values
    
    # Criar e treinar modelo
    model = CryptoModel()
    history = model.train(X, y, epochs=30, batch_size=2048)
    
    # Salvar modelo
    model.save()
    return history