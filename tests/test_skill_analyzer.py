from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_skill_review_returns_transparent_indicators():
    response = client.post("/api/skills/review", json={
        "description": "В проекте я провёл анализ данных и сравнил результаты нескольких периодов.",
        "evidence": "Я подготовил таблицу данных, построил диаграмму и сформулировал выводы по выявленным закономерностям.",
        "skills": ["Аналитическое мышление", "Работа с данными"],
    })
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "transparent_rule_based_indicators"
    assert body["review_required"] is True
    assert body["skills"][0]["state"] == "signals_found"
    assert body["skills"][1]["state"] == "signals_found"
    assert any("не подтверждение" in item.lower() for item in body["limitations"])

def test_skill_review_does_not_infer_missing_skill():
    response = client.post("/api/skills/review", json={
        "description": "Я участвовал в учебном проекте.",
        "evidence": "Выполнил небольшую часть задания.",
        "skills": ["Программирование"],
    })
    assert response.status_code == 200
    assert response.json()["skills"][0]["state"] == "no_clear_signal"

def test_skill_review_handles_unknown_skill_with_manual_review():
    response = client.post("/api/skills/review", json={
        "description": "Описание проекта достаточно подробное для проверки.",
        "evidence": "Фрагмент проекта с конкретными действиями и результатами.",
        "skills": ["Неизвестный навык"],
    })
    assert response.status_code == 200
    assert response.json()["skills"][0]["state"] == "manual_review"

def test_skill_review_validates_payload():
    response = client.post("/api/skills/review", json={
        "description": "x" * 10001,
        "evidence": "some evidence",
        "skills": ["Программирование"],
    })
    assert response.status_code == 422
