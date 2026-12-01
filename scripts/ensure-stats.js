// The video reads data/stats.json. Start from the example if it is missing.
const fs = require("fs");
const path = require("path");
const dir = path.join(__dirname, "..", "data");
const target = path.join(dir, "stats.json");
if (!fs.existsSync(target)) fs.copyFileSync(path.join(dir, "stats.example.json"), target);
