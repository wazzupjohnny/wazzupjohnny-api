Поле поиска кажется задачей на пять минут. Повесил `onChange`, дернул API, показал список. А потом кто-то печатает быстро на плохом интернете и видит результаты не от того слова

## Откуда берется чужой ответ

Пользователь набрал "rea", потом "react". Ушло два запроса. Второй вернулся быстрее, показали его. Следом долетел первый и перезаписал список. В поле "react", а на экране результаты для "rea"

```tsx
// ❌ ПЛОХО: кто последний ответил, тот и прав
useEffect(() => {
  fetch(`/api/search?q=${query}`)
    .then((response) => response.json())
    .then(setResults);
}, [query]);
```

Называется это гонкой запросов. На локалке ее почти не поймать, там все отвечает за пару миллисекунд. Включи в DevTools медленную сеть и попечатай

## Дебаунс помогает, но не лечит

Первое, что приходит в голову - дебаунс. Ждем, пока человек перестанет печатать, и только тогда идем на сервер

```ts
const useDebouncedValue = <T,>(value: T, delay: number) => {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);

    return () => clearTimeout(timer);
  }, [value, delay]);

  return debounced;
};
```

Запросов станет меньше, серверу полегчает. Но гонка никуда не делась: сделал паузу, ушел первый запрос, допечатал, ушел второй. Дальше как повезет

## Отменяем старый запрос

У `fetch` для этого есть `AbortController`

```tsx
// ✅ ХОРОШО
const debouncedQuery = useDebouncedValue(query, 300);

useEffect(() => {
  const controller = new AbortController();

  const search = async () => {
    try {
      const response = await fetch(
        `/api/search?q=${encodeURIComponent(debouncedQuery)}`,
        { signal: controller.signal },
      );

      if (!response.ok) throw new Error(`Сервер ответил ${response.status}`);

      setResults(await response.json());
      setError(null);
    } catch (error) {
      if (controller.signal.aborted) return; // сами отменили, все ок

      setError('Поиск не сработал');
    }
  };

  void search();

  return () => controller.abort();
}, [debouncedQuery]);
```

Когда `debouncedQuery` меняется, React сначала вызывает функцию очистки от прошлого эффекта. Она отменяет старый запрос, и он уже ничего не перезапишет

Заодно тут `encodeURIComponent`. Без него поиск по "C&A" уедет на сервер как "C", потому что `&` в адресе начинает новый параметр

## Сколько миллисекунд ставить

Обычно хватает 300. Если поставить 100, запросы полетят почти на каждую букву, а на 800 уже кажется, что все зависло

И не дебаунсь само поле! Текст в инпуте должен появляться сразу, ждет только запрос

## Можно ли не писать это руками

Можно. RTK Query и TanStack Query сами следят, чтобы на экране был ответ для текущего ключа. Дебаунс все равно остается на тебе, а вот с гонкой возиться не придется

Но разок собрать руками стоит, потом проще понимать, за что именно ты благодарен библиотеке :3
