// compare.mjs
const sales = [45_000, -1, 25_000];
let total = 0;
for (const sale of sales) {
    if (sale > 0) {
        total += sale;
    }
}
console.log(total);
