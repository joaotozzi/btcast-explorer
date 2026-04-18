import requests
from bs4 import BeautifulSoup
import json
import time
import re

BASE_URL = "https://bibotalk.com/categoria/podcast/btcast/page/"
PAGINA_INICIAL = 51 
PAGINA_FINAL = 1
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

def pegar_detalhes_episodio(url_post):
    """Extrai MP3, Duração e a Descrição INTEGRAL do post."""
    try:
        res = requests.get(url_post, headers=HEADERS, timeout=10)
        s = BeautifulSoup(res.text, 'html.parser')
        
        # 1. Duração
        duracao = ""
        meta_items = s.find_all(['span', 'li'], class_=re.compile(r'podcast-meta-item|item'))
        for item in meta_items:
            if re.search(r'\d{1,2}:\d{2}:\d{2}', item.get_text()):
                duracao = item.get_text().strip()
                break

        # 2. Descrição Completa e Limpa
        desc_div = s.find('div', class_='page-content')
        if desc_div:
            # Pegamos apenas os parágrafos de texto para evitar lixo de botões/redes sociais
            paragrafos = desc_div.find_all('p')
            descricao = "\n".join([p.get_text().strip() for p in paragrafos if p.get_text().strip()])
        else:
            descricao = ""
        
        # 3. Link de Download (MP3)
        link_mp3 = ""
        download_link = s.find('a', href=re.compile(r'\.mp3'))
        if download_link:
            link_mp3 = download_link.get('href')
                
        return duracao, descricao, link_mp3
    except:
        return "", "", ""

def iniciar_scraping():
    dados_completos = []
    
    # Percorre as páginas
    for pagina in range(PAGINA_INICIAL, PAGINA_FINAL - 1, -1):
        url = f"{BASE_URL}{pagina}/"
        print(f"\n📂 Acessando Página {pagina}...")
        
        try:
            res = requests.get(url, headers=HEADERS)
            soup = BeautifulSoup(res.text, 'html.parser')
            cards = soup.find_all('div', class_='podcast-card')
            
            for card in cards:
                title_tag = card.find('h2', class_='podcast-title').find('a')
                titulo = title_tag.get_text().strip()
                link_post = title_tag.get('href')
                
                date_tag = card.find('span', class_='podcast-date')
                data = date_tag.get_text().strip() if date_tag else ""
                
                print(f"  🎙️ Capturando: {titulo[:50]}...")
                
                duracao, descricao, mp3 = pegar_detalhes_episodio(link_post)
                
                dados_completos.append({
                    "Data": data,
                    "Duração": duracao,
                    "Titulo": titulo,
                    "Link_MP3": mp3,
                    "Descricao": descricao, # <-- Descrição integral aqui
                    "Link_Post": link_post
                })
                time.sleep(0.3)

        except Exception as e:
            print(f"Erro na página {pagina}: {e}")

    return dados_completos

if __name__ == "__main__":
    lista = iniciar_scraping()
    if lista:
        # Adiciona a sequência numérica (opcional, já que vamos usar data no site)
        for i, item in enumerate(lista):
            item["Sequencia"] = i + 1

        # Salva diretamente em JSON com codificação UTF-8 para não quebrar acentos
        with open('dados.json', 'w', encoding='utf-8') as f:
            json.dump(lista, f, ensure_ascii=False, indent=4)
            
        print(f"\n✅ SUCESSO! Arquivo 'dados.json' gerado com {len(lista)} episódios.")