async def test_list_raw_materials_empty(client):
    response = await client.get("/api/v1/warehouse/raw-materials")

    assert response.status_code == 200
    assert response.json() == []
