import Greeting from "./Greeting";
import Counter from "./Counter";
import DistrictList from "./DistrictList";
import AddItem from "./AddItem";
import Students from "./Students";

export default function App() {
  return (
    <main>
      <h1>React exercises</h1>
      <section className="card"><h2>1. Greeting</h2><Greeting />{/* add props: name="Divya" city="Thrissur" */}</section>
      <section className="card"><h2>2. Counter</h2><Counter /></section>
      <section className="card"><h2>3. List with keys</h2><DistrictList /></section>
      <section className="card"><h2>4. Add to a list</h2><AddItem /></section>
      <section className="card"><h2>5. Load with useEffect</h2><Students /></section>
    </main>
  );
}
