import uuid

import pytest

from service.tests.services import make_create_hotel, make_get_all_hotels, make_get_concrete_hotel, make_update_hotel, \
    make_delete_hotel, make_create_room, make_update_room, make_delete_room


@pytest.mark.asyncio
async def test_get_all_hotels(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    assert result.status_code == 200
    assert result.json()[0]["name"] is not None


@pytest.mark.asyncio
async def test_get_concrete_hotel(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    result = await make_get_concrete_hotel(client, result.json()[0]["id"])
    assert result.status_code == 200
    assert result.json()["name"] is not None


@pytest.mark.asyncio
async def test_update_hotel(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    result = await make_update_hotel(client, result.json()[0]["id"])
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    assert result.json()[0]["rating"] == 2


@pytest.mark.asyncio
async def test_delete_hotel(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    result = await make_delete_hotel(client, result.json()[0]["id"])
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    assert result.json() == []


@pytest.mark.asyncio
async def test_delete_room(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    hotel_id = result.json()[0]["id"]
    result = await make_create_room(client, hotel_id)
    assert result.status_code == 200
    result = await make_get_concrete_hotel(client, hotel_id)
    assert result.json()["rooms"][0]["number"] == 104
    result = await make_delete_room(client, result.json()["rooms"][0]["id"])
    assert result.status_code == 200
    result = await make_get_concrete_hotel(client, hotel_id)
    assert result.json()["rooms"] == []


@pytest.mark.asyncio
async def test_update_room(client):
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    hotel_id = result.json()[0]["id"]
    await make_create_room(client, hotel_id)
    result = await make_get_concrete_hotel(client, hotel_id)
    result = await make_update_room(client, result.json()["rooms"][0]["id"])
    assert result.status_code == 200
    result = await make_get_concrete_hotel(client, hotel_id)
    assert result.json()["rooms"][0]["fine"] == 11
