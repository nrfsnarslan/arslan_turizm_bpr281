import pytest

from app import create_app, seed_sample_tours
from db import init_db


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "test_arslan_turizm.db"


@pytest.fixture
def app(database_path):
    test_app = create_app(
        {
            "TESTING": True,
            "DATABASE": database_path,
        }
    )
    init_db(database_path)
    return test_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def valid_tour():
    return {
        "rota": "Bartın – Ankara",
        "kontenjan": 30,
        "normal_ucret": 1500,
        "kalkis_tarihi": "2027-01-15",
    }


def assert_json_error(response, status_code):
    assert response.status_code == status_code
    assert response.is_json
    assert isinstance(response.json, dict)
    assert set(response.json) == {"hata"}
    assert response.json["hata"]


def test_t1_empty_tour_list_returns_empty_array(client):
    response = client.get("/api/turlar")

    assert response.status_code == 200
    assert response.is_json
    assert response.json == []


def test_t2_create_tour_returns_all_fields_and_student_discount(client, valid_tour):
    response = client.post("/api/turlar", json=valid_tour)

    assert response.status_code == 201
    assert response.is_json
    tour = response.json
    assert set(tour) == {
        "id",
        "rota",
        "kontenjan",
        "normal_ucret",
        "ogrenci_ucret",
        "min_yas",
        "max_yas",
        "kalkis_tarihi",
        "olusturma",
    }
    assert tour["id"] == 1
    assert tour["rota"] == "Bartın – Ankara"
    assert tour["kontenjan"] == 30
    assert tour["normal_ucret"] == 1500.0
    assert tour["ogrenci_ucret"] == 975.0
    assert tour["min_yas"] == 18
    assert tour["max_yas"] == 55
    assert tour["kalkis_tarihi"] == "2027-01-15"
    assert tour["olusturma"]


def test_t3_missing_required_route_returns_json_400(client, valid_tour):
    payload = {key: value for key, value in valid_tour.items() if key != "rota"}

    assert_json_error(client.post("/api/turlar", json=payload), 400)


def test_t4_unknown_tour_returns_json_404(client):
    assert_json_error(client.get("/api/turlar/9999"), 404)


def test_t5_update_recalculates_student_price_visible_in_get(client, valid_tour):
    created = client.post("/api/turlar", json=valid_tour)
    tour_id = created.json["id"]

    updated = client.put(
        f"/api/turlar/{tour_id}",
        json={
            **valid_tour,
            "kontenjan": 35,
            "normal_ucret": 2000,
        },
    )
    fetched = client.get(f"/api/turlar/{tour_id}")

    assert updated.status_code == 200
    assert fetched.status_code == 200
    assert fetched.json["kontenjan"] == 35
    assert fetched.json["normal_ucret"] == 2000.0
    assert fetched.json["ogrenci_ucret"] == 1300.0


def test_t6_delete_removes_tour(client, valid_tour):
    created = client.post("/api/turlar", json=valid_tour)
    tour_id = created.json["id"]

    deleted = client.delete(f"/api/turlar/{tour_id}")
    fetched = client.get(f"/api/turlar/{tour_id}")

    assert deleted.status_code == 204
    assert_json_error(fetched, 404)


def test_t7_search_is_case_insensitive_and_empty_query_returns_all(
    client, valid_tour
):
    client.post("/api/turlar", json=valid_tour)
    client.post(
        "/api/turlar",
        json={
            **valid_tour,
            "rota": "Bartın – İstanbul",
        },
    )
    client.post(
        "/api/turlar",
        json={
            **valid_tour,
            "rota": "Bartın – Samsun",
        },
    )

    matched = client.get("/api/turlar?q=aNkArA")
    all_tours = client.get("/api/turlar?q=")

    assert matched.status_code == 200
    assert [tour["rota"] for tour in matched.json] == ["Bartın – Ankara"]
    assert all_tours.status_code == 200
    assert len(all_tours.json) == 3


def test_t8_data_persists_after_app_is_recreated(database_path, valid_tour):
    first_app = create_app({"TESTING": True, "DATABASE": database_path})
    init_db(database_path)
    with first_app.test_client() as first_client:
        created = first_client.post("/api/turlar", json=valid_tour)
        assert created.status_code == 201
        tour_id = created.json["id"]

    restarted_app = create_app({"TESTING": True, "DATABASE": database_path})
    with restarted_app.test_client() as restarted_client:
        response = restarted_client.get("/api/turlar")
        persisted_tour = restarted_client.get(f"/api/turlar/{tour_id}")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["id"] == tour_id
    assert persisted_tour.status_code == 200
    assert persisted_tour.json["rota"] == valid_tour["rota"]


def test_t9_malformed_json_returns_400(client):
    response = client.post(
        "/api/turlar",
        data='{"rota":',
        content_type="application/json",
    )

    assert_json_error(response, 400)


def test_t10_root_returns_api_name_and_endpoint_list(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.is_json
    assert response.json["ad"] == "Arslan Turizm REST API"
    endpoints = {
        (endpoint["method"], endpoint["path"])
        for endpoint in response.json["endpointler"]
    }
    assert endpoints == {
        ("GET", "/"),
        ("GET", "/api/turlar"),
        ("GET", "/api/turlar/<id>"),
        ("POST", "/api/turlar"),
        ("PUT", "/api/turlar/<id>"),
        ("DELETE", "/api/turlar/<id>"),
    }


@pytest.mark.parametrize("capacity", [14, 51])
def test_capacity_outside_allowed_range_returns_400(client, valid_tour, capacity):
    response = client.post(
        "/api/turlar",
        json={**valid_tour, "kontenjan": capacity},
    )

    assert_json_error(response, 400)


@pytest.mark.parametrize("price", [1299, 5001])
def test_price_outside_allowed_range_returns_400(client, valid_tour, price):
    response = client.post(
        "/api/turlar",
        json={**valid_tour, "normal_ucret": price},
    )

    assert_json_error(response, 400)


@pytest.mark.parametrize(
    ("field", "value"),
    [("min_yas", 17), ("min_yas", 19), ("max_yas", 54), ("max_yas", 56)],
)
def test_age_limits_other_than_18_and_55_return_400(
    client, valid_tour, field, value
):
    response = client.post(
        "/api/turlar",
        json={**valid_tour, field: value},
    )

    assert_json_error(response, 400)


def test_route_outside_allowed_list_returns_400(client, valid_tour):
    response = client.post(
        "/api/turlar",
        json={**valid_tour, "rota": "Bartın – Bursa"},
    )

    assert_json_error(response, 400)


def test_non_json_content_type_returns_400(client, valid_tour):
    response = client.post(
        "/api/turlar",
        data='{"rota": "Bartın – Ankara"}',
        content_type="text/plain",
    )

    assert_json_error(response, 400)


def test_sample_seed_uses_unique_prices_capacities_and_fixed_age_limits(
    client, database_path
):
    assert seed_sample_tours(database_path) == 10
    assert seed_sample_tours(database_path) == 0

    response = client.get("/api/turlar")
    tours = response.json
    prices = {tour["rota"]: tour["normal_ucret"] for tour in tours}
    capacities = [tour["kontenjan"] for tour in tours]

    assert response.status_code == 200
    assert prices == {
        "Bartın – Ankara": 1650.0,
        "Bartın – İstanbul": 2300.0,
        "Bartın – Çanakkale": 2850.0,
        "Bartın – İzmir": 3250.0,
        "Bartın – Muğla": 4250.0,
        "Bartın – Antalya": 3950.0,
        "Bartın – Gaziantep": 4650.0,
        "Bartın – Mardin": 4850.0,
        "Bartın – Samsun": 2050.0,
        "Bartın – Trabzon": 3450.0,
    }
    assert len(set(capacities)) == 10
    assert all(15 <= capacity <= 50 for capacity in capacities)
    assert all(tour["min_yas"] == 18 and tour["max_yas"] == 55 for tour in tours)
    assert all(
        tour["ogrenci_ucret"] == round(tour["normal_ucret"] * 0.65, 2)
        for tour in tours
    )
