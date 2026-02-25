async def make_signup(client, username="test", password="test password"):
    return await client.post("/auth/signup", json={"username": username, "password": password})


async def make_login(client, username="test", password="test password"):
    return await client.post("/auth/login", json={"username": username, "password": password})


async def make_delete(client, token):
    return await client.delete("/auth/delete", headers={"Authorization": f"Bearer {token}"})


async def make_logout(client, token):
    return await client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})