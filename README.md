# Conquistas

Aplicação Django para guardar uma conta Steam, ignorar jogos e gerar até três sugestões diárias de conquistas ainda não desbloqueadas. Os dados da aplicação são armazenados em PostgreSQL.

## Requisitos

- Python 3.11 ou superior
- Docker Desktop (para subir o PostgreSQL local)
- Chave da Steam Web API, configurada apenas no servidor em `STEAM_API_KEY`

## Rodar localmente (Windows / PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d db
```

Edite `.env`, substitua `SECRET_KEY` por um valor privado e preencha `STEAM_API_KEY` com sua chave Steam Web API. Em seguida:

```powershell
python manage.py migrate
python manage.py runserver
```

Abra http://127.0.0.1:8000/ e crie uma conta. A chave da Steam nunca deve ir para o navegador nem ser enviada ao repositório.

## Como conectar a Steam

Use “Entrar com Steam” para autenticar e associar o SteamID à sua conta por Steam OpenID. Também é possível criar uma conta com e-mail e informar o SteamID64 no painel. Para listar jogos e conquistas, o perfil da comunidade e os detalhes dos jogos devem estar visíveis publicamente. A biblioteca é consultada pela Steam Web API e jogos ignorados ficam fora da seleção.

O gerador examina até 20 jogos jogados por busca e escolhe até uma conquista pendente de cada um, no máximo três por dia. As sugestões são guardadas no PostgreSQL; clicar em “Atualizar sugestões” busca uma nova seleção.

## Observações

- Os campos “AppID do jogo” e “Nome do jogo” na lista de ignorados são informados manualmente nesta primeira versão.
- Algumas conquistas ou jogos podem não aparecer se o desenvolvedor não expuser estatísticas na Steam.
- A chave API e os perfis públicos são necessários para essa integração. A aplicação não pede nem armazena senha da Steam.
- Antes de publicar em produção, defina `DEBUG=0`, `ALLOWED_HOSTS` correto, HTTPS e uma `SECRET_KEY` forte.

## Fazer

- Dizer qual conquista pegar invés de só o jogo e o link que leva para pagina do jogo ser para conquista (Imagem, nome e descrição)
- Garantir que os jogos ignorados não apareçam
- Tirar a dica de hoje
- Tirar o hoje
- Primeira caixa de texto só aceita número e a letra 'E'
- Segunda caixa de texto ser um selecionador dos jogos da sua biblioteca
- Tirar número de jogos na parte de jogos ignorados