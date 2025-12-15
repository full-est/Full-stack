import random
import math
from typing import List, Dict, Any
from backend.app import models


def generate_single_elimination_bracket(
        tournament: models.Tournament,
        participants: List[models.Participant],
        seed_type: str = "random"
) -> List[Dict[str, Any]]:
    """
    Генерация сетки для олимпийской системы

    Args:
        tournament: Турнир
        participants: Список подтвержденных участников
        seed_type: Тип посева ("random" или "rating")

    Returns:
        Список словарей с данными для создания матчей
    """
    # Сортируем участников
    if seed_type == "rating":
        participants.sort(key=lambda p: p.rating, reverse=True)
    else:  # random
        random.shuffle(participants)

    # Количество участников
    num_participants = len(participants)

    # Находим ближайшую степень двойки
    next_power_of_two = 2 ** math.ceil(math.log2(num_participants))

    # Количество бай (свободных мест в первом раунде)
    num_byes = next_power_of_two - num_participants

    # Создаем список для первого раунда
    round1_participants = []
    participant_index = 0

    # Распределяем участников с учетом бай
    for i in range(next_power_of_two):
        if i < num_byes:
            # Бай (свободное место)
            round1_participants.append(None)
        else:
            # Участник
            if participant_index < len(participants):
                round1_participants.append(participants[participant_index])
                participant_index += 1

    # Генерируем матчи
    matches = []
    round_number = 1
    match_number = 1

    # Создаем матчи для первого раунда и собираем их в список
    first_round_matches = []
    for i in range(0, len(round1_participants), 2):
        p1 = round1_participants[i]
        p2 = round1_participants[i + 1]

        match_data = {
            "tournament_id": tournament.id,
            "round": round_number,
            "match_number": match_number,
            "bracket": "upper",
            "participant1_id": p1.id if p1 else None,
            "participant2_id": p2.id if p2 else None,
            "score1": 0,
            "score2": 0,
            "winner_id": None,
            "status": "scheduled" if p1 and p2 else "cancelled",  # Используем строки
            "next_match_id": None,
            "next_match_position": None,
            "start_time": None,
            "end_time": None,
            "notes": None
        }

        first_round_matches.append(match_data)
        matches.append(match_data)
        match_number += 1

    # Генерируем последующие раунды с правильными связями
    current_round_matches = first_round_matches
    total_matches_in_round = len(current_round_matches)

    while total_matches_in_round > 1:
        round_number += 1
        next_round_matches = []

        # Создаем матчи для следующего раунда
        for i in range(0, total_matches_in_round, 2):
            # Для каждого нового матча создаем запись
            next_match_data = {
                "tournament_id": tournament.id,
                "round": round_number,
                "match_number": match_number,
                "bracket": "upper",
                "participant1_id": None,
                "participant2_id": None,
                "score1": 0,
                "score2": 0,
                "winner_id": None,
                "status": "scheduled",
                "next_match_id": None,
                "next_match_position": None,
                "start_time": None,
                "end_time": None,
                "notes": None
            }

            # Добавляем в общий список
            matches.append(next_match_data)
            next_round_matches.append({
                "data": next_match_data,
                "index": len(matches) - 1  # Сохраняем индекс в общем списке
            })

            match_number += 1

        # Обновляем связи для матчей текущего раунда
        next_match_index = 0
        for i in range(0, total_matches_in_round, 2):
            if i + 1 < total_matches_in_round:
                # Получаем индексы двух матчей текущего раунда
                match1_index = matches.index(current_round_matches[i])
                match2_index = matches.index(current_round_matches[i + 1])

                # Получаем индекс следующего матча
                next_match_data = next_round_matches[next_match_index]["data"]
                next_match_index_in_list = next_round_matches[next_match_index]["index"]

                # Обновляем связи
                matches[match1_index]["next_match_id"] = None  # Будет установлено после сохранения в БД
                matches[match1_index]["next_match_position"] = 1

                matches[match2_index]["next_match_id"] = None  # Будет установлено после сохранения в БД
                matches[match2_index]["next_match_position"] = 2

                # Сохраняем ссылку на следующий матч (временная)
                matches[match1_index]["_next_match_ref"] = next_match_data
                matches[match2_index]["_next_match_ref"] = next_match_data

                next_match_index += 1

        # Подготавливаемся для следующей итерации
        current_round_matches = [item["data"] for item in next_round_matches]
        total_matches_in_round = len(current_round_matches)

    return matches