# Daily Dashboard

Dashboard pessoal para acompanhar o dia, com uma versão completa e uma versão estática gratuita. O repositório é um monorepo Bun/uv organizado pelo Nx e composto por módulos Mistral Apps.

**Dashboard público:** [joao-dias-25.github.io/daily-dashboard-](https://joao-dias-25.github.io/daily-dashboard-/)

## Funcionalidades

- Meteorologia do Porto (Open-Meteo), BTC (CoinGecko), S&P 500 (Stooq) e calendário dos próximos sete dias.
- Tarefas e lista de compras guardadas no browser da versão estática.
- Vistas Desktop e Mobile com disposição responsiva.
- API e aplicação web para a versão completa.

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| `apps/api/` | API em Python com FastAPI. |
| `apps/web/` | Aplicação web em React e TanStack Start. |
| `free/` | Dashboard estático em HTML, CSS e JavaScript, publicado no GitHub Pages. |
| `packages/` | Pacotes partilhados e capacidades Mistral para Python e TypeScript. |
| `deploy/` | Configuração de containers para os módulos da aplicação. |
| `tools/` | Scripts para instalar dependências, gerir o workspace e gerar dados do feed. |
| `.github/workflows/deploy-pages.yml` | Geração do feed e publicação da versão estática. |
| `mistral.json` | Declara os módulos API, web e PostgreSQL geridos pela aplicação. |

## Desenvolvimento local

Requisitos: Bun `1.4.4` e Python `>=3.12,<3.15`. O script de instalação usa a versão de Bun declarada em `package.json` e configura os workspaces Bun e uv.

```bash
bun run install-all
mistral dev
```

Para iniciar apenas a aplicação web:

```bash
bun run dev:web
```

Para servir a versão estática localmente:

```bash
python3 -m http.server 8000 --directory free
```

Depois, abre <http://localhost:8000>.

## Verificações

```bash
bun run build
bun run test
bun run check
```

`bun run check` compila os projetos e executa as verificações de cada projeto.

## Publicação

### GitHub Pages

O workflow publica a pasta `free/` no GitHub Pages quando há alterações relevantes na branch `main` e também tenta atualizar o feed a cada seis horas. Em **Settings → Pages**, configura **GitHub Actions** como origem de publicação.

O feed tenta obter artigos do RSS e da API pública do Cybernews; como alternativa, usa uma pesquisa RSS do Google News filtrada para `cybernews.com`. Se nenhuma origem estiver disponível, o workflow avisa e publica o dashboard sem notícias; o cartão apresenta uma mensagem de indisponibilidade. Atualmente, o GitHub Actions recebe erros HTTP 403 do Cybernews e 503 do Google News.

### Aplicação completa

Os módulos API, web e PostgreSQL estão declarados em `mistral.json`. Depois de fazer commit e push, consulta os módulos ou publica a aplicação:

```bash
mistral apps modules
mistral deploy
```

## Configuração e dados

- A versão estática não exige conta: tarefas e lista de compras ficam no `localStorage` do browser e não são sincronizadas entre dispositivos.
- Meteorologia, mercados e notícias dependem de serviços externos.
- O ficheiro `.env` é gerado pelas capacidades Mistral e está excluído do Git. Não publiques credenciais ou segredos no repositório; usa a configuração segura do ambiente de execução.
