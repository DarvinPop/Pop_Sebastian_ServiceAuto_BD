CREATE TABLE IF NOT EXISTS ProfilVehicul (
    id_autovehicul INTEGER PRIMARY KEY,
    profil TEXT NOT NULL,
    numar_programari INTEGER NOT NULL,
    cost_mediu REAL NOT NULL,
    FOREIGN KEY (id_autovehicul) REFERENCES Autovehicul(id_autovehicul) ON DELETE CASCADE
);
