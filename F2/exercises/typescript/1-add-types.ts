// TS exercise 1: this file works, but has no types. Add a type to every parameter and
// every function's return value, and an interface for the student objects. No `any`.
// Check:  npx tsc --noEmit     Run:  npx tsx 1-add-types.ts

function average(marks) {
  const total = marks.reduce((sum, m) => sum + m, 0);
  return total / marks.length;
}

function passed(student, passMark) {
  return average(student.marks) >= passMark;
}

const students = [
  { name: "Meera", city: "Kannur", marks: [72, 85, 64] },
  { name: "Vishnu", city: "Kollam", marks: [38, 45, 41] },
];

for (const s of students) {
  console.log(`${s.name} (${s.city}): ${average(s.marks).toFixed(1)} ${passed(s, 50) ? "PASS" : "FAIL"}`);
}
