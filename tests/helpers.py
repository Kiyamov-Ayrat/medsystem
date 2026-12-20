async def create_client(client, organization_name="organization_test"):
    data = {
        "organization_name": organization_name,
        "director_name": "director_test",
        "address": "address_test",
        "phone": "+0000000",
        "agreements": "agreements_test",
        "comment": "comments_test",
    }

    return await client.post(
        "/api/v1/crm/clients",
        json=data,
    )
