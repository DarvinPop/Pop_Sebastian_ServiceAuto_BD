from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


def actualizeaza_profiluri(db):
    with db:
        db.execute('BEGIN IMMEDIATE')
        vehicule = db.execute("""
            SELECT p.id_autovehicul, COUNT(*) AS vizite, ROUND(AVG(d.total), 2) AS cost_mediu
            FROM Programare p JOIN V_DevizProgramare d ON d.id_programare = p.id_programare
            WHERE p.status = 'finalizata'
            GROUP BY p.id_autovehicul ORDER BY p.id_autovehicul
        """).fetchall()
        date = [(v['vizite'], v['cost_mediu']) for v in vehicule]
        db.execute('DELETE FROM ProfilVehicul')
        if len(set(date)) < 3:
            return 0

        date_scalate = StandardScaler().fit_transform(date)
        model = KMeans(n_clusters=3, n_init=10, random_state=42)
        with threadpool_limits(limits=1):
            grupuri = model.fit_predict(date_scalate)
        ordine = sorted(range(3), key=lambda i: model.cluster_centers_[i][1])
        etichete = dict(zip(ordine, ['Cost mediu mai mic', 'Cost mediu intermediar',
                                   'Cost mediu mai mare']))
        db.executemany(
            'INSERT INTO ProfilVehicul VALUES (?, ?, ?, ?)',
            [(v['id_autovehicul'], etichete[grup], v['vizite'], v['cost_mediu'])
             for v, grup in zip(vehicule, grupuri)]
        )
    return len(vehicule)
