Привет! Знакомая картина: TypeScript зелёный, тесты зелёные, а в проде `Cannot read properties of undefined`. Открываем Network, а бэк прислал не то, что обещал

Как-то я писал, зачем делать свои интерфейсы под Redux. Сегодня про шаг до этого: как убедиться, что пришло вообще то, что ждём

## Почему типы не спасают

```ts
// ❌ ПЛОХО: мы просто пообещали TypeScript, что там User
const response = await fetch('/api/user');
const user = (await response.json()) as User;
```

`as User` ничего не проверяет. Типы исчезают после сборки, в браузере их нет. Если вместо `name` придёт `full_name`, TypeScript об этом не узнает. Узнает пользователь

## Описываем схему

```ts
import { z } from 'zod';

export const userSchema = z.object({
  id: z.string(),
  name: z.string(),
  role: z.enum(['admin', 'user', 'guest']),
  avatarUrl: z.url().nullable(),
});

export type User = z.infer<typeof userSchema>;
```

Обрати внимание на последнюю строку. Тип руками не пишем, он получается из схемы. Поменял схему, поменялся тип, и TypeScript сам покажет все места, которые надо поправить

## Проверяем на входе

```ts
// ✅ ХОРОШО: дальше этой функции кривые данные не пройдут
export const getUser = async (id: string): Promise<User> => {
  const response = await fetch(`/api/users/${id}`);

  if (!response.ok) throw new Error(`Сервер ответил ${response.status}`);

  return userSchema.parse(await response.json());
};
```

Теперь ошибка будет не где-то в глубине компонента, а прямо тут, и с нормальным текстом: какое поле, что ждали и что пришло

## parse или safeParse?

`parse` бросает ошибку. Удобно, когда без данных дальше делать нечего

`safeParse` возвращает объект, и ты сам решаешь, что делать:

```ts
const result = userSchema.safeParse(data);

if (!result.success) {
  reportError(result.error);
  return null;
}

return result.data;
```

Я беру `safeParse` для второстепенных блоков. Из-за сломанного виджета с рекомендациями вся страница падать не должна

## Заодно приводим данные в порядок

Схема умеет не только проверять, но и менять форму. Например, превратить ответ бэка в то, что нужно экрану:

```ts
const userSchema = z
  .object({
    id: z.string(),
    full_name: z.string(),
    avatar: z.string().nullable(),
  })
  .transform(({ id, full_name, avatar }) => ({
    id,
    name: full_name,
    hasAvatar: avatar !== null,
  }));
```

Компоненты никогда не увидят `full_name`. Переименуют поле на бэке, поправим одну строку

## Где ставить проверку

- Ответы API
- `localStorage`: там может лежать что угодно от прошлой версии
- Параметры из адресной строки
- Переменные окружения, чтобы сборка падала сразу, а не в проде

А вот внутри приложения проверять всё подряд не надо. Проверил на границе, дальше доверяй типам

## А минусы?

- Библиотека попадает в бандл. Если каждый килобайт на счету, посмотри на Zod Mini
- На огромных списках проверка занимает время. Стоит замерить именно на своих данных
- Схемы надо поддерживать. Но типы ты бы поддерживал в любом случае

> [Ссылка на телеграм канал](https://t.me/wazzupjohnny_channel) - Делюсь опытом по фронтенду, все анонсы там :3
