Один компонент упал, а пользователь видит белый экран. Весь. Вместе с меню, корзиной и всем, что работало

React делает это специально: сломанный интерфейс хуже пустого, вдруг там сумма перевода неправильная. Но пустая страница из-за виджета с погодой это перебор

## Ставим предохранитель

Для этого есть Error Boundary. Это компонент, который ловит ошибку рендера у всех, кто внутри. Пока он пишется только классом, да, в 2025 году)

```tsx
interface ErrorBoundaryProps {
  fallback: ReactNode;
  children: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  override state: ErrorBoundaryState = { hasError: false };

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { hasError: true };
  }

  override componentDidCatch(error: Error, info: ErrorInfo) {
    reportError(error, info.componentStack);
  }

  override render() {
    return this.state.hasError ? this.props.fallback : this.props.children;
  }
}
```

`getDerivedStateFromError` переключает на запасной экран, `componentDidCatch` отправляет ошибку туда, где ты ее увидишь. `reportError` тут твоя функция, например обертка над Sentry

## Куда его ставить

Один на все приложение - минимум. Но тогда падает все равно все, просто красиво

Лучше оборачивать куски, которые живут сами по себе:

```tsx
<Header />
<ErrorBoundary fallback={<p>Рекомендации не загрузились</p>}>
  <Recommendations />
</ErrorBoundary>
<Cart />
```

Рекомендации упали, корзина работает, заказ оформили

## Чего он не поймает

Вот здесь многие удивляются:

- ошибки в `onClick` и других обработчиках
- ошибки в `setTimeout` и промисах
- ошибку в самом Error Boundary

Он видит только то, что сломалось во время рендера и в эффектах. Для запросов нужен обычный `try/catch` и состояние ошибки

```tsx
const handleSave = async () => {
  try {
    await saveProfile(form);
  } catch {
    setErrorMessage('Не сохранилось, попробуй еще раз');
  }
};
```

## Кнопка "Попробовать снова"

Состояние `hasError` само не сбросится. Самый простой способ начать заново - поменять `key`:

```tsx
const [attempt, setAttempt] = useState(0);

<ErrorBoundary
  key={attempt}
  fallback={
    <button onClick={() => setAttempt((value) => value + 1)}>Попробовать снова</button>
  }
>
  <Recommendations />
</ErrorBoundary>;
```

Если писать класс не хочется, есть готовая библиотека `react-error-boundary`, там сброс уже сделан. В Next.js хватит файла `error.tsx` рядом со страницей

И проверь это руками. Кинь `throw new Error('тест')` в компонент и собери прод, в режиме разработки поверх всего вылезает окно с ошибкой и запасной экран легко не заметить
