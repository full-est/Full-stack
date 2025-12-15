import itertools
import random
from typing import List, Dict, Any
from backend.app.models import Tournament, Participant, MatchStatus

def generate_round_robin_matches(
        tournament: Tournament,
        participants: List[Participant],
        seed_type: str = "random"
) -> List[Dict[str, Any]]:
    """
    Генерация матчей для круговой системы
    Каждый играет с каждым по одному разу
    """
    matches = []

    # Создаем все возможные пары
    participant_ids = [p.id for p in participants]
    pairs = list(itertools.combinations(participant_ids, 2))

    # Если нужно посеять, сортируем пары
    if seed_type == "rating":
        # Для круговой системы посев не так важен, но можно отсортировать пары
        participant_dict = {p.id: p for p in participants}
        pairs.sort(key=lambda x: participant_dict[x[0]].rating + participant_dict[x[1]].rating, reverse=True)
    else:
        random.shuffle(pairs)

    # Создаем матчи
    for i, (p1_id, p2_id) in enumerate(pairs, 1):
        match_data = {
            "tournament_id": tournament.id,
            "round": 1,  # В круговой системе обычно один "раунд" или разбиваем на туры
            "match_number": i,
            "bracket": "round_robin",
            "participant1_id": p1_id,
            "participant2_id": p2_id,
            "status": MatchStatus.SCHEDULED.value
        }
        matches.append(match_data)

    return matches


def generate_round_robin_with_rounds(
        tournament: Tournament,
        participants: List[Participant],
        matches_per_round: int = None
) -> List[Dict[str, Any]]:
    """
    Генерация матчей круговой системы с разбивкой по раундам
    """
    matches = []

    participant_ids = [p.id for p in participants]
    n = len(participant_ids)

    # Если нечетное количество, добавляем "виртуального" участника для бай
    if n % 2 == 1:
        participant_ids.append(None)
        n += 1

    # Алгоритм кругового турнира (round-robin scheduling)
    rounds = n - 1
    matches_per_round = n // 2

    for round_num in range(1, rounds + 1):
        # Создаем пары для текущего раунда
        pairs = []

        # Фиксируем первого участника, остальных вращаем
        fixed = participant_ids[0]
        rotated = participant_ids[1:]

        # Вращаем список
        if round_num > 1:
            rotated = rotated[-1:] + rotated[:-1]

        # Создаем пары
        for i in range(matches_per_round):
            p1 = rotated[i]
            p2 = rotated[n - 2 - i]

            # Пропускаем пары с None (бай)
            if p1 is not None and p2 is not None:
                # Для чередования домашних/гостевых
                if round_num % 2 == 1:
                    pairs.append((p1, p2))
                else:
                    pairs.append((p2, p1))

        # Добавляем фиксированного участника
        if fixed is not None and rotated[-1] is not None:
            if round_num % 2 == 1:
                pairs.append((fixed, rotated[-1]))
            else:
                pairs.append((rotated[-1], fixed))

        # Создаем матчи для этого раунда
        for match_num, (p1_id, p2_id) in enumerate(pairs, 1):
            match_data = {
                "tournament_id": tournament.id,
                "round": round_num,
                "match_number": match_num,
                "bracket": "round_robin",
                "participant1_id": p1_id,
                "participant2_id": p2_id,
                "status": MatchStatus.SCHEDULED.value
            }
            matches.append(match_data)

    return matches


def calculate_round_robin_standings(matches: List[Dict]) -> List[Dict]:
    """
    Расчет таблицы для круговой системы
    """
    standings = {}

    for match in matches:
        p1_id = match['participant1_id']
        p2_id = match['participant2_id']
        winner_id = match['winner_id']
        score1 = match.get('score1', 0)
        score2 = match.get('score2', 0)

        # Инициализируем участников если нужно
        for pid in [p1_id, p2_id]:
            if pid and pid not in standings:
                standings[pid] = {
                    'participant_id': pid,
                    'points': 0,
                    'wins': 0,
                    'losses': 0,
                    'draws': 0,
                    'games_played': 0,
                    'score_for': 0,
                    'score_against': 0
                }

        if p1_id and p2_id:  # Если матч не бай
            # Обновляем статистику
            standings[p1_id]['games_played'] += 1
            standings[p2_id]['games_played'] += 1

            standings[p1_id]['score_for'] += score1
            standings[p1_id]['score_against'] += score2
            standings[p2_id]['score_for'] += score2
            standings[p2_id]['score_against'] += score1

            if winner_id == p1_id:
                standings[p1_id]['points'] += 3  # 3 очка за победу
                standings[p1_id]['wins'] += 1
                standings[p2_id]['losses'] += 1
            elif winner_id == p2_id:
                standings[p2_id]['points'] += 3
                standings[p2_id]['wins'] += 1
                standings[p1_id]['losses'] += 1
            else:  # Ничья
                standings[p1_id]['points'] += 1
                standings[p2_id]['points'] += 1
                standings[p1_id]['draws'] += 1
                standings[p2_id]['draws'] += 1

    # Преобразуем в список и сортируем
    standings_list = list(standings.values())
    standings_list.sort(key=lambda x: (
        -x['points'],
        -(x['score_for'] - x['score_against']),  # Разница мячей
        -x['score_for'],  # Забитые мячи
        x['games_played']
    ))

    return standings_list