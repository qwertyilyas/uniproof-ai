from __future__ import annotations

import re
from typing import Any

# Transparent keyword indicators, not an AI judgement or proof of competence.
SKILL_INDICATORS: dict[str, tuple[str, ...]] = {
    "Аналитическое мышление": ("анализ", "сравнил", "сравнение", "вывод", "закономер", "причин", "фактор"),
    "Работа с данными": ("данные", "таблиц", "dataset", "excel", "csv", "статист", "диаграм", "график"),
    "Исследовательские навыки": ("исследован", "гипотез", "опрос", "интервью", "источник", "методолог", "литератур"),
    "Коммуникация": ("переговор", "обсужден", "команд", "презентац", "обратная связь", "согласовал"),
    "Управление проектом": ("план", "срок", "бюджет", "задач", "координац", "этап", "риск"),
    "Цифровая грамотность": ("цифров", "инструмент", "программ", "платформ", "автоматизац", "сервис"),
    "Программирование": ("код", "функци", "алгоритм", "python", "javascript", "api", "тест", "разработ"),
    "Презентация результатов": ("презентац", "представил", "визуализац", "слайд", "защит", "демонстрац"),
}

def _sentences(value: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", value) if part.strip()]

def review_skill_evidence(description: str, evidence: str, skills: list[str]) -> dict[str, Any]:
    """Return explainable evidence indicators. Never certify a skill."""
    combined = f"{description}\n{evidence}".lower()
    evidence_sentences = _sentences(evidence)
    results = []
    for skill in skills:
        indicators = SKILL_INDICATORS.get(skill)
        if not indicators:
            results.append({
                "skill": skill,
                "state": "manual_review",
                "matched_indicators": [],
                "evidence_excerpt": None,
                "explanation": "Для этого навыка нет настроенного набора индикаторов. Нужна оценка преподавателя.",
            })
            continue
        matches = [term for term in indicators if term in combined]
        matching_sentence = next(
            (sentence for sentence in evidence_sentences if any(term in sentence.lower() for term in matches)),
            None,
        )
        state = "signals_found" if len(matches) >= 2 else "weak_signal" if matches else "no_clear_signal"
        explanation = {
            "signals_found": "В тексте найдены несколько словесных индикаторов. Проверьте, действительно ли фрагмент подтверждает навык.",
            "weak_signal": "Найден один индикатор. Добавьте конкретный фрагмент или результат работы.",
            "no_clear_signal": "Явных индикаторов не найдено. Это не доказывает отсутствие навыка.",
        }[state]
        results.append({
            "skill": skill,
            "state": state,
            "matched_indicators": matches,
            "evidence_excerpt": matching_sentence,
            "explanation": explanation,
        })

    evidence_length = len(evidence.strip())
    description_length = len(description.strip())
    quality_checks = [
        {
            "id": "description_detail",
            "state": "ok" if description_length >= 80 else "needs_detail",
            "message": "Описание содержит достаточно текста для первичного просмотра." if description_length >= 80 else "Добавьте цель, личный вклад и результат проекта.",
        },
        {
            "id": "evidence_detail",
            "state": "ok" if evidence_length >= 60 else "needs_detail",
            "message": "Предоставлен содержательный фрагмент доказательства." if evidence_length >= 60 else "Добавьте конкретный фрагмент работы, ссылку или измеримый результат.",
        },
    ]
    return {
        "mode": "transparent_rule_based_indicators",
        "summary": "Найдены текстовые индикаторы, а не подтверждение компетенций.",
        "skills": results,
        "quality_checks": quality_checks,
        "review_required": True,
        "limitations": [
            "Это не AI-оценка и не подтверждение навыка.",
            "Совпадение ключевых слов может быть ошибочным или неполным.",
            "Итоговое решение принимает уполномоченный преподаватель после просмотра оригинальной работы.",
        ],
    }
