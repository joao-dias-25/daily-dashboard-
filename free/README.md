# Daily Dashboard - Free Version

Uma dashboard pessoal 100% client-side que pode ser hosted gratuitamente no GitHub Pages, Vercel, Netlify ou qualquer hosting estático.

## Features

- 🌤️ **Meteorologia do Porto** (Open-Meteo API)
- 📈 **Preços BTC e S&P 500** (CoinGecko + Stooq)
- 📅 **Calendário dos próximos 7 dias**
- ✅ **Tarefas diarias** (localStorage)
- 🛒 **Lista de compras** (localStorage)
- 📰 **Feed Cybernews** (atualizado a cada 6 horas)
- 📱 **Pré-visualização Mobile/Desktop** com layout adaptável

## Deploy no GitHub Pages (Gratuito)

O workflow `.github/workflows/deploy-pages.yml` tenta gerar um JSON estático a partir do RSS ou da API
do Cybernews, com uma pesquisa RSS do Google News filtrada para `cybernews.com` como alternativa. O feed
é atualizado a cada 6 horas e também quando há alterações em `free/` na branch `main`. Se nenhuma origem
estiver disponível, o dashboard é publicado sem notícias e apresenta uma mensagem de indisponibilidade.

1. Torna o repositório público para usar o GitHub Pages no plano gratuito.
2. Em **Settings** → **Pages**, seleciona **GitHub Actions** como origem do deployment.
3. Faz push para `main` e acompanha o workflow em **Actions**.
4. A app estará disponível em `https://<username>.github.io/<repo>/`.

## Deploy no Vercel / Netlify (Gratuito)

1. Importa o repositório no [Vercel](https://vercel.com) ou [Netlify](https://netlify.com)
2. Mantém a raiz do repositório como diretório do projeto
3. Build command: `python3 tools/build_cybernews_feed.py`
4. Publish directory: `free`
5. Deploy!

## Personalização

- Usa o seletor **Desktop/Mobile** no topo para alternar o layout; a escolha fica guardada neste browser
- Edita `tools/build_cybernews_feed.py` para mudar a origem RSS
- Executa `python3 tools/build_cybernews_feed.py` para gerar o feed antes de servir localmente
- Adiciona eventos reais no `loadCalendar()`
- Modifica `styles.css` para alterar o design

## Technologies

- HTML5, CSS3, Vanilla JavaScript
- Open-Meteo API (weather)
- CoinGecko API (crypto)
- Stooq API (stocks)
- LocalStorage (persistence)
