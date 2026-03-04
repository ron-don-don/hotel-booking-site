import pytest

from service.tests.services import make_signup, make_login, make_delete, make_logout


@pytest.mark.asyncio
async def test_signup(client):
    result = await make_signup(client)
    assert result.status_code == 200


@pytest.mark.asyncio
async def test_login(client):
    await make_signup(client)
    result = await make_login(client)
    assert result.status_code == 200
    assert result.json()["access_token"] is not None


@pytest.mark.asyncio
async def test_double_signup(client):
    await make_signup(client)
    result = await make_signup(client)
    assert result.status_code == 409


@pytest.mark.asyncio
async def test_incorrect_login(client):
    await make_signup(client)
    result = await make_login(client, username="test", password="incorrect password")
    assert result.status_code == 401


@pytest.mark.asyncio
async def test_delete(client):
    result = await make_signup(client)
    result = await make_delete(client, result.json()["access_token"])
    assert result.status_code == 200


@pytest.mark.asyncio
async def test_incorrect_delete(client):
    result = await make_signup(client)
    token: str = result.json()["access_token"]
    fake_token = token.replace("A", "B")
    fake_token = fake_token.replace("C", "D")
    fake_token = fake_token.replace("E", "F")
    fake_token = fake_token.replace("G", "H")
    result = await make_delete(client, fake_token)
    assert result.status_code == 401

@pytest.mark.asyncio
async def test_logout(client):
    result = await make_signup(client)
    token: str = result.json()["access_token"]
    result = await make_logout(client, token)
    assert result.status_code == 200
    result = await make_delete(client, token)
    assert result.status_code == 401