import pytest

from backend.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_serves_frontend(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_convert_success_example():
    client = app.test_client()
    response = client.get("/api/convert?category=length&from=meter&to=foot&value=10")
    assert response.status_code == 200
    data = response.get_json()
    assert data == {"value": 10, "from": "meter", "to": "foot", "result": 32.8084}


def test_convert_numeric_types(client):
    response = client.get("/api/convert?category=length&from=meter&to=foot&value=10")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data["value"], (int, float))
    assert isinstance(data["result"], (int, float))


def test_temperature_kelvin_zero_to_celsius(client):
    response = client.get("/api/convert?category=temperature&from=kelvin&to=celsius&value=0")
    assert response.status_code == 200
    assert response.get_json()["result"] == -273.15


def test_missing_parameter(client):
    response = client.get("/api/convert?category=length&from=meter&to=foot")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_empty_value(client):
    response = client.get("/api/convert?category=length&from=meter&to=foot&value=")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_non_numeric_value(client):
    response = client.get("/api/convert?category=length&from=meter&to=foot&value=abc")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_unknown_unit(client):
    response = client.get("/api/convert?category=length&from=meter&to=rod&value=10")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_unknown_category(client):
    response = client.get("/api/convert?category=magic&from=meter&to=foot&value=10")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_uppercase_category_rejected(client):
    response = client.get("/api/convert?category=Length&from=meter&to=foot&value=10")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_uppercase_unit_rejected(client):
    response = client.get("/api/convert?category=length&from=Meter&to=foot&value=10")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_temperature_below_absolute_zero(client):
    response = client.get("/api/convert?category=temperature&from=celsius&to=kelvin&value=-300")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_temperature_fahrenheit_below_absolute_zero(client):
    response = client.get("/api/convert?category=temperature&from=fahrenheit&to=celsius&value=-460")
    assert response.status_code == 400
    assert "error" in response.get_json()
