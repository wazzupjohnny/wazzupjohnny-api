Привет! Как frontend разработчик часто вижу ошибку новичков: копируют API-интерфейсы прямо в redux store:

```ts
interface UserState {
  entities: UserResponse[]; // что прислал бэк, то и положили
}
```

Бэк меняет схему - фронт в панике. Покажу, как делать собственные красивые интерфейсы, redux-friendly

## Проблемы копирования API-интерфейсов

```ts
// ❌ ПЛОХО: Api-response как есть
interface UserResponse {
  id: string;
  full_name: string;
  email: string;
  avatar: string | null;
  created_at: string; // Не нужно в UI
  updated_at: string; // Не нужно в UI
  meta: { version: number }; // Бэкенд мусор
  permissions: string[];
}
```

Боли:

- Переименовали `full_name` на бэке - правишь все компоненты, где он встречался
- `avatar` может быть `null`, и проверять это надо в каждом месте
- Поля вроде `updated_at` меняются, а на экране ничего нового. Но объект в сторе уже другой, и компонент ререндерится

А прикиньте ситуацию, когда `updated_at` обновляется каждую секунду через WebSocket... страшно представить)

## Создаём собственные типы

Только то, что нужно UI:

```ts
// ✅ ХОРОШО: Redux интерфейс
interface User {
  id: string;
  name: string;
  email: string;
  avatarUrl: string; // null сюда не доходит
}

interface UserState {
  entities: Record<string, User>; // Normalized: { id: User }
  ids: string[]; // Список id для order
}
```

И одна функция, которая знает про бэк:

```ts
const toUser = ({ id, full_name, email, avatar }: UserResponse): User => ({
  id,
  name: full_name,
  email,
  avatarUrl: avatar ?? DEFAULT_AVATAR_URL,
});
```

Почему `avatarUrl: string` лучше чем `avatar: string | null`? Потому что UI всегда знает, что делать: взять и показать. А с `null` еще и проверку писать надо. Мелочь, а в 1000 местах - уже раздражает

## Кладем в стор

```ts
const usersSlice = createSlice({
  name: 'users',
  initialState,
  reducers: {
    userReceived: (state, { payload }: PayloadAction<User>) => {
      const existing = state.entities[payload.id];

      if (existing) {
        Object.assign(existing, payload);
        return;
      }

      state.entities[payload.id] = payload;
      state.ids.push(payload.id);
    },
  },
});
```

Тут есть тонкость. Если написать просто `state.entities[payload.id] = payload`, ссылка будет новой каждый раз, даже когда имя и почта те же. А `Object.assign` через Immer меняет только то, что правда поменялось. Одинаковые данные - тот же объект, ререндера нет

## Полный кейс: UserList компонент

```tsx
const UserList = () => {
  const ids = useAppSelector((state) => state.users.ids);

  return (
    <ul>
      {ids.map((id) => (
        <UserRow key={id} id={id} />
      ))}
    </ul>
  );
};

const UserRow = memo(({ id }: { id: string }) => {
  const user = useAppSelector((state) => state.users.entities[id]);

  if (!user) return null;

  return (
    <li>
      <img src={user.avatarUrl} alt="" />
      {user.name}
    </li>
  );
});
```

Вот и вся магия: поменялось имя у одного пользователя, перерисовалась одна строка. А когда бэкенд решил обновить timestamp, не перерисовалось ничего

Попробуй, если есть длинный список с частыми обновлениями. Открой Profiler в React DevTools и сравни до и после на своих данных

## Права доступа

`permissions` я в `User` не положил специально. Списку пользователей они не нужны, а массив каждый раз приходит новый. Если права нужны отдельному экрану, им хватит своего слайса:

```ts
type Permission = 'read' | 'write' | 'delete';

type PermissionsState = Record<string, Permission[]>; // ключ - id пользователя
```

## Когда можно не заморачиваться

Маленький проект, бэк пишешь сам, полей пять штук и все нужны на экране. Тогда отдельный тип только добавит писанины

Что я вынес для себя:

- Стор описывает экран, а не базу данных
- Про формат бэка знает одна функция
- Нормализуй в `Record<id, Entity>`, если записи обновляются по одной

> [Ссылка на телеграм канал](https://t.me/wazzupjohnny_channel) - Делюсь опытом и статьями по фронтенд-разработке, все анонсы там :3
