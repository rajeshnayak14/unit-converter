"use strict";

// Mirror of backend/conversions.py so the UI converts instantly and
// stays consistent with the API (case-sensitive lowercase unit keys).
const UNITS = {
  length: {
    meter: { factor: 1, label: "meter" },
    kilometer: { factor: 1000, label: "kilometer" },
    centimeter: { factor: 0.01, label: "centimeter" },
    mile: { factor: 1609.344, label: "mile" },
    foot: { factor: 0.3048, label: "foot" },
    inch: { factor: 0.0254, label: "inch" },
  },
  weight: {
    kilogram: { factor: 1, label: "kilogram" },
    gram: { factor: 0.001, label: "gram" },
    pound: { factor: 0.45359237, label: "pound" },
    ounce: { factor: 0.028349523125, label: "ounce" },
  },
  temperature: {
    celsius: { label: "Celsius", absoluteZero: -273.15 },
    fahrenheit: { label: "Fahrenheit", absoluteZero: -459.67 },
    kelvin: { label: "Kelvin", absoluteZero: 0 },
  },
};

const MAX_RECENT = 5;
let recent = [];

const categorySelect = document.getElementById("category");
const valueInput = document.getElementById("value");
const fromSelect = document.getElementById("from");
const toSelect = document.getElementById("to");
const errorEl = document.getElementById("error");
const resultEl = document.getElementById("result");
const recentListEl = document.getElementById("recent");
const form = document.getElementById("converter");

function option(value, label) {
  const el = document.createElement("option");
  el.value = value;
  el.textContent = label;
  return el;
}

function populateUnits(category) {
  const units = UNITS[category];
  fromSelect.innerHTML = "";
  toSelect.innerHTML = "";
  for (const [key, info] of Object.entries(units)) {
    fromSelect.appendChild(option(key, info.label));
    toSelect.appendChild(option(key, info.label));
  }
}

function onCategoryChange() {
  populateUnits(categorySelect.value);
  clearResult();
}

function clearResult() {
  errorEl.textContent = "";
  resultEl.textContent = "";
}

function isValidNumber(text) {
  if (text === null || text.trim() === "") return false;
  return !isNaN(Number(text));
}

function toCelsius(value, unit) {
  if (unit === "celsius") return value;
  if (unit === "fahrenheit") return (value - 32) * (5 / 9);
  if (unit === "kelvin") return value - 273.15;
  throw new Error("unknown temperature unit: " + unit);
}

function fromCelsius(value, unit) {
  if (unit === "celsius") return value;
  if (unit === "fahrenheit") return value * (9 / 5) + 32;
  if (unit === "kelvin") return value + 273.15;
  throw new Error("unknown temperature unit: " + unit);
}

function convertValue(value, category, fromUnit, toUnit) {
  if (category === "temperature") {
    const celsius = toCelsius(value, fromUnit);
    return fromCelsius(celsius, toUnit);
  }
  const fromFactor = UNITS[category][fromUnit].factor;
  const toFactor = UNITS[category][toUnit].factor;
  return value * (fromFactor / toFactor);
}

// Half-up rounding to 4 decimal places, robust against binary floating
// point representation error near the exact halfway case.
function roundHalfUp(value, places) {
  places = places === undefined ? 4 : places;
  const factor = Math.pow(10, places);
  const scaled = value * factor;
  const sign = scaled < 0 ? -1 : 1;
  const absScaled = Math.abs(scaled);
  const floor = Math.floor(absScaled);
  const fraction = absScaled - floor;
  const rounded =
    fraction > 0.5 || Math.abs(fraction - 0.5) < 1e-9 ? floor + 1 : floor;
  return sign * rounded / factor;
}

function formatNumber(num) {
  let str = num.toFixed(4);
  str = str.replace(/0+$/, "").replace(/\.$/, "");
  if (str === "-0") str = "0";
  return str;
}

function addRecent(entry) {
  recent.unshift(entry);
  if (recent.length > MAX_RECENT) recent.pop();
  renderRecent();
}

function renderRecent() {
  recentListEl.innerHTML = "";
  for (const entry of recent) {
    const li = document.createElement("li");
    li.textContent = entry;
    recentListEl.appendChild(li);
  }
}

function showError(message) {
  errorEl.textContent = message;
  resultEl.textContent = "";
}

function handleConvert(event) {
  event.preventDefault();
  clearResult();

  const category = categorySelect.value;
  const fromUnit = fromSelect.value;
  const toUnit = toSelect.value;
  const valueText = valueInput.value;

  if (!isValidNumber(valueText)) {
    showError("Enter a number");
    return;
  }

  const value = Number(valueText);

  if (category === "temperature") {
    const threshold = UNITS.temperature[fromUnit].absoluteZero;
    if (value < threshold) {
      showError("Below absolute zero");
      return;
    }
  }

  const rawResult = convertValue(value, category, fromUnit, toUnit);
  const result = roundHalfUp(rawResult, 4);

  const entry =
    formatNumber(value) +
    " " +
    UNITS[category][fromUnit].label +
    " = " +
    formatNumber(result) +
    " " +
    UNITS[category][toUnit].label;
  resultEl.textContent = entry;
  addRecent(entry);
}

categorySelect.addEventListener("change", onCategoryChange);
form.addEventListener("submit", handleConvert);

populateUnits("length");
renderRecent();
