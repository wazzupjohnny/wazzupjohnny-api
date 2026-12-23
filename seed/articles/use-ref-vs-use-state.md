Оба хука что-то хранят между рендерами. Разница в одном: `useState` просит React перерисовать экран, `useRef` молчит. Из-за этой мелочи и получаются все баги

## Проверь себя

```tsx
const Counter = () => {
  const count = useRef(0);

  return (
    <button onClick={() => { count.current += 1; }}>
      Нажали: {count.current}
    </button>
  );
};
```

Что будет на кнопке после пяти кликов? Ноль. Внутри рефа честная пятерка, но React никто не сказал, что пора рисовать

Самое неприятное, что если родитель вдруг перерендерится, цифра скакнет сразу на 5. Поди потом найди такое

## Простое правило

Значение видно на экране - `useState`. Нужно только коду - `useRef`

## Где реф хорош

Таймер. Показывать его id незачем, а остановить надо:

```tsx
const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

const stop = () => {
  if (timerRef.current === null) return;

  clearInterval(timerRef.current);
  timerRef.current = null;
};

const start = () => {
  stop(); // двойной клик не запустит два таймера
  timerRef.current = setInterval(() => setSeconds((value) => value + 1), 1000);
};
```

Доступ к элементу. Поставить фокус, прокрутить, измерить:

```tsx
const inputRef = useRef<HTMLInputElement>(null);

return (
  <>
    <input ref={inputRef} />
    <button onClick={() => inputRef.current?.focus()}>Поставить фокус</button>
  </>
);
```

Экземпляр чужой библиотеки: карта, график, физический движок. React про него знать не должен, а нам он нужен, чтобы потом корректно удалить

## Не читай реф в рендере

```tsx
// ❌ ПЛОХО
const isFirstRender = useRef(true);

if (isFirstRender.current) {
  isFirstRender.current = false;
}
```

React может вызвать компонент дважды, может начать рендер и бросить. В StrictMode он специально это делает, чтобы такие места вылезли. Читай и меняй рефы в обработчиках и эффектах, там все предсказуемо

## Когда стейт лишний

Бывает и наоборот. Координаты мыши при перетаскивании через `useState` дают рендер на каждое движение. Если элемент один, можно держать позицию в рефе и двигать его через `style.transform`. React отдыхает, движение плавное

Но начинать лучше все равно со стейта. Переходи на реф, если увидел в Profiler, что рендеры мешают
