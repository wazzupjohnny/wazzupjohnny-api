## Введение

В этой статье я подробно расскажу о создании компонента, который оживляет текст с помощью физического движка Matter.js. Компонент позволяет превратить слова в интерактивные объекты, которые можно бросать, вращать и наблюдать за их поведением, создавая эффект антистресса и живого интерфейса

## Основная идея и задачи

Изначально эффект нормально работал только на десктопе, и многие просили мобильную версию, где слова можно не только видеть, но и бросать пальцем. Основная задача - обеспечить плавный, отзывчивый и адаптивный компонент, который работает на любых устройствах и поддерживает разные способы запуска эффекта

### Почему Matter.js?

Matter.js - это популярный 2D-физический движок на JavaScript, который отлично подходит для моделирования гравитации, столкновений и других физических эффектов. Он легко интегрируется с React и обеспечивает хорошую производительность, что критично для мобильных устройств

## Структура компонента MatterBoxV2

Компонент построен с использованием React и хуков

В основе лежат три рефа:

- containerRef - контейнер всего компонента
- textRef - элемент с текстом
- canvasContainerRef - контейнер для канваса, где Matter.js рендерит физику

Каждый навык становится отдельным DOM-элементом и физическим телом

```ts
const containerRef = useRef<HTMLDivElement | null>(null);
const textRef = useRef<HTMLDivElement | null>(null);
const canvasContainerRef = useRef<HTMLDivElement | null>(null);
```

## Заполнение текста и подготовка слов

Массив навыков (content) превращаем в отдельные span, каждому свой цвет и фон:

```tsx
<div ref={textRef}>
  {content.map(({ name, color, backgroundColor }) => (
    <span key={name} className="word" style={{ color, background: backgroundColor }}>
      {name}
    </span>
  ))}
</div>
```

Раньше я собирал тут строку и клал ее в `innerHTML`. Так делать не стоит: если название придет с бэка, вместе с ним может приехать чужой скрипт. JSX текст экранирует сам

## Триггеры запуска эффекта

Компонент поддерживает разные способы запуска анимации: автоматически, по скроллу, клику или наведению. Для скролла используется IntersectionObserver, который запускает эффект при появлении компонента в зоне видимости:

```ts
useEffect(() => {
  if (trigger === 'auto') {
    setEffectStarted(true);
    return;
  }

  if (trigger === 'scroll' && containerRef.current) {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setEffectStarted(true);
          observer.disconnect();
        }
      },
      { threshold: 0.1 },
    );

    observer.observe(containerRef.current);

    return () => observer.disconnect();
  }
}, [trigger]);
```

## Инициализация Matter.js и физика

После запуска эффекта создаётся движок Matter.js с гравитацией, рендером и телами для слов и границ контейнера. Границы (пол, стены, потолок) - статичные объекты, чтобы слова не улетали за пределы. Каждое слово получает физическое тело с размерами, соответствующими его DOM-элементу, и случайной начальной скоростью и угловой скоростью для живости анимации

```ts
const engine = Engine.create();
engine.gravity.y = gravity;

const render = Render.create({
  element: canvasContainerRef.current,
  engine,
  options: {
    width,
    height,
    background: backgroundColor,
    wireframes,
  },
});

const boundaryOptions = { isStatic: true, render: { fillStyle: backgroundColor } };

const floor = Bodies.rectangle(width / 2, height + 25, width, 50, boundaryOptions);
const leftWall = Bodies.rectangle(-25, height / 2, 50, height, boundaryOptions);
const rightWall = Bodies.rectangle(width + 25, height / 2, 50, height, boundaryOptions);
const ceiling = Bodies.rectangle(width / 2, -25, width, 50, boundaryOptions);

const wordSpans = textRef.current.querySelectorAll('.word');

const wordBodies = Array.from(wordSpans).map(elem => {
  const rect = elem.getBoundingClientRect();
  const x = rect.left - containerRect.left + rect.width / 2;
  const y = rect.top - containerRect.top + rect.height / 2;

  const body = Bodies.rectangle(x, y, rect.width, rect.height, {
    restitution: 0.8,
    frictionAir: 0.01,
    friction: 0.2,
    render: { fillStyle: backgroundColor },
  });

  Matter.Body.setVelocity(body, { x: (Math.random() - 0.5) * 5, y: 0 });
  Matter.Body.setAngularVelocity(body, (Math.random() - 0.5) * 0.05);

  return { elem, body };
});
```

Для взаимодействия с пользователем добавлен MouseConstraint, который позволяет "хватать" и "бросать" слова пальцем или мышью:

```ts
const mouse = Mouse.create(containerRef.current);

const mouseConstraint = MouseConstraint.create(engine, {
  mouse,
  constraint: {
    stiffness: mouseConstraintStiffness,
    render: { visible: false },
  },
});

Composite.add(engine.world, [floor, leftWall, rightWall, ceiling, mouseConstraint, ...wordBodies.map(wb => wb.body)]);
```

## Обновление позиций и анимация

В цикле обновления (requestAnimationFrame) двигаем физику и переносим позицию и угол каждого тела на его DOM-элемент:

```ts
const MAX_DELTA = 1000 / 60;

let frameId = 0;
let previousTime = performance.now();

const updateLoop = (time: number) => {
  const delta = Math.min(Math.max(time - previousTime, 0), MAX_DELTA);
  previousTime = time;

  Engine.update(engine, delta);

  wordBodies.forEach(({ body, elem }) => {
    const { x, y } = body.position;
    elem.style.left = `${x}px`;
    elem.style.top = `${y}px`;
    elem.style.transform = `translate(-50%, -50%) rotate(${body.angle}rad)`;
  });

  frameId = requestAnimationFrame(updateLoop);
};

frameId = requestAnimationFrame(updateLoop);
```

Две вещи, на которых легко споткнуться:

- Передавай в `Engine.update` время кадра. Без него движок считает, что прошло 1/60 секунды, и на мониторе 120 Гц слова падают в два раза быстрее
- Не запускай рядом `Runner`. Он тоже двигает движок, и физика будет считаться дважды

## Очистка ресурсов

При размонтировании компонента останавливаем цикл и рендер, а потом чистим мир Matter.js:

```ts
return () => {
  cancelAnimationFrame(frameId);
  Render.stop(render);
  render.canvas.remove();

  Composite.clear(engine.world, false);
  Engine.clear(engine);
};
```

Про `cancelAnimationFrame` забыть проще всего. Компонента уже нет, а цикл крутится дальше и держит в памяти все слова

## Обработка пользовательских триггеров

Для триггеров click и hover добавлены обработчики, которые запускают эффект при взаимодействии пользователя:

```tsx
const handleTrigger = () => {
  if (!effectStarted && (trigger === 'click' || trigger === 'hover')) {
    setEffectStarted(true);
  }
};

<div
  onClick={trigger === 'click' ? handleTrigger : undefined}
  onMouseEnter={trigger === 'hover' ? handleTrigger : undefined}
  ref={containerRef}
  className="falling-text-container"
>
  {/* ... */}
</div>
```

## Заключение

Разработанный компонент MatterBoxV2 - отличный пример того, как можно сочетать React и физические движки для создания живых, интерактивных UI-компонентов. Несмотря на сложности с синхронизацией DOM и физики, оптимизацией и адаптацией под мобильные устройства, результат получился увлекательным и полезным
