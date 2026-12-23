Часто в проектах вижу ад: 200 строк switch-case для роутинга, статусов или типов виджетов. Или комбинации вложенных свитчей, сверху тип, снизу тэг. А потом что-то нужно добавить - и привет, правка на час. Покажу композитные ключи, которые превращают такой свитч в один объект

```tsx
// ❌ Switch hell
switch (type) {
  case 'user.admin':
    return <AdminPanel />;

  case 'user.guest':
    return <GuestPanel />;

  case 'post.draft':
    return <DraftPost />;

  case 'post.published':
    return <PublishedPost />;

  // +50 cases решаем merge conflict целый день
}
```

Как мы помним, написать код дешево, а вот дебагинг штука дорогая, даже с приходом ИИ. Поэтому хочется, чтобы забытый случай находил TypeScript, а не пользователь

## Что такое композитные ключи?

Это эликсир "Кошка" для глаз Геральта ночью, а если серьезно, то ключ = сущность + состояние, склеенные через разделитель

```tsx
type Entity = 'user' | 'post' | 'comment';
type Status = 'loading' | 'empty' | 'error';

type ScreenKey = `${Entity}.${Status}`;

// ✅ Compound keys
const SCREENS: Record<ScreenKey, ComponentType> = {
  'user.loading': UserSkeleton,
  'user.empty': NoUsers,
  'user.error': UserError,
  'post.loading': PostSkeleton,
  'post.empty': NoPosts,
  'post.error': PostError,
  'comment.loading': CommentSkeleton,
  'comment.empty': NoComments,
  'comment.error': CommentError,
};
```

TypeScript сам перемножил два списка и получил девять ключей. Забыл один или опечатался - код не соберется

Важно, что в обоих списках конкретные строки. Напишешь `${Entity}.${string}`, и подойдет что угодно, даже `user.laoding`. Проверки больше нет, а выглядит почти так же

## Используем

```tsx
interface ScreenProps {
  entity: Entity;
  status: Status;
}

const Screen = ({ entity, status }: ScreenProps) => {
  const Component = SCREENS[`${entity}.${status}` as const];

  return <Component />;
};
```

`as const` тут нужен, чтобы получился точный тип ключа, а не просто `string`

## Не пытайся сделать ключом массив

Рука иногда тянется написать `SCREENS[['user', 'error']]`. Ключом объекта массив быть не может, JavaScript превратит его в строку через запятую: `user,error`. Такого ключа у нас нет, вернется `undefined`. TypeScript на это тоже ругается, и правильно делает

## Когда нужны не все сочетания

Бывает, что особый вид есть у пары случаев, а остальным хватит обычного:

```tsx
const SPECIAL_SCREENS: Partial<Record<ScreenKey, ComponentType>> = {
  'user.empty': InviteFriends,
  'post.empty': WriteFirstPost,
};

const getScreen = (key: ScreenKey) => SPECIAL_SCREENS[key] ?? DefaultScreen;
```

Только помни, что `Partial` выключает проверку на забытые ключи. Это осознанный размен

## Разные поля у разных типов

Продвинутый вариант: у пользователя есть роль, а у поста статус. Тут помогут discriminated unions

```tsx
type Role = 'admin' | 'guest';
type PostStatus = 'draft' | 'published';

type Panel = { scope: 'user'; role: Role } | { scope: 'post'; status: PostStatus };
type PanelKey = `user.${Role}` | `post.${PostStatus}`;

const getPanelKey = (panel: Panel): PanelKey =>
  panel.scope === 'user' ? `user.${panel.role}` : `post.${panel.status}`;
```

Собрать `user.draft` теперь не получится, TypeScript не даст

## Чем это лучше switch

- Забытый случай видно сразу в редакторе
- IDE подсказывает ключи, пока печатаешь. Изначально использовал разделитель "|", но потом заметил, что с точкой читается приятнее
- Новый случай это одна строка в объекте
- Объект можно передать, расширить или перебрать, со switch так не выйдет

А вот быстрее страница от этого не станет, и бандл не похудеет. Компоненты импортируются те же самые. Если хочется грузить их по необходимости, положи в объект `lazy`:

```tsx
const AdminPanel = lazy(() => import('./admin-panel'));
```

И не забудь `Suspense` вокруг

## Итог, когда не использовать?

- Если меньше 5 вариантов, то switch проще
- Если внутри случаев разная логика, а не просто выбор компонента
- Если ключ приходит с бэка обычной строкой, сначала проверь, что он вообще есть в объекте

> [Хочешь больше React+TS триков?](https://t.me/wazzupjohnny_channel) - Все анонсы в тг
