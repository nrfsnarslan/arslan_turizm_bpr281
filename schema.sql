CREATE TABLE IF NOT EXISTS turlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rota TEXT NOT NULL CHECK (
        rota IN (
            'Bartın – Ankara',
            'Bartın – İstanbul',
            'Bartın – Çanakkale',
            'Bartın – İzmir',
            'Bartın – Muğla',
            'Bartın – Antalya',
            'Bartın – Gaziantep',
            'Bartın – Mardin',
            'Bartın – Samsun',
            'Bartın – Trabzon'
        )
    ),
    kontenjan INTEGER NOT NULL CHECK (kontenjan BETWEEN 15 AND 50),
    normal_ucret REAL NOT NULL CHECK (normal_ucret BETWEEN 1300 AND 5000),
    ogrenci_ucret REAL NOT NULL CHECK (
        ABS(ogrenci_ucret - ROUND(normal_ucret * 0.65, 2)) < 0.000001
    ),
    min_yas INTEGER NOT NULL DEFAULT 18 CHECK (min_yas = 18),
    max_yas INTEGER NOT NULL DEFAULT 55 CHECK (max_yas = 55),
    kalkis_tarihi TEXT NOT NULL,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
