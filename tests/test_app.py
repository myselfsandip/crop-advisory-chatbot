import pytest
from app import create_app
from content import ADVICE,CROPS,LANGS,TOPICS

@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path/"test.db").test_client()

@pytest.mark.parametrize("code",LANGS)
def test_pages_and_all_outcomes(client,code):
    assert client.get(f"/lang/{code}").status_code==302
    for url in ["/","/chat","/crops","/history","/about"]:
        assert client.get(url).status_code==200
    i=list(LANGS).index(code)
    for crop in CROPS:
        for n,names in enumerate(TOPICS.values()):
            data=client.post("/api/chat",json={"message":names[i],"crop":crop}).get_json()
            assert data["reply"].startswith(ADVICE[crop][n][i])
    assert ADVICE["mustard"][5][i] in client.get("/history").get_data(as_text=True)

@pytest.mark.parametrize("message,crop",[("धान में पीली पत्तियाँ","rice"),("আলু পোকা","potato"),("corn water","maize")])
def test_free_text(client,message,crop):
    data=client.post("/api/chat",json={"message":message}).get_json()
    assert data["crop"]==crop and data["consultation"]

def test_invalid_and_feedback(client):
    assert client.post("/api/chat",data="x").status_code==400
    assert client.post("/api/chat",json={"crop":[1]}).get_json()["crop"] is None
    assert client.post("/api/feedback",json={}).status_code==400
    assert client.post("/api/feedback",json={"consultation":9,"helpful":True}).status_code==404
    record=client.post("/api/chat",json={"message":"wheat pest"}).get_json()["consultation"]
    assert client.post("/api/feedback",json={"consultation":record,"helpful":True}).status_code==200
    assert client.get("/nope").status_code==404
