import random
import math
from typing import List, Dict, Any
from backend.app import models


def generate_double_elimination_bracket(
        tournament: models.Tournament,
        participants: List[models.Participant],
        seed_type: str = "random"
) -> List[Dict[str, Any]]:
    """
    Генерация сетки для двойного выбывания (рабочая версия)
    """
    # Сортируем участников
    if seed_type == "rating":
        participants.sort(key=lambda p: p.rating, reverse=True)
    else:
        random.shuffle(participants)

    num_participants = len(participants)

    # Определяем структуру турнира
    if num_participants <= 4:
        bracket_structure = get_bracket_structure(4)
    elif num_participants <= 8:
        bracket_structure = get_bracket_structure(8)
    elif num_participants <= 16:
        bracket_structure = get_bracket_structure(16)
    else:
        bracket_structure = get_bracket_structure(32)

    # Выравниваем до нужного размера
    target_size = bracket_structure["size"]
    num_byes = target_size - num_participants

    # Распределяем участников по слотам
    slots = []
    for i in range(target_size):
        if i < num_byes:
            slots.append(None)  # Бай
        else:
            idx = i - num_byes
            slots.append(participants[idx].id if idx < len(participants) else None)

    matches = []
    match_counter = 1

    # === ВЕРХНЯЯ СЕТКА ===
    upper_rounds = bracket_structure["upper_rounds"]

    # Создаем матчи для каждого раунда верхней сетки
    for round_num in range(1, upper_rounds + 1):
        matches_in_round = target_size // (2 ** (round_num - 1))

        for match_in_round in range(1, matches_in_round + 1):
            match_data = create_match_template(
                tournament_id=tournament.id,
                round_num=round_num,
                match_number=match_counter,
                bracket="upper"
            )

            # Для первого раунда устанавливаем участников из слотов
            if round_num == 1:
                slot1_idx = (match_in_round - 1) * 2
                slot2_idx = slot1_idx + 1

                if slot1_idx < len(slots):
                    match_data["participant1_id"] = slots[slot1_idx]

                if slot2_idx < len(slots):
                    match_data["participant2_id"] = slots[slot2_idx]

                # Обработка бая
                if not match_data["participant1_id"] or not match_data["participant2_id"]:
                    match_data["status"] = "cancelled"
                    # Автоматический победитель при бае
                    if match_data["participant1_id"]:
                        match_data["winner_id"] = match_data["participant1_id"]
                    elif match_data["participant2_id"]:
                        match_data["winner_id"] = match_data["participant2_id"]

            # Сохраняем временный ID для связей
            match_data["_temp_id"] = f"U{round_num}_{match_in_round}"

            matches.append(match_data)
            match_counter += 1

    # === НИЖНЯЯ СЕТКА ===
    lower_rounds = bracket_structure["lower_rounds"]
    lower_start_round = upper_rounds + 1

    # Создаем матчи для каждого раунда нижней сетки
    for round_num in range(1, lower_rounds + 1):
        # Определяем количество матчей в этом раунде нижней сетки
        matches_in_round = get_lower_round_matches(target_size, round_num)

        for match_in_round in range(1, matches_in_round + 1):
            match_data = create_match_template(
                tournament_id=tournament.id,
                round_num=lower_start_round + round_num - 1,
                match_number=match_counter,
                bracket="lower"
            )

            # Временный ID для связей
            match_data["_temp_id"] = f"L{round_num}_{match_in_round}"

            matches.append(match_data)
            match_counter += 1

    # === ФИНАЛЬНЫЕ МАТЧИ ===
    # Гранд-финал
    grand_final_round = lower_start_round + lower_rounds
    grand_final = create_match_template(
        tournament_id=tournament.id,
        round_num=grand_final_round,
        match_number=match_counter,
        bracket="final"
    )
    grand_final["_temp_id"] = "GF"
    matches.append(grand_final)
    match_counter += 1

    # Возможный решающий матч
    reset_final = create_match_template(
        tournament_id=tournament.id,
        round_num=grand_final_round + 1,
        match_number=match_counter,
        bracket="final_reset"
    )
    reset_final["_temp_id"] = "RF"
    matches.append(reset_final)

    # === УСТАНАВЛИВАЕМ СВЯЗИ МЕЖДУ МАТЧАМИ ===
    setup_match_connections(matches, target_size, upper_rounds, lower_rounds)

    # Удаляем временные поля
    for match in matches:
        match.pop("_temp_id", None)
        match.pop("_next_temp_id", None)

    return matches


def get_bracket_structure(size: int) -> Dict:
    """Возвращает структуру турнира для заданного размера"""
    structures = {
        4: {
            "size": 4,
            "upper_rounds": 2,
            "lower_rounds": 2,
            "total_matches": 7  # 3 верх + 3 ниж + 1 финал
        },
        8: {
            "size": 8,
            "upper_rounds": 3,
            "lower_rounds": 4,
            "total_matches": 15  # 7 верх + 7 ниж + 1 финал
        },
        16: {
            "size": 16,
            "upper_rounds": 4,
            "lower_rounds": 7,
            "total_matches": 31  # 15 верх + 15 ниж + 1 финал
        },
        32: {
            "size": 32,
            "upper_rounds": 5,
            "lower_rounds": 9,
            "total_matches": 63  # 31 верх + 31 ниж + 1 финал
        }
    }
    return structures[size]


def get_lower_round_matches(total_size: int, lower_round_num: int) -> int:
    """Возвращает количество матчей в раунде нижней сетки"""
    # Это стандартная формула для double elimination
    if lower_round_num == 1:
        return total_size // 2  # Первый раунд: половина от общего количества
    elif lower_round_num == 2:
        return total_size // 4  # Второй раунд: четверть
    else:
        # Для последующих раундов количество уменьшается вдвое
        return max(1, total_size // (2 ** (lower_round_num + 1)))


def create_match_template(
        tournament_id: int,
        round_num: int,
        match_number: int,
        bracket: str
) -> Dict[str, Any]:
    """Создает шаблон матча"""
    return {
        "tournament_id": tournament_id,
        "round": round_num,
        "match_number": match_number,
        "bracket": bracket,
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
        "notes": None,
        "_temp_id": None,
        "_next_temp_id": None  # Временная ссылка на следующий матч
    }


def setup_match_connections(
        matches: List[Dict],
        total_size: int,
        upper_rounds: int,
        lower_rounds: int
) -> None:
    """Устанавливает связи между матчами"""
    # Создаем словарь для быстрого поиска матчей по временному ID
    match_dict = {match["_temp_id"]: match for match in matches if match.get("_temp_id")}

    # === СВЯЗИ В ВЕРХНЕЙ СЕТКЕ ===
    for round_num in range(1, upper_rounds):
        matches_in_round = total_size // (2 ** (round_num - 1))

        for match_in_round in range(1, matches_in_round + 1):
            current_match_id = f"U{round_num}_{match_in_round}"

            if current_match_id in match_dict:
                current_match = match_dict[current_match_id]

                # Определяем следующий матч
                next_match_in_round = (match_in_round + 1) // 2
                next_match_id = f"U{round_num + 1}_{next_match_in_round}"

                if next_match_id in match_dict:
                    current_match["_next_temp_id"] = next_match_id
                    # Устанавливаем позицию (1 для нечетных, 2 для четных)
                    current_match["next_match_position"] = 1 if match_in_round % 2 == 1 else 2

    # === СВЯЗИ В НИЖНЕЙ СЕТКЕ ===
    for round_num in range(1, lower_rounds):
        matches_in_round = get_lower_round_matches(total_size, round_num)
        next_matches_in_round = get_lower_round_matches(total_size, round_num + 1)

        for match_in_round in range(1, matches_in_round + 1):
            current_match_id = f"L{round_num}_{match_in_round}"

            if current_match_id in match_dict:
                current_match = match_dict[current_match_id]

                # Определяем следующий матч (если есть)
                if match_in_round <= next_matches_in_round:
                    next_match_id = f"L{round_num + 1}_{match_in_round}"

                    if next_match_id in match_dict:
                        current_match["_next_temp_id"] = next_match_id
                        current_match["next_match_position"] = 1

    # === СВЯЗИ МЕЖДУ СЕТКАМИ ===
    # Проигравшие из верхней сетки попадают в нижнюю

    # Первый раунд нижней: проигравшие из первого раунда верхней
    upper_round1_matches = [m for m in matches if m.get("_temp_id", "").startswith("U1_")]
    lower_round1_matches = [m for m in matches if m.get("_temp_id", "").startswith("L1_")]

    for i, upper_match in enumerate(upper_round1_matches):
        if i < len(lower_round1_matches):
            upper_match["_next_loser_temp_id"] = lower_round1_matches[i]["_temp_id"]

    # Проигравшие из второго раунда верхней попадают во второй раунд нижней
    if upper_rounds >= 2:
        upper_round2_matches = [m for m in matches if m.get("_temp_id", "").startswith("U2_")]
        lower_round2_matches = [m for m in matches if m.get("_temp_id", "").startswith("L2_")]

        for i, upper_match in enumerate(upper_round2_matches):
            if i < len(lower_round2_matches):
                upper_match["_next_loser_temp_id"] = lower_round2_matches[i]["_temp_id"]

    # === СВЯЗИ С ФИНАЛАМИ ===
    # Победитель верхней сетки -> Гранд-финал (позиция 1)
    final_upper_match_id = f"U{upper_rounds}_1"
    if final_upper_match_id in match_dict:
        match_dict[final_upper_match_id]["_next_temp_id"] = "GF"
        match_dict[final_upper_match_id]["next_match_position"] = 1

    # Победитель нижней сетки -> Гранд-финал (позиция 2)
    final_lower_match_id = f"L{lower_rounds}_1"
    if final_lower_match_id in match_dict:
        match_dict[final_lower_match_id]["_next_temp_id"] = "GF"
        match_dict[final_lower_match_id]["next_match_position"] = 2

    # Гранд-финал -> Решающий матч (если нужно)
    if "GF" in match_dict:
        match_dict["GF"]["_next_temp_id"] = "RF"
        match_dict["GF"]["next_match_position"] = 1