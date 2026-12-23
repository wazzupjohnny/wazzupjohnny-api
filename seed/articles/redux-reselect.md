При разработке сложных приложений на React важно не только эффективно управлять состоянием, но и обеспечивать производительность. Redux Toolkit и Reselect помогают разработчикам справляться с этими задачами, предлагая мощные инструменты для упрощения работы с состоянием и оптимизации

В данной статье рассмотрим, как использовать Redux Toolkit и Reselect для управления состоянием в React-приложениях. Разобрал, как их использование немного упрощает селекторы и улучшает производительность

## 1. Что такое Redux Toolkit?

Redux Toolkit (RTK) - это официальная надстройка над Redux, которая упрощает процесс настройки и использования Redux. Без RTK, разработка с Redux может быть громоздкой из-за большого количества шаблонного кода, сложной структуры и ручной настройки middleware

Основные преимущества Redux Toolkit:

- Упрощенная настройка хранилища (store)
- Встроенные средства для работы с асинхронными действиями (thunks)
- Инструменты для работы с неизменяемыми данными
- Уменьшение шаблонного кода благодаря функции createSlice

### Установка Redux Toolkit

Установка Redux Toolkit и React-Redux:

```bash
npm install @reduxjs/toolkit react-redux
```

```bash
yarn add @reduxjs/toolkit react-redux
```

> [Redux DevTools](https://github.com/reduxjs/redux-devtools) - Инструмент разработчика для поддержки рабочего процесса разработки Redux

## 2. Основные концепции Redux Toolkit

### 2.1 configureStore

Функция configureStore упрощает настройку хранилища. Она автоматически добавляет middleware для работы с асинхронными запросами и интеграции DevTools

Пример настройки хранилища:

```ts
import { configureStore } from '@reduxjs/toolkit';

import counterReducer from './features/counter/counterSlice';

export const store = configureStore({
  reducer: {
    counter: counterReducer,
  },
});
```

### 2.2 createSlice

Функция createSlice объединяет описание действий (actions) и редьюсеров (reducers), что сокращает количество шаблонного кода

```ts
import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

const counterSlice = createSlice({
  name: 'counter',

  initialState: { value: 0 },

  reducers: {
    increment: (state) => {
      state.value += 1;
    },

    decrement: (state) => {
      state.value -= 1;
    },

    incrementByAmount: (state, action: PayloadAction<number>) => {
      state.value += action.payload;
    },
  },
});

export const { increment, decrement, incrementByAmount } = counterSlice.actions;
```

## 3. Что такое Reselect?

Reselect - это библиотека для создания мемоизированных селекторов. Селекторы - это функции, которые извлекают данные из состояния Redux. Мемоизация предотвращает повторные вычисления, если входные данные не изменились, что повышает производительность приложения

Отдельно ставить его не нужно: `createSelector` уже лежит внутри Redux Toolkit

Преимущества Reselect:

- Мемоизация: Экономит ресурсы, пересчитывая данные только при изменении входных данных
- Композиция селекторов: Позволяет комбинировать селекторы для сложных вычислений
- Улучшение производительности: Особенно полезно при работе с большими наборами данных

## 4. Использование Redux Toolkit и Reselect

Сочетание Redux Toolkit и Reselect для управления состоянием и оптимизации производительности

### 4.1 Настройка хранилища

Настройка хранилища:

```ts
import { configureStore } from '@reduxjs/toolkit';

import tasksReducer from './features/tasks/tasksSlice';

export const store = configureStore({
  reducer: {
    tasks: tasksReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
```

### 4.2 Создание slice для задач

```ts
import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

interface Task {
  id: number;
  title: string;
  completed: boolean;
}

const initialState: Task[] = [
  { id: 1, title: 'Learn Redux', completed: false },
  { id: 2, title: 'Build an app', completed: true },
];

const tasksSlice = createSlice({
  name: 'tasks',

  initialState,

  reducers: {
    addTask: (state, action: PayloadAction<Task>) => {
      state.push(action.payload);
    },

    toggleTask: (state, action: PayloadAction<number>) => {
      const task = state.find((task) => task.id === action.payload);

      if (task) task.completed = !task.completed;
    },
  },
});

export const { addTask, toggleTask } = tasksSlice.actions;
```

### 4.3 Использование Reselect для селекторов

Мемоизированные селекторы для фильтрации задач:

```ts
import { createSelector } from '@reduxjs/toolkit';

import type { RootState } from '@services/Store';

const selectTasks = (state: RootState) => state.tasks;

export const selectCompletedTasks = createSelector(
  [selectTasks], (tasks) => tasks.filter(
    (task) => task.completed)
  );

export const selectIncompleteTasks = createSelector(
  [selectTasks], (tasks) => tasks.filter(
    (task) => !task.completed)
  );
```

## 5. Интеграция в React-компоненты

### 5.1 Подключение к хранилищу

Использую useAppSelector для доступа к данным и useAppDispatch для вызова действий:

```tsx
import { FC } from 'react';

import { useAppSelector, useAppDispatch } from '@services/Store';

import { toggleTask, addTask } from './features/tasks/tasksSlice';
import { selectCompletedTasks, selectIncompleteTasks } from './features/tasks/selectors';

export const TaskList: FC = () => {
  const dispatch = useAppDispatch();
  const completedTasks = useAppSelector(selectCompletedTasks);
  const incompleteTasks = useAppSelector(selectIncompleteTasks);

  return (
    <div>
      <h2>{'Completed Tasks'}</h2>

      <ul>
        {completedTasks.map((task) => (
          <li key={task.id}>
            <button type="button" onClick={() => dispatch(toggleTask(task.id))}>
              {task.title}
            </button>
          </li>
        ))}
      </ul>

      <h2>{'Incomplete Tasks'}</h2>

      <ul>
        {incompleteTasks.map((task) => (
          <li key={task.id}>
            <button type="button" onClick={() => dispatch(toggleTask(task.id))}>
              {task.title}
            </button>
          </li>
        ))}
      </ul>

      <button
        type="button"
        onClick={() =>
          dispatch(addTask({ id: Date.now(), title: 'New Task', completed: false }))
        }
      >
        {'Add Task'}
      </button>
    </div>
  );
};
```

## 6. Оптимизация производительности

### 6.1 Зачем мемоизация?

Селекторы выполняются после каждого экшена, даже если он вообще не про задачи. А `filter` каждый раз возвращает новый массив. `useSelector` видит новую ссылку и ререндерит компонент зря. Reselect отдает прошлый результат, пока `tasks` не поменялись

### 6.2 Сложные селекторы

Селектор с параметром пишется так: второй аргумент достаем отдельной функцией

```ts
export const selectTasksByKeyword = createSelector(
  [selectTasks, (_state: RootState, keyword: string) => keyword],
  (tasks, keyword) => tasks.filter((task) => task.title.includes(keyword))
);

// в компоненте
const tasks = useAppSelector((state) => selectTasksByKeyword(state, keyword));
```

Частая ошибка - сделать функцию, которая внутри вызывает `createSelector`, и дергать ее прямо в `useSelector`. Тогда на каждый вызов создается новый селектор с пустым кешем, и мемоизации просто нет

## Заключение

Использование Redux Toolkit и Reselect упрощает работу с состоянием и улучшает производительность приложения. Redux Toolkit уменьшает объем шаблонного кода, а Reselect обеспечивает оптимизацию благодаря мемоизации. В сочетании эти инструменты предоставляют мощный и удобный способ управления состоянием

Ключевые моменты:

- Redux Toolkit упрощает настройку и использование Redux
- Reselect повышает производительность через мемоизацию селекторов
- Вместе они позволяют строить производительные и масштабируемые приложения
