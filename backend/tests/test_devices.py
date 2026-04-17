import pytest


@pytest.mark.asyncio
async def test_list_devices_success(api_client, auth_headers):
    response = await api_client.get("/devices", headers=auth_headers)
    assert response.status_code == 200
    devices = response.json()
    assert isinstance(devices, list)
    assert len(devices) >= 1


@pytest.mark.asyncio
async def test_list_devices_unauthorized(api_client, bad_headers):
    response = await api_client.get("/devices", headers=bad_headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_device_by_id(api_client, auth_headers):
    response = await api_client.get("/devices/light_living_room", headers=auth_headers)
    assert response.status_code == 200
    device = response.json()
    assert device["id"] == "light_living_room"
    assert device["device_type"] == "light"


@pytest.mark.asyncio
async def test_get_nonexistent_device(api_client, auth_headers):
    response = await api_client.get("/devices/does_not_exist", headers=auth_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_toggle_device(api_client, auth_headers):
    before = await api_client.get("/devices/light_bedroom", headers=auth_headers)
    original_state = before.json()["state"]["is_on"]

    toggle = await api_client.post(
        "/devices/light_bedroom/toggle", headers=auth_headers
    )
    assert toggle.status_code == 200
    toggled = toggle.json()
    assert toggled["is_on"] != original_state


@pytest.mark.asyncio
async def test_toggle_nonexistent_device(api_client, auth_headers):
    response = await api_client.post(
        "/devices/phantom_device/toggle", headers=auth_headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_energy_snapshot(api_client, auth_headers):
    response = await api_client.get("/energy", headers=auth_headers)
    assert response.status_code == 200
    snapshot = response.json()
    assert "total_power_kw" in snapshot
    assert "devices_on" in snapshot
    assert "breakdown" in snapshot
    assert isinstance(snapshot["breakdown"], list)


@pytest.mark.asyncio
async def test_health_endpoint(api_client):
    response = await api_client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_fan_device_exists(api_client, auth_headers):
    response = await api_client.get("/devices/fan_living_room", headers=auth_headers)
    assert response.status_code == 200
    device = response.json()
    assert device["device_type"] == "fan"
    assert device["state"]["fan_speed"] is not None


@pytest.mark.asyncio
async def test_temperature_sensor_has_reading(api_client, auth_headers):
    response = await api_client.get(
        "/devices/sensor_temperature_kitchen", headers=auth_headers
    )
    assert response.status_code == 200
    device = response.json()
    assert device["device_type"] == "temperature_sensor"
    assert device["state"]["temperature_celsius"] is not None
