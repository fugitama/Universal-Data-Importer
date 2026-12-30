"use strict";
const $ = id => document.getElementById(id);
const source = $("source"), target = $("target"), input = $("input"), result = $("result");
const convert = $("convert"), copy = $("copy"), download = $("download"), file = $("file");
let outputFormat = "", revision = 0;
let examples;
const number = new Intl.NumberFormat("uk-UA", {maximumFractionDigits: 2});

function status(message, type = "") {
  $("status").textContent = message;
  $("status").className = "status" + (type ? " " + type : "");
}

function invalidate() {
  revision++;
  convert.disabled = false;
  result.value = "";
  outputFormat = "";
  copy.disabled = download.disabled = true;
  $("result-size").textContent = "Файл не створено";
  ["count", "total", "average"].forEach(id => $(id).textContent = "—");
  $("source-tag").textContent = source.value.toUpperCase();
  $("target-tag").textContent = target.value.toUpperCase();
  status("Натисніть «Конвертувати», щоб отримати результат.");
}

source.addEventListener("change", invalidate);
target.addEventListener("change", invalidate);
input.addEventListener("input", invalidate);
$("swap").addEventListener("click", () => {
  const oldSource = source.value;
  if (outputFormat) input.value = result.value;
  source.value = target.value;
  target.value = oldSource;
  invalidate();
});
$("clear").addEventListener("click", () => {
  input.value = "";
  file.value = "";
  invalidate();
  input.focus();
});
$("example").addEventListener("click", async () => {
  try {
    if (!examples) {
      const response = await fetch("/api/examples");
      if (!response.ok) throw new Error();
      examples = await response.json();
    }
    input.value = examples[source.value];
    invalidate();
  } catch {
    status("Не вдалося завантажити приклад.", "error");
  }
});
file.addEventListener("change", async () => {
  const selected = file.files[0];
  if (!selected) return;
  try {
    if (selected.size > 1024 * 1024) throw new Error("Максимальний розмір файлу — 1 МіБ.");
    const ext = selected.name.split(".").pop().toLowerCase();
    if (!["csv", "json", "xml"].includes(ext)) throw new Error("Оберіть CSV, JSON або XML.");
    const bytes = await selected.arrayBuffer();
    input.value = new TextDecoder("utf-8", {fatal: true}).decode(bytes);
    source.value = ext;
    if (target.value === ext) target.value = ext === "json" ? "csv" : "json";
    invalidate();
    status("Файл відкрито: " + selected.name);
  } catch (error) {
    status(error.message, "error");
  } finally {
    file.value = "";
  }
});
convert.addEventListener("click", async () => {
  invalidate();
  const current = revision;
  convert.disabled = true;
  status("Конвертація…");
  const output = target.value;
  try {
    const response = await fetch("/api/convert", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({source: source.value, target: output, content: input.value})
    });
    const data = await response.json();
    if (current !== revision) return;
    if (!response.ok) throw new Error(data.error || "Помилка конвертації.");
    result.value = data.result;
    outputFormat = output;
    copy.disabled = download.disabled = false;
    $("count").textContent = data.count;
    $("total").textContent = number.format(data.total);
    $("average").textContent = number.format(data.average);
    $("result-size").textContent = "result." + output;
    status("Готово. Дані успішно конвертовано.", "success");
  } catch (error) {
    if (current === revision) status(error.message || "Помилка з'єднання.", "error");
  } finally {
    if (current === revision) convert.disabled = false;
  }
});
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(result.value);
    status("Результат скопійовано.", "success");
  } catch {
    result.select();
    status("Текст виділено. Скопіюйте його вручну.");
  }
});
download.addEventListener("click", () => {
  if (!outputFormat) return;
  const mime = {csv:"text/csv",json:"application/json",xml:"application/xml"}[outputFormat];
  const url = URL.createObjectURL(new Blob([result.value], {type:mime + ";charset=utf-8"}));
  const a = document.createElement("a");
  a.href = url;
  a.download = "result." + outputFormat;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
