// A small museum API with two classic resource-hungry structures (test fixture for EcoBudget).
import http from 'node:http';
import { DatabaseSync } from 'node:sqlite';

const db = new DatabaseSync(':memory:');
db.exec(`CREATE TABLE works (id INTEGER PRIMARY KEY, title TEXT, room_id INTEGER);
         CREATE TABLE rooms (id INTEGER PRIMARY KEY, name TEXT);`);
for (let r = 1; r <= 7; r++) db.prepare('INSERT INTO rooms VALUES (?, ?)').run(r, `Salle ${r}`);
for (let i = 1; i <= 60; i++) db.prepare('INSERT INTO works VALUES (?, ?, ?)').run(i, `Œuvre ${i}`, (i % 7) + 1);

function listWorks() {
  const works = db.prepare('SELECT id, title, room_id FROM works ORDER BY id').all();
  // one query per work to get its room
  return works.map((w) => ({ ...w, room: db.prepare('SELECT name FROM rooms WHERE id = ?').get(w.room_id).name }));
}

function csv() {
  let out = '';
  for (const w of listWorks()) out += `${w.id};${w.title};${w.room}\n`;
  return out;
}

http.createServer((req, res) => {
  if (req.url === '/health') return res.end('ok');
  if (req.url === '/api/works') { res.setHeader('content-type', 'application/json'); return res.end(JSON.stringify(listWorks())); }
  if (req.url === '/api/works.csv') return res.end(csv());
  res.statusCode = 404; res.end();
}).listen(Number(process.env.PORT ?? 3000), process.env.HOST ?? '127.0.0.1');
