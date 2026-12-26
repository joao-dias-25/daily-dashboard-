# Daily Dashboard - Free Version

Uma dashboard pessoal 100% client-side que pode ser hosted gratuitamente no GitHub Pages, Vercel, Netlify ou qualquer hosting estático.

## Features

- 🌤️ **Meteorologia do Porto** (Open-Meteo API)
- 📈 **Preços BTC e S&P 500** (CoinGecko + Stooq)
- 📅 **Calendário dos próximos 7 dias**
- ✅ **Tarefas diarias** (localStorage)
- 🛒 **Lista de compras** (localStorage)
- 📰 **Feed de notícias**

## Deploy no GitHub Pages (Gratuito)

1. Faz commit destes ficheiros para o teu repositório
2. Vai a **Settings** → **Pages** no GitHub
3. Em **Build and deployment**, seleciona:
   - Source: `Deploy from a branch`
   - Branch: `main` (ou o branch que usares)
   - Folder: `/root` (ou `/docs` se quiseres)
4. Clica **Save**
5. A app estará disponível em `https://<username>.github.io/<repo>/`

## Deploy no Vercel / Netlify (Gratuito)

1. Faz push para o GitHub
2. Importa o repositório no [Vercel](https://vercel.com) ou [Netlify](https://netlify.com)
3. Build command: deixe vazio (é HTML estático)
4. Publish directory: `/free` (ou a pasta onde estão os ficheiros)
5. Deploy!

## Personalização

- Edita `app.js` para mudar as APIs de notícias
- Adiciona eventos reais no `loadCalendar()`
- Modifica `styles.css` para alterar o design

## Technologies

- HTML5, CSS3, Vanilla JavaScript
- Open-Meteo API (weather)
- CoinGecko API (crypto)
- Stooq API (stocks)
- LocalStorage (persistence)
