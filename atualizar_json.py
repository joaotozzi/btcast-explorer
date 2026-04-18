import requests
from bs4 import BeautifulSoup
import json
import time
import re
import os

BASE_URL = "https://bibotalk.com/categoria/podcast/btcast/page/"
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
FILE_NAME = 'dados.json'

def pegar_detalhes_episodio(url_post):
    """Extrai a descrição COMPLETA, duração e MP3 de um post específico."""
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

        # 2. Descrição Integral (Unindo parágrafos para evitar lixo de menus)
        desc_div = s.find('div', class_='page-content')
        if desc_div:
            paragrafos = desc_div.find_all('p')
            descricao = "\n".join([p.get_text().strip() for p in paragrafos if p.get_text().strip()])
        else:
            descricao = ""
        
        # 3. Link MP3
        link_mp3 = ""
        download_link = s.find('a', href=re.compile(r'\.mp3'))
        if download_link:
            link_mp3 = download_link.get('href')
                
        return duracao, descricao, link_mp3
    except:
        return "", "", ""

def atualizar_base():
    # 1. Carregar base atual
    base_atual = []
    links_existentes = set()

    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            base_atual = json.load(f)
            # Criamos um set de links para busca instantânea
            links_existentes = {ep['Link_Post'] for ep in base_atual}
    
    novos_episodios = []
    pagina = 1
    encaminhar = True

    print("🚀 Iniciando verificação de novos episódios...")

    while encaminhar:
        url = f"{BASE_URL}{pagina}/"
        print(f"🔎 Lendo página {pagina}...")
        
        try:
            res = requests.get(url, headers=HEADERS)
            soup = BeautifulSoup(res.text, 'html.parser')
            cards = soup.find_all('div', class_='podcast-card')

            if not cards:
                print("⚠️ Nenhuma postagem encontrada nesta página.")
                break

            for card in cards:
                title_tag = card.find('h2', class_='podcast-title').find('a')
                link_post = title_tag.get('href')

                # O PONTO DE PARADA: Se o link já está no JSON, paramos o loop inteiro
                if link_post in links_existentes:
                    print(f"✅ Chegamos ao último episódio conhecido: {title_tag.get_text().strip()}")
                    encaminhar = False
                    break
                
                # Se caiu aqui, o episódio é inédito no nosso JSON
                titulo = title_tag.get_text().strip()
                date_tag = card.find('span', class_='podcast-date')
                data = date_tag.get_text().strip() if date_tag else ""
                
                print(f"  ✨ Novo: {titulo}")
                duracao, descricao, mp3 = pegar_detalhes_episodio(link_post)
                
                novos_episodios.append({
                    "Data": data,
                    "Duração": duracao,
                    "Titulo": titulo,
                    "Link_MP3": mp3,
                    "Descricao": descricao,
                    "Link_Post": link_post
                })
                time.sleep(0.5) # Respeito ao servidor

            pagina += 1
            if pagina > 10: # Trava de segurança
                break

        except Exception as e:
            print(f"Erro ao processar página {pagina}: {e}")
            break

    # 2. Mesclar e Salvar
    if novos_episodios:
        # Novos entram no topo da lista
        base_final = novos_episodios + base_atual
        
        # Opcional: Re-gerar Sequencia baseada na nova ordem
        # (Isso ajuda se você quiser manter um ID crescente no JSON)
        total = len(base_final)
        for i, ep in enumerate(base_final):
            ep["Sequencia"] = total - i

        with open(FILE_NAME, 'w', encoding='utf-8') as f:
            json.dump(base_final, f, ensure_ascii=False, indent=4)
        
        print(f"\n🎉 Sucesso! {len(novos_episodios)} novos episódios adicionados ao '{FILE_NAME}'.")
    else:
        print("\n😎 O arquivo já está 100% atualizado.")

if __name__ == "__main__":
    atualizar_base()