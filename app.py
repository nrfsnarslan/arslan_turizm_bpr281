"""JSON-only Flask API for Arslan Turizm tours."""

import os
import sqlite3
from typing import Any

from flask import Flask, current_app, jsonify, request
from werkzeug.exceptions import HTTPException

from db import db_connection, init_db


VALID_ROUTES = (
    "Bartın – Ankara",
    "Bartın – İstanbul",
    "Bartın – Çanakkale",
    "Bartın – İzmir",
    "Bartın – Muğla",
    "Bartın – Antalya",
    "Bartın – Gaziantep",
    "Bartın – Mardin",
    "Bartın – Samsun",
    "Bartın – Trabzon",
)

SAMPLE_TOURS = (
    {"rota": "Bartın – Ankara", "kontenjan": 20, "normal_ucret": 1650, "kalkis_tarihi": "2027-01-15"},
    {"rota": "Bartın – İstanbul", "kontenjan": 24, "normal_ucret": 2300, "kalkis_tarihi": "2027-01-22"},
    {"rota": "Bartın – Çanakkale", "kontenjan": 22, "normal_ucret": 2850, "kalkis_tarihi": "2027-02-05"},
    {"rota": "Bartın – İzmir", "kontenjan": 28, "normal_ucret": 3250, "kalkis_tarihi": "2027-02-12"},
    {"rota": "Bartın – Muğla", "kontenjan": 32, "normal_ucret": 4250, "kalkis_tarihi": "2027-02-19"},
    {"rota": "Bartın – Antalya", "kontenjan": 30, "normal_ucret": 3950, "kalkis_tarihi": "2027-03-05"},
    {"rota": "Bartın – Gaziantep", "kontenjan": 18, "normal_ucret": 4650, "kalkis_tarihi": "2027-03-12"},
    {"rota": "Bartın – Mardin", "kontenjan": 16, "normal_ucret": 4850, "kalkis_tarihi": "2027-03-19"},
    {"rota": "Bartın – Samsun", "kontenjan": 26, "normal_ucret": 2050, "kalkis_tarihi": "2027-04-02"},
    {"rota": "Bartın – Trabzon", "kontenjan": 34, "normal_ucret": 3450, "kalkis_tarihi": "2027-04-09"},
)

REQUIRED_FIELDS = ("rota", "kontenjan", "normal_ucret", "kalkis_tarihi")


class ValidationError(Exception):
    """Raised when a client-provided field fails validation."""


def _database_path() -> str | os.PathLike[str] | None:
    return current_app.config.get("DATABASE")


def _tour_dict(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def _search_lower(value: str) -> str:
    return value.translate(str.maketrans({"İ": "i", "ı": "i"})).casefold()


def _request_data() -> dict[str, Any]:
    if request.mimetype != "application/json":
        raise ValidationError("İstek Content-Type başlığı application/json olmalıdır.")

    try:
        data = request.get_json()
    except HTTPException as error:
        raise ValidationError("İstek gövdesi geçerli JSON olmalıdır.") from error

    if not isinstance(data, dict):
        raise ValidationError("JSON gövdesi bir nesne olmalıdır.")

    for field in REQUIRED_FIELDS:
        value = data.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValidationError(f"'{field}' alanı zorunludur ve boş olamaz.")

    route = data["rota"]
    if not isinstance(route, str) or route not in VALID_ROUTES:
        raise ValidationError("'rota' izin verilen 10 rotadan biri olmalıdır.")

    capacity = data["kontenjan"]
    if isinstance(capacity, bool) or not isinstance(capacity, int):
        raise ValidationError("'kontenjan' tam sayı olmalıdır.")
    if not 15 <= capacity <= 50:
        raise ValidationError("'kontenjan' 15 ile 50 arasında olmalıdır.")

    price = data["normal_ucret"]
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ValidationError("'normal_ucret' sayısal olmalıdır.")
    if not 1300 <= price <= 5000:
        raise ValidationError("'normal_ucret' 1300 ile 5000 arasında olmalıdır.")

    for field, expected in (("min_yas", 18), ("max_yas", 55)):
        if field in data:
            value = data[field]
            if isinstance(value, bool) or value != expected:
                raise ValidationError(f"'{field}' değeri {expected} olmalıdır.")

    departure_date = data["kalkis_tarihi"]
    if not isinstance(departure_date, str) or not departure_date.strip():
        raise ValidationError("'kalkis_tarihi' boş olmayan bir metin olmalıdır.")

    return {
        "rota": route,
        "kontenjan": capacity,
        "normal_ucret": price,
        "ogrenci_ucret": round(price * 0.65, 2),
        "min_yas": 18,
        "max_yas": 55,
        "kalkis_tarihi": departure_date.strip(),
    }


def seed_sample_tours(db_path: str | os.PathLike[str] | None = None) -> int:
    """Insert the sample tours only when the selected database has no tours."""
    init_db(db_path)
    with db_connection(db_path) as connection:
        existing = connection.execute("SELECT COUNT(*) FROM turlar").fetchone()[0]
        if existing:
            return 0

        connection.executemany(
            """
            INSERT INTO turlar (
                rota, kontenjan, normal_ucret, ogrenci_ucret,
                min_yas, max_yas, kalkis_tarihi
            ) VALUES (?, ?, ?, ?, 18, 55, ?)
            """,
            [
                (
                    tour["rota"],
                    tour["kontenjan"],
                    tour["normal_ucret"],
                    round(tour["normal_ucret"] * 0.65, 2),
                    tour["kalkis_tarihi"],
                )
                for tour in SAMPLE_TOURS
            ],
        )
    return len(SAMPLE_TOURS)


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("ARSLAN_TURIZM_DB_PATH"),
    )
    if test_config:
        app.config.update(test_config)

    @app.before_request
    def ensure_database() -> None:
        init_db(_database_path())

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        messages = {
            400: "Geçersiz istek.",
            404: "İstenen kaynak bulunamadı.",
            405: "Bu HTTP metodu desteklenmiyor.",
        }
        return jsonify(hata=messages.get(error.code, error.description)), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        current_app.logger.exception("Beklenmeyen API hatası")
        return jsonify(hata="Beklenmeyen bir sunucu hatası oluştu."), 500

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        return jsonify(hata=str(error)), 400

    @app.get("/")
    def index():
        return jsonify(
            ad="Arslan Turizm REST API",
            aciklama="Bartın çıkışlı kültür ve gezi turlarını yöneten JSON API.",
            endpointler=[
                {"method": "GET", "path": "/"},
                {"method": "GET", "path": "/api/turlar"},
                {"method": "GET", "path": "/api/turlar/<id>"},
                {"method": "POST", "path": "/api/turlar"},
                {"method": "PUT", "path": "/api/turlar/<id>"},
                {"method": "DELETE", "path": "/api/turlar/<id>"},
            ],
        )

    @app.get("/api/turlar")
    def list_tours():
        query = request.args.get("q", "")
        with db_connection(_database_path()) as connection:
            if query:
                connection.create_function("LOWER", 1, _search_lower)
                rows = connection.execute(
                    "SELECT * FROM turlar WHERE LOWER(rota) LIKE ? ORDER BY id",
                    (f"%{_search_lower(query)}%",),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM turlar ORDER BY id"
                ).fetchall()
        return jsonify([_tour_dict(row) for row in rows])

    @app.get("/api/turlar/<int:tour_id>")
    def get_tour(tour_id: int):
        with db_connection(_database_path()) as connection:
            row = connection.execute(
                "SELECT * FROM turlar WHERE id = ?", (tour_id,)
            ).fetchone()
        if row is None:
            return jsonify(hata="Tur bulunamadı."), 404
        return jsonify(_tour_dict(row))

    @app.post("/api/turlar")
    def create_tour():
        data = _request_data()
        with db_connection(_database_path()) as connection:
            cursor = connection.execute(
                """
                INSERT INTO turlar (
                    rota, kontenjan, normal_ucret, ogrenci_ucret,
                    min_yas, max_yas, kalkis_tarihi
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["rota"],
                    data["kontenjan"],
                    data["normal_ucret"],
                    data["ogrenci_ucret"],
                    data["min_yas"],
                    data["max_yas"],
                    data["kalkis_tarihi"],
                ),
            )
            row = connection.execute(
                "SELECT * FROM turlar WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return jsonify(_tour_dict(row)), 201

    @app.put("/api/turlar/<int:tour_id>")
    def update_tour(tour_id: int):
        data = _request_data()
        with db_connection(_database_path()) as connection:
            existing = connection.execute(
                "SELECT id FROM turlar WHERE id = ?", (tour_id,)
            ).fetchone()
            if existing is None:
                return jsonify(hata="Tur bulunamadı."), 404

            connection.execute(
                """
                UPDATE turlar
                SET rota = ?, kontenjan = ?, normal_ucret = ?,
                    ogrenci_ucret = ?, min_yas = ?, max_yas = ?,
                    kalkis_tarihi = ?
                WHERE id = ?
                """,
                (
                    data["rota"],
                    data["kontenjan"],
                    data["normal_ucret"],
                    data["ogrenci_ucret"],
                    data["min_yas"],
                    data["max_yas"],
                    data["kalkis_tarihi"],
                    tour_id,
                ),
            )
            row = connection.execute(
                "SELECT * FROM turlar WHERE id = ?", (tour_id,)
            ).fetchone()
        return jsonify(_tour_dict(row))

    @app.delete("/api/turlar/<int:tour_id>")
    def delete_tour(tour_id: int):
        with db_connection(_database_path()) as connection:
            cursor = connection.execute(
                "DELETE FROM turlar WHERE id = ?", (tour_id,)
            )
            if cursor.rowcount == 0:
                return jsonify(hata="Tur bulunamadı."), 404
        return "", 204

    return app


app = create_app()


if __name__ == "__main__":
    init_db(app.config["DATABASE"])
    seed_sample_tours(app.config["DATABASE"])
    app.run(host="0.0.0.0", port=8000, debug=True)
