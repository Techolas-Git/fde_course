// The shape of our data. Every recipe in the app must look like this.
export type Diet = "veg" | "vegan" | "non-veg";

export interface Recipe {
  id: number;
  name: string;
  diet: Diet;
  minutes: number;
  ingredients: string[];
  spiceLevel?: number; // optional: 1 (mild) to 5 (very hot)
}
