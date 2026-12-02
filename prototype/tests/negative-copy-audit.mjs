import { readFileSync } from "node:fs";
const files = ["../index.html", "../README.md"];
const patterns = [/已接入真实后端/g, /已通过真实测试/g, /真实运行结果(?![^。]*不)/g];
let total = 0;
for (const file of files) {
  const content = readFileSync(new URL(file, import.meta.url), "utf8");
  const count = patterns.reduce((sum, pattern) => sum + (content.match(pattern) || []).length, 0);
  console.log(`${file}: ${count} 处否定式声明匹配`);
  if (count !== 1) process.exitCode = 1;
  total += count;
}
console.log(`总计：${total} 处`);
