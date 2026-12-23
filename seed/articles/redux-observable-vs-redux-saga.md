## Введение

Если ты когда-нибудь работал с Redux Saga, то знаешь, что это мощный инструмент для управления асинхронными действиями. Но есть ещё Redux Observable - middleware, построенное на RxJS, которое может оказаться удобнее и мощнее, особенно когда дело доходит до сложных потоков событий и асинхронных операций

Я расскажу, как оно работает, почему мне лично нравится больше, и как эпики и операторы RxJS помогают писать лаконичный, расширяемый и легко дебажимый код

## Что такое Redux Observable и как он работает?

Redux Observable - это middleware для Redux, который позволяет обрабатывать асинхронные действия с помощью RxJS Observables. В отличие от Redux Saga, где асинхронная логика описывается через генераторы, здесь мы работаем с потоками событий и операторами RxJS

Epic (эпик) - функция, которая принимает поток экшенов (actions$) и возвращает поток новых экшенов. Внутри эпика мы используем мощные операторы RxJS для трансформации, фильтрации и комбинирования событий

## Почему Redux Observable может быть удобнее Redux Saga?

Мои наблюдения и личный опыт:

- RxJS - декларативный и функциональный стиль, меньше шаблонного кода по сравнению с императивными сагами
- Потоки событий - естественный способ работать с асинхронностью, особенно с множеством параллельных и последовательных запросов
- Операторы RxJS дают гибкость: легко комбинировать, отменять, повторять запросы без лишних костылей
- Расширять и переиспользовать эпики проще, так как они - обычные функции с потоками, а не генераторы с эффектами

С другой стороны, Redux Saga может быть проще для тех, кто предпочитает императивный стиль и знаком с генераторами. Но в больших и сложных проектах, где много асинхронных потоков, RxJS даёт ощутимые преимущества

Есть и минусы. Порог входа выше, а дебажить поначалу больно: в стектрейсе сплошные внутренности RxJS. Выручает оператор `tap`, им можно подсмотреть, что идет по потоку, и ничего не сломать

## Как работают эпики (epics)?

Эпик - это функция: (action$, state$) => action$.pipe(...). Она принимает поток входящих экшенов и возвращает поток новых экшенов. Внутри мы используем операторы RxJS для обработки этих потоков

Для фильтрации экшенов лучше использовать оператор `ofType` из redux-observable - он более выразительный и читабельный, чем обычный `filter`

```ts
import { ofType } from 'redux-observable';

action$.pipe(
  ofType(UserActionTypes.GET_USER_REQUEST),
  // ...
);
```

## Пример эпика с использованием ofType, from и экшен-креаторов

```ts
import { ofType } from 'redux-observable';
import { catchError, from, map, mergeMap, of } from 'rxjs';

// Предпочитаю хранить в actions.ts
const userActions = {
  getUserRequest: (userId): GetUserRequestAction => ({ type: UserActionTypes.GET_USER_REQUEST, payload: { userId } }),
  getUserSuccess: (user): GetUserSuccessAction => ({ type: UserActionTypes.GET_USER_SUCCESS, payload: user }),
  getUserFailure: (error): GetUserFailureAction => ({ type: UserActionTypes.GET_USER_FAILURE, payload: error }),
};

// Предпочитаю хранить в epics.ts
const getUserEpic = (action$) =>
  action$.pipe(
    ofType(UserActionTypes.GET_USER_REQUEST),
    mergeMap(action =>
      from(getUser(action.payload.userId)).pipe(
        map(user => userActions.getUserSuccess(user)),
        catchError(error => of(userActions.getUserFailure(error.message)))
      )
    )
  );
```

Обрати внимание, где стоит `catchError`: внутри вложенного потока. Если вынести его наружу, после первой же ошибки эпик завершится и перестанет слушать экшены

## Операторы RxJS: mergeMap, switchMap, concatMap и exhaustMap

Эти операторы помогают управлять вложенными потоками (например, запросами). Выбор оператора зависит от логики обработки параллельных или последовательных действий

Краткое описание и примеры использования:

- mergeMap - запускает все внутренние потоки параллельно и объединяет их результаты. Хорошо подходит, когда нужно обрабатывать все запросы независимо и одновременно
- switchMap - отписывается от предыдущего внутреннего потока при новом событии. Отлично подходит для поиска или автодополнения, где важен только последний запрос
- concatMap - запускает внутренние потоки последовательно, ожидая завершения предыдущего. Используется, когда порядок важен и запросы не должны накладываться
- exhaustMap - игнорирует новые события, если предыдущий поток ещё не завершён. Подходит для предотвращения повторных запросов, пока предыдущий в работе

```ts
// mergeMap - параллельные запросы
const getUsersEpic = (action$) =>
  action$.pipe(
    ofType(UsersActionTypes.GET_USERS_REQUEST),
    mergeMap(() => {
      // Хорошим тоном считаю вынести запрос отдельно
      const req = from(getUsersApi());

      return req.pipe(
        map(users => usersActions.success(users)),
        catchError(error => of(usersActions.failure(error.message)))
      )
    })
  );

// switchMap - старый ответ игнорируем, подходит для поиска
const searchEpic = (action$) =>
  action$.pipe(
    ofType(SearchActionTypes.SEARCH_QUERY_CHANGED),
    switchMap(action => {
      const req = from(searchApi(action.payload.query));

      return req.pipe(
        map(results => searchActions.success(results)),
        catchError(error => of(searchActions.failure(error.message)))
      )
    })
  );

// concatMap - последовательное выполнение запросов
const saveOrderEpic = (action$) =>
  action$.pipe(
    ofType(SaveActionTypes.SAVE_ORDER_REQUEST),
    concatMap(action => {
      const req = from(saveOrderApi(action.payload));

      return req.pipe(
        map(response => saveOrderActions.success(response)),
        catchError(error => of(saveOrderActions.failure(error.message)))
      )
    })
  );

// exhaustMap - игнорирует новые запросы, пока предыдущий не завершён
const loginEpic = (action$) =>
  action$.pipe(
    ofType(LoginActionTypes.LOGIN_REQUEST),
    exhaustMap(action => {
      const req = from(loginApi(action.payload));

      return req.pipe(
        map(response => loginActions.success(response)),
        catchError(error => of(loginActions.failure(error.message)))
      )
    })
  );
```

## switchMap и настоящая отмена

Промис отменить нельзя. Поэтому `switchMap` вместе с `from(searchApi())` просто не слушает старый ответ, а сам запрос идет до конца. Для экрана разницы нет, а сервер работает зря

Чтобы запрос правда оборвался, возьми `fromFetch`. Он сам вызывает `abort`, когда от него отписались:

```ts
import { catchError, map, of, switchMap } from 'rxjs';
import { fromFetch } from 'rxjs/fetch';

const searchEpic = (action$) =>
  action$.pipe(
    ofType(SearchActionTypes.SEARCH_QUERY_CHANGED),
    switchMap(({ payload }) =>
      fromFetch(`/api/search?q=${encodeURIComponent(payload.query)}`, {
        selector: (response) => {
          if (!response.ok) throw new Error(`Сервер ответил ${response.status}`);

          return response.json();
        },
      }).pipe(
        map(results => searchActions.success(results)),
        catchError(error => of(searchActions.failure(error.message)))
      )
    )
  );
```

С `concatMap` и `exhaustMap` такого вопроса нет, они ничего не отменяют

## Почему так удобнее и правильнее?

Преимущества подхода с асинхронными функциями и экшен-креаторами:

- Код становится чище и легче читается, так как логика запросов вынесена и не смешивается с потоком событий
- Экшен-креаторы обеспечивают единую структуру экшенов с понятным payload, что упрощает поддержку и тестирование
- Использование `from` позволяет легко конвертировать промисы в Observable, сохраняя преимущества RxJS
- Оператор `ofType` улучшает семантику и уменьшает шаблонный код
- Такой подход хорошо типизируется и масштабируется в больших проектах

## Личный опыт и советы

Когда я начал использовать Redux Observable с таким подходом, сразу почувствовал, что код стал более модульным и удобным для поддержки. Особенно понравилось, что можно легко комбинировать разные потоки и управлять сложной асинхронной логикой без лишних флагов и состояний

Если ты новичок в RxJS, советую начать с базовых операторов - map, filter, switchMap - и постепенно переходить к более сложным. Это инвестиция, которая окупится при работе с большими проектами
