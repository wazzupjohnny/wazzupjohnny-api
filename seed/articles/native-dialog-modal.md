Сколько библиотек нужно для модалки? Ноль. В браузере уже есть `<dialog>`, и он умеет то, что руками писать долго и скучно

- закрывается по Esc
- не пускает Tab на страницу под собой
- возвращает фокус туда, откуда его открыли
- лежит поверх всего без `z-index`

## Самый простой вариант

```html
<button id="open">Удалить</button>

<dialog id="confirm" aria-labelledby="confirm-title">
  <h2 id="confirm-title">Точно удалить?</h2>
  <form method="dialog">
    <button value="cancel">Отмена</button>
    <button value="delete">Удалить</button>
  </form>
</dialog>
```

```js
const dialog = document.querySelector('#confirm');

document.querySelector('#open').addEventListener('click', () => dialog.showModal());

dialog.addEventListener('close', () => {
  if (dialog.returnValue === 'delete') removeItem();

  dialog.returnValue = '';
});
```

Обрати внимание на `method="dialog"`. Форма никуда не отправляется, просто закрывает окно и кладет `value` нажатой кнопки в `returnValue`. А сбрасываем его потому, что после Esc там осталось бы значение с прошлого раза

## Открывать нужно через showModal

У `dialog` есть еще метод `show()` и атрибут `open`. С ними окно просто появится на странице: ни затемнения, ни ловушки для фокуса. Если модалка ведет себя странно, первым делом проверь это место

## В React

```tsx
interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  children: ReactNode;
}

export const Modal = ({ isOpen, onClose, children }: ModalProps) => {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;

    if (!dialog) return;

    if (isOpen && !dialog.open) dialog.showModal();
    if (!isOpen && dialog.open) dialog.close();
  }, [isOpen]);

  return (
    <dialog ref={dialogRef} onClose={onClose}>
      {children}
    </dialog>
  );
};
```

`onClose` тут обязателен. По Esc браузер закроет окно сам, и если не сказать об этом родителю, у него останется `isOpen: true`. Второй раз модалка уже не откроется

## Клик по затемнению

Из коробки по клику мимо окно не закрывается. Добавляем:

```tsx
<dialog
  ref={dialogRef}
  onClose={onClose}
  onClick={(event) => {
    if (event.target === event.currentTarget) event.currentTarget.close();
  }}
>
  <div className={styles.content}>{children}</div>
</dialog>
```

Клик по фону приходит на сам `dialog`, а клик по содержимому на вложенный `div`. Отступы поэтому вешаем на `div`, иначе клик по полям окна тоже его закроет

## Стили

```css
dialog {
  padding: 0;
  border: 0;
  border-radius: 1rem;
}

dialog::backdrop {
  background: rgb(0 0 0 / 60%);
}

html:has(dialog:modal) {
  overflow: hidden;
}
```

Последнее правило не дает странице прокручиваться под окном

## Когда брать библиотеку

Если нужны окна в окнах, шторки со свайпом или сложные анимации закрытия, готовое решение сэкономит время. А для "Точно удалить?" хватает того, что уже лежит в браузере :3
