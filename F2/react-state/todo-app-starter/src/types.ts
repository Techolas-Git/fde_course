// One to-do item. The ready-made backend (F2.05) uses exactly this shape.
export interface Todo {
  id: number;
  title: string;
  done: boolean;
}

export type Filter = "all" | "active" | "done";
