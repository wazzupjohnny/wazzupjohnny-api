Привет! Хук `useLocalStorage` писал, наверное, каждый. `useState`, внутри `localStorage.getItem`, готово. Работает ровно до того момента, пока в проекте не появится SSR

## Что ломается

```tsx
// ❌ ПЛОХО: на сервере нет localStorage
const [theme, setTheme] = useState(localStorage.getItem('theme') ?? 'light');
```

На сервере упадём сразу: `localStorage is not defined`. Окей, добавляем проверку:

```tsx
// ❌ ТОЖЕ ПЛОХО: сервер и клиент рисуют разное
const [theme, setTheme] = useState(() =>
  typeof window === 'undefined' ? 'light' : (localStorage.getItem('theme') ?? 'light'),
);
```

Ошибка ушла, пришла другая. Сервер отдал HTML со светлой темой, а клиент на первом же рендере хочет тёмную. React видит разницу и ругается на гидратацию

Можно читать значение в `useEffect`. Тогда ошибки нет, но есть лишний рендер, а вторая вкладка про изменения не узнает

## Есть специальный хук

`useSyncExternalStore` придумали для данных, которые живут вне React. А `localStorage` как раз такой. Хук просит три функции:

- `subscribe`: как узнать, что значение поменялось
- `getSnapshot`: какое значение сейчас
- `getServerSnapshot`: что показать на сервере и при гидратации

Третья функция и решает нашу проблему. React сначала рисует то же, что сервер, а потом сам обновляет компонент настоящим значением

## Пишем хук

```ts
import { useCallback, useSyncExternalStore } from 'react';

const listeners = new Set<() => void>();

const subscribe = (listener: () => void) => {
  listeners.add(listener);
  window.addEventListener('storage', listener);

  return () => {
    listeners.delete(listener);
    window.removeEventListener('storage', listener);
  };
};

export const useLocalStorage = (key: string, defaultValue: string) => {
  const value = useSyncExternalStore(
    subscribe,
    () => localStorage.getItem(key) ?? defaultValue,
    () => defaultValue,
  );

  const setValue = useCallback(
    (next: string) => {
      localStorage.setItem(key, next);
      listeners.forEach((listener) => listener());
    },
    [key],
  );

  return [value, setValue] as const;
};
```

Зачем свой `Set`, если есть событие `storage`? Потому что оно приходит только в **другие** вкладки. В той, где ты нажал кнопку, тишина. Поэтому своих подписчиков оповещаем руками

## Ловушка с объектами

Хочется хранить не строку, а объект, и рука тянется написать так:

```ts
// ❌ ПЛОХО: каждый раз новый объект
() => JSON.parse(localStorage.getItem(key) ?? '{}')
```

React сравнивает снапшоты через `Object.is`. `JSON.parse` каждый раз возвращает новый объект, React думает, что данные поменялись, рендерит снова, получает новый объект... Привет, бесконечный цикл

Простое решение: снапшотом оставить строку, а парсить уже после

```ts
const raw = useSyncExternalStore(subscribe, getRaw, getServerRaw);
const value = useMemo(() => JSON.parse(raw) as Settings, [raw]);
```

Строки сравниваются по значению, цикла нет

## Что ещё учесть

- `setItem` может упасть: приватный режим или кончилось место. Оборачиваем в `try/catch`
- В хранилище может лежать мусор от старой версии. `JSON.parse` тоже в `try/catch`
- Ключам лучше давать префикс, чтобы не подраться с чужим кодом

Всё это я в итоге собрал в библиотеку `react-stateful-hooks`, чтобы не копировать хук из проекта в проект. Но разок написать самому полезно: сразу понятно, что внутри

> [Больше про React в моём канале](https://t.me/wazzupjohnny_channel) - Анонсы статей и разборы там :3
