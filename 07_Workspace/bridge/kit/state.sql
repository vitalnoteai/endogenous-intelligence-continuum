-- Local, single project. All values in one simulated target domain.
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, rev INTEGER NOT NULL, active INTEGER NOT NULL, intent TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, run TEXT REFERENCES runs(id), kind TEXT NOT NULL, body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS results(run TEXT REFERENCES runs(id), rev INTEGER, body TEXT, PRIMARY KEY(run,rev));
CREATE TABLE IF NOT EXISTS targets(id TEXT PRIMARY KEY, version INTEGER NOT NULL, holder TEXT);
CREATE TABLE IF NOT EXISTS effects(id TEXT PRIMARY KEY, run TEXT REFERENCES runs(id), rev INTEGER, target TEXT REFERENCES targets(id), version INTEGER, forecast REAL, grant_id TEXT, phase TEXT, receipt TEXT);
CREATE TABLE IF NOT EXISTS watch(effect TEXT PRIMARY KEY REFERENCES effects(id), owner TEXT NOT NULL, due INTEGER NOT NULL, state TEXT);
CREATE TABLE IF NOT EXISTS readings(effect TEXT REFERENCES effects(id), sensor TEXT, ver INTEGER, value REAL, PRIMARY KEY(effect,sensor,ver));
CREATE TABLE IF NOT EXISTS disputes(effect TEXT REFERENCES effects(id), sensor TEXT, ver INTEGER, value REAL, UNIQUE(effect,sensor,ver,value));
CREATE TABLE IF NOT EXISTS quarantine(effect TEXT, sensor TEXT, ver INTEGER, value REAL);
CREATE TABLE IF NOT EXISTS facts(scope TEXT, source TEXT, value TEXT, active INTEGER, PRIMARY KEY(scope,source));
