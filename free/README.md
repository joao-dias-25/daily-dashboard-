# Daily Dashboard - Free Version

Uma dashboard pessoal 100% client-side que pode ser hosted gratuitamente no GitHub Pages, Vercel, Netlify ou qualquer hosting estático.

## Features

- 🌤️ **Meteorologia do Porto** (Open-Meteo API)
- 📈 **Preços BTC e S&P 500** (CoinGecko + Stooq)
- 📅 **Calendário dos próximos 7 dias**
- ✅ **Tarefas diarias** (localStorage)
- 🛒 **Lista de compras** (localStorage)
- 📰 **Feed de notícias**
- 📱 **Pré-visualização Mobile/Desktop** com layout adaptável

## Deploy no GitHub Pages (Gratuito)

O workflow `.github/workflows/deploy-pages.yml` publica esta pasta no GitHub Pages sempre que há
uma alteração em `free/` na branch `main`. Como a dashboard é HTML, CSS e JavaScript sem compilação,
o workflow publica diretamente os ficheiros.

1. Torna o repositório público para usar o GitHub Pages no plano gratuito.
2. Em **Settings** → **Pages**, seleciona **GitHub Actions** como origem do deployment.
3. Faz push para `main` e acompanha o workflow em **Actions**.
4. A app estará disponível em `https://<username>.github.io/<repo>/`.

## Deploy no Vercel / Netlify (Gratuito)

1. Faz push para o GitHub
2. Importa o repositório no [Vercel](https://vercel.com) ou [Netlify](https://netlify.com)
3. Build command: deixe vazio (é HTML estático)
4. Publish directory: `/free` (ou a pasta onde estão os ficheiros)
5. Deploy!

## Personalização

- Usa o seletor **Desktop/Mobile** no topo para alternar o layout; a escolha fica guardada neste browser
- Edita `app.js` para mudar as APIs de notícias
- Adiciona eventos reais no `loadCalendar()`
- Modifica `styles.css` para alterar o design

## Technologies

- HTML5, CSS3, Vanilla JavaScript
- Open-Meteo API (weather)
- CoinGecko API (crypto)
- Stooq API (stocks)
- LocalStorage (persistence)
