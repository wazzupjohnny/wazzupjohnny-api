Привет! Саги умеют много, но обычно большая часть из них делает одно и то же: сходить за данными, положить в стор, показать ошибку. Для этого уже есть готовый инструмент, и он лежит прямо в Redux Toolkit

Покажу на примере списка пользователей, что уходит из кода, а что остаётся

## Как это выглядит на саге

```ts
function* getUsersSaga() {
  try {
    const users: User[] = yield call(api.getUsers);
    yield put(getUsersSuccess(users));
  } catch (error) {
    yield put(getUsersFailure(String(error)));
  }
}

export function* usersSaga() {
  yield takeLatest(getUsersRequest.type, getUsersSaga);
}
```

Сама сага короткая. Но к ней нужен слайс с тремя экшенами, поля `loading` и `error`, селекторы и `useEffect` в компоненте. И так на каждый список

Боли:

- Открыл страницу второй раз, запрос ушёл второй раз. Кеш пишем сами
- Два компонента просят одни и те же данные, получаем два запроса
- После создания записи надо не забыть перезагрузить список

## То же самое на RTK Query

```ts
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

export const usersApi = createApi({
  reducerPath: 'usersApi',
  baseQuery: fetchBaseQuery({ baseUrl: '/api' }),
  tagTypes: ['User'],
  endpoints: (build) => ({
    getUsers: build.query<User[], void>({
      query: () => '/users',
      providesTags: ['User'],
    }),
    createUser: build.mutation<User, NewUser>({
      query: (body) => ({ url: '/users', method: 'POST', body }),
      invalidatesTags: ['User'],
    }),
  }),
});

export const { useGetUsersQuery, useCreateUserMutation } = usersApi;
```

И компонент:

```tsx
export const UserList = () => {
  const { data: users = [], isLoading, isError } = useGetUsersQuery();

  if (isLoading) return <Loader />;
  if (isError) return <p>Не получилось загрузить список</p>;

  return (
    <ul>
      {users.map((user) => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
};
```

Экшены, слайс, `useEffect` ушли. Если `UserList` висит на странице в трёх местах, запрос всё равно будет один

## Магия тегов

Мне больше всего нравятся `providesTags` и `invalidatesTags`. Читается так: список пользователей помечен тегом `User`, а создание пользователя этот тег портит. Как только мутация прошла, RTK Query сам перезапросит всё, что помечено этим тегом и сейчас на экране

С сагой для этого нужен отдельный `yield put(getUsersRequest())` в конце. И его очень легко забыть)

## Не забудь middleware

Классика: всё написал, а кеш не работает. Проверь стор:

```ts
export const store = configureStore({
  reducer: { [usersApi.reducerPath]: usersApi.reducer },
  middleware: (getDefault) => getDefault().concat(usersApi.middleware),
});
```

Без `usersApi.middleware` не будет ни инвалидации, ни подписок

## Когда сагу или эпик стоит оставить

- Длинный сценарий из шагов: оплатили, ждём подтверждение, показали чек, а пользователь на середине нажал "Отмена"
- Сложная работа с WebSocket, где сообщения надо склеивать и притормаживать
- Фоновые процессы, которые живут дольше одного экрана

Тут логика про порядок событий, а не про "сходи и принеси". Для простых реакций на экшены ещё есть `createListenerMiddleware`, он тоже в Redux Toolkit и весит меньше саги

## С чего начать переезд

Переписывать всё за раз не надо. RTK Query спокойно живёт рядом с сагами в одном сторе. Я бы шёл так:

- Берём один простой экран со списком
- Заводим `createApi` и переносим один запрос
- Удаляем сагу, слайс и `useEffect`, смотрим, сколько строк ушло
- Повторяем, пока в сагах не останутся только настоящие сценарии

> [Ещё больше про фронтенд в моём канале](https://t.me/wazzupjohnny_channel) - Анонсы статей и мысли по работе там же :3
