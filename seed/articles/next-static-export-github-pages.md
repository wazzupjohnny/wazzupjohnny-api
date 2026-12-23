Для портфолио или блога сервер не обязателен. Next.js умеет собрать сайт в обычные HTML-файлы, а GitHub Pages раздаст их бесплатно. Но есть несколько мест, где легко споткнуться, про них и расскажу

## Настройка

```ts
// next.config.ts
import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  output: 'export',
  trailingSlash: true,
  images: { unoptimized: true },
};

export default nextConfig;
```

После `next build` появится папка `out`, ее и публикуем

Зачем остальные две строки? Без `trailingSlash` страница соберется в `articles.html`, с ним будет `articles/index.html`, и адрес `/articles/` откроется на любом хостинге. А `unoptimized` нужен, потому что картинки Next.js сжимает на сервере, а сервера у нас нет. Значит, сжимать придется самому, заранее

## Динамические страницы

Для `/articles/[slug]` надо заранее сказать, какие статьи бывают:

```tsx
export const dynamicParams = false;

export const generateStaticParams = async () => {
  const articles = await getArticles();

  return articles.map(({ slug }) => ({ slug }));
};
```

Next.js пройдет по списку и сделает файл на каждую. Новая статья появится на сайте только после новой сборки, про это забывают чаще всего

## Почему не SPA

Обычное приложение на Vite отдает один `index.html`, а страницы рисует JavaScript. На GitHub Pages прямой заход на `/projects/` вернет 404, такого файла просто нет

Есть обходной путь с копией `index.html` под именем `404.html`. Страница откроется, но код ответа останется 404, и поисковикам это не понравится. Со статическим экспортом файл настоящий, и ответ нормальный

## Публикуем через Actions

```yaml
name: Deploy

on:
  push:
    branches: [main]

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: github-pages
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 24
          cache: npm
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: out
      - uses: actions/deploy-pages@v4
```

В настройках репозитория, раздел Pages, источником надо выбрать GitHub Actions. Версии экшенов проверь перед копированием, они обновляются

## Если сайт не в корне

У обычного репозитория адрес вида `name.github.io/repo/`, и стили с картинками отвалятся, они ведь ищутся от корня. Добавь `basePath: '/repo'` в конфиг. Со своим доменом это не нужно

## Чего не будет

- серверных экшенов, `cookies()` и `headers()`
- редиректов и заголовков из `next.config`
- обновления страниц без сборки

Формы и все живое придется делать запросами из браузера к отдельному API. Если это нужно на каждой странице, честнее сразу взять хостинг с сервером. А для сайта, который меняется пару раз в неделю, статики хватает с запасом
