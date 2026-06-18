import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

#tem que inicializar o console do rich
console = Console()

try:
	url_estados = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"
	retorno_estados = requests.get(url_estados);
	retorno_estados.raise_for_status() 
	estados = retorno_estados.json() # Lança exceção se status for 4xx ou 5xx
	if "erro" in retorno_estados:
		Console.print("Aviso! Estado não encontrado.")
            
	else:
		# Cria uma tabela organizada e colorida para os dados
		tabela = Table(title=" Dados do Estado", title_style="bold magenta")
		tabela.add_column("Sigla", style="cyan", no_wrap=True)
		tabela.add_column("Região", style="white")
		tabela.add_column("Nome", style="white")
		
		for estado in estados:  # Limitado aos 15 primeiros para não inundar a tela
			id_cidade = str(estado.get('id'))
			nome = estado.get('nome')
            
            # Navegando dentro do JSON do IBGE para pegar município e estado
			estado_sigla = estado.get('sigla', {})
			tabela.add_row(id_cidade, nome, estado_sigla)
        
        	# Usando o 'console' configurado corretamente
		console.print(tabela)

	uf = input("Digite a sigla do estado desejado (ex: SP, RJ, BA ou numero): ")
	url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/distritos"
	retorno_uf = requests.get(url, timeout=60)
	retorno_uf.raise_for_status()  # Lança exceção se status for 4xx ou 5xx
	cidades = retorno_uf.json()
     
	if "erro" in retorno_estados:
		Console.print("Aviso! Estado não encontrado.")
            
	else:
		# Cria uma tabela organizada e colorida para os dados
		tabela = Table(title=" Dados do Estado", title_style="bold magenta")
		tabela.add_column("Sigla", style="cyan", no_wrap=True)
		tabela.add_column("Região", style="white")
		tabela.add_column("Nome", style="white")
		
		for cidade in cidades:  # Limitado aos 15 primeiros para não inundar a tela
			id_cidade = str(cidade.get('id'))
			nome_cidade = cidade.get('nome')
            
            # Navegando dentro do JSON do IBGE para pegar município e estado
			municipio = cidade.get('municipio', {}).get('nome', 'N/A')
			estado_sigla = cidade.get('municipio', {}).get('microrregiao', {}).get('mesorregiao', {}).get('UF', {}).get('sigla', uf)
            
			tabela.add_row(id_cidade, nome_cidade, f"{municipio} - {estado_sigla}")
        
        	# Usando o 'console' configurado corretamente
		console.print(tabela)
	codigo_ibge = input("Digite o codigo do municipio: ")
	url = f"https://servicodados.ibge.gov.br/api/v1/localidades/distritos/{codigo_ibge}"
	retorno_municipio = requests.get(url, timeout=60)
	retorno_municipio.raise_for_status()  # Lança exceção se status for 4xx ou 5xx
	cidade = retorno_municipio.json()
	if cidade[0]:
		cidade = cidade[0] if cidade else {}

	nome_municipio = cidade.get("municipio", {}).get("nome", "N/A")
	microrregiao = cidade.get("municipio", {}).get("microrregiao", {}).get("nome", "N/A")
	regiao_imediata = cidade.get("municipio", {}).get("regiao-imediata", {}).get("nome", "N/A")

	resumo_municipio = (
		f"Nome: {nome_municipio}\n"
		f"Microrregião: {microrregiao}\n"
		f"Região Imediata: {regiao_imediata}"
	)
	console.print(Panel(resumo_municipio, title="Detalhes do Município", border_style="green"))

except requests.exceptions.ConnectionError:
    print("Erro: Não foi possível conectar ao servidor. Verifique sua internet.")
except requests.exceptions.Timeout:
    print("Erro: A requisição demorou muito e foi cancelada.")
except requests.exceptions.HTTPError as e:
    print(f"Erro HTTP: {e}")
except Exception as e:
    print(f"Erro inesperado: {e}")
