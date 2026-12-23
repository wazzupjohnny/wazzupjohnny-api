## Что такое Redux-Saga?

Привет! Redux-Saga - это библиотека для управления сайд-эффектами (асинхронными операциями) в Redux. Можно немного забыть про колбэки и промисы!

Помните thunk на сотню строк, где вперемешку запрос, проверки и три `dispatch` подряд? А потом надо это еще и отменить на полпути. Saga помогает разложить такое по шагам

## Основные концепции саги

Ключевые понятия:

- Saga - генераторная функция, описывающая побочные эффекты
- Watcher Saga - слушает экшены и запускает worker-саги
- Worker Saga - выполняет асинхронную логику (Api, WebSocket)
- Эффекты - специальные объекты для middleware (call, put, take)

Почему генераторы, спросите вы? Потому что Saga описывает логику, а не выполняет. Middleware сам решает, когда запустить `yield call(api)` или `yield put(action)`. Это как писать сценарий для асинк операций

## Пример простой саги для загрузки пользователей

```ts
import { call, put, takeEvery } from 'redux-saga/effects';

import type { User } from './types';
import {
  getUsersRequest,
  getUsersSuccess,
  getUsersFailure,
} from './usersSlice';

async function getUsersFromApi(): Promise<User[]> {
  const response = await fetch('https://jsonplaceholder.typicode.com/users');
  if (!response.ok) throw new Error('Ошибка загрузки пользователей');

  return response.json();
}

function* getUsersSaga() {
  try {
    const users: User[] = yield call(getUsersFromApi);

    yield put(getUsersSuccess(users));
  } catch (error) {
    yield put(getUsersFailure(error instanceof Error ? error.message : 'Неизвестная ошибка'));
  }
}

export function* usersSaga() {
  yield takeEvery(getUsersRequest.type, getUsersSaga);
}
```

Видите? Код читается сверху вниз, как обычная функция. Но под капотом мидлвера саги: ловит `getUsersRequest.type`, запускает Api, диспатчит success/failure. Никаких then/catch в компонентах 🎉

## Почему стоит использовать?

Преимущества:

- Последовательное описание асинхронной логики (как async/await)
- Удобная отмена задач (`cancel`), параллельность (`fork`), повтор (`retry`)
- Тестируемость: проверяем yield эффекты, не мокая API
- Интеграция как middleware - не ломает Redux принципы

Частая задача: нужно загрузить профиль пользователя + его аватар + права параллельно. С сагой это выглядит так:

```ts
import type { SagaIterator } from 'redux-saga';

function* loadUserProfile(): SagaIterator {
  const controller = new AbortController();
  const { signal } = controller;

  try {
    const [user, avatar, permissions] = yield all([
      call(api.getUser, signal),
      call(api.getAvatar, signal),
      call(api.getPermissions, signal),
    ]);

    yield put(profileLoaded({ user, avatar, permissions }));
  } catch {
    yield put(profileFailed());
  } finally {
    if (yield cancelled()) controller.abort();
  }
}
```

Запросы уходят вместе, поэтому ждем только самый медленный, а не сумму всех трех

## Отмена, на которой легко ошибиться

Сама по себе отмена саги останавливает только сагу. Браузер про нее не знает, и `fetch` спокойно доедет до конца. Поэтому выше есть `finally`: он видит, что задачу отменили, и через `AbortController` обрывает запросы. Внутри `api.getUser` сигнал надо передать в `fetch`

И еще: при размонтировании компонента ничего само не отменится. Нужен экшен, о котором сага узнает:

```ts
function* openProfileSaga() {
  yield race([call(loadUserProfile), take(profileClosed.type)]);
}

export function* profileSaga() {
  yield takeLatest(profileOpened.type, openProfileSaga);
}
```

`race` ждет, что случится раньше. Закрыли профиль до ответа - загрузка отменяется. А `profileClosed` диспатчим в функции очистки `useEffect`

## Стоит ли брать

Redux-Saga поможет сделать код более читаемым и легко управляемым, когда в приложении много длинных сценариев. А если нужно просто загрузить список, посмотри сначала на RTK Query, кода будет заметно меньше
