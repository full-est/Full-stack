import random
from typing import List, Dict, Any, Tuple
from backend.app import models


class SwissSystem:
    def __init__(self, tournament: models.Tournament):
        self.tournament = tournament
        self.rounds = []
        self.standings = []

    def generate_first_round(self, participants: List[models.Participant], seed_type: str = "rating") -> List[
        Dict[str, Any]]:
        """
        Генерация первого раунда по швейцарской системе
        """
        # Сортируем по рейтингу
        if seed_type == "rating":
            sorted_participants = sorted(participants, key=lambda p: p.rating, reverse=True)
        else:
            sorted_participants = participants.copy()
            random.shuffle(sorted_participants)

        matches = []
        num_participants = len(sorted_participants)

        # Если нечетное количество, один участник получает бай
        has_bye = num_participants % 2 == 1

        if has_bye:
            # Последний участник по рейтингу получает бай
            bye_participant = sorted_participants.pop()

        # Разбиваем на пары: 1 vs средний, 2 vs средний+1, и т.д.
        half = len(sorted_participants) // 2
        top_half = sorted_participants[:half]
        bottom_half = sorted_participants[half:]

        for i, (p1, p2) in enumerate(zip(top_half, bottom_half), 1):
            match_data = {
                "tournament_id": self.tournament.id,
                "round": 1,
                "match_number": i,
                "bracket": "swiss",
                "participant1_id": p1.id,
                "participant2_id": p2.id,
                "status": models.MatchStatus.SCHEDULED.value
            }
            matches.append(match_data)

        # Если был бай, создаем матч с бай
        if has_bye:
            match_data = {
                "tournament_id": self.tournament.id,
                "round": 1,
                "match_number": len(matches) + 1,
                "bracket": "swiss",
                "participant1_id": bye_participant.id,
                "participant2_id": None,  # Бай
                "status": models.MatchStatus.CANCELLED.value
            }
            matches.append(match_data)

        return matches

    def generate_next_round(
            self,
            participants: List[models.Participant],
            previous_results: List[Dict],
            current_round: int
    ) -> List[Dict[str, Any]]:
        """
        Генерация следующего раунда швейцарской системы

        Args:
            participants: Все участники турнира
            previous_results: Результаты предыдущих раундов
            current_round: Номер текущего раунда
        """
        # Рассчитываем текущие очки для каждого участника
        standings = self.calculate_standings(participants, previous_results)

        # Сортируем участников по очкам, потом по рейтингу
        sorted_standings = sorted(
            standings,
            key=lambda x: (-x['points'], -x['buchholz'], -x['rating'])
        )

        matches = []
        paired = set()
        match_number = 1

        # Пытаемся создать пары участников с одинаковыми или близкими очками
        for i, player1 in enumerate(sorted_standings):
            if player1['participant_id'] in paired:
                continue

            # Ищем противника с такими же очками, с которым еще не играл
            opponent_found = False
            for j, player2 in enumerate(sorted_standings[i + 1:], i + 1):
                if (player2['participant_id'] not in paired and
                        not self.have_played_before(player1['participant_id'], player2['participant_id'],
                                                    previous_results)):

                    # Проверяем разницу в очках (не более 1 очка в идеале)
                    if abs(player1['points'] - player2['points']) <= 1:
                        match_data = {
                            "tournament_id": self.tournament.id,
                            "round": current_round,
                            "match_number": match_number,
                            "bracket": "swiss",
                            "participant1_id": player1['participant_id'],
                            "participant2_id": player2['participant_id'],
                            "status": models.MatchStatus.SCHEDULED.value
                        }
                        matches.append(match_data)

                        paired.add(player1['participant_id'])
                        paired.add(player2['participant_id'])
                        opponent_found = True
                        match_number += 1
                        break

            # Если не нашли подходящего противника, ищем любого
            if not opponent_found:
                for j, player2 in enumerate(sorted_standings[i + 1:], i + 1):
                    if (player2['participant_id'] not in paired and
                            not self.have_played_before(player1['participant_id'], player2['participant_id'],
                                                        previous_results)):
                        match_data = {
                            "tournament_id": self.tournament.id,
                            "round": current_round,
                            "match_number": match_number,
                            "bracket": "swiss",
                            "participant1_id": player1['participant_id'],
                            "participant2_id": player2['participant_id'],
                            "status": models.MatchStatus.SCHEDULED.value
                        }
                        matches.append(match_data)

                        paired.add(player1['participant_id'])
                        paired.add(player2['participant_id'])
                        match_number += 1
                        break

        # Если остался нечетный участник, даем ему бай
        unpaired = [p for p in sorted_standings if p['participant_id'] not in paired]
        if unpaired:
            player = unpaired[0]
            match_data = {
                "tournament_id": self.tournament.id,
                "round": current_round,
                "match_number": match_number,
                "bracket": "swiss",
                "participant1_id": player['participant_id'],
                "participant2_id": None,  # Бай
                "status": models.MatchStatus.CANCELLED.value
            }
            matches.append(match_data)

        return matches

    def calculate_standings(self, participants: List[models.Participant], results: List[Dict]) -> List[Dict]:
        """
        Расчет текущего положения участников
        """
        standings = []

        for participant in participants:
            participant_results = [
                r for r in results
                if r['participant1_id'] == participant.id or r['participant2_id'] == participant.id
            ]

            points = 0
            wins = 0
            losses = 0
            draws = 0

            for result in participant_results:
                if result['winner_id'] == participant.id:
                    points += 1  # За победу
                    wins += 1
                elif result['winner_id'] is None and (result['score1'] == result['score2']):
                    points += 0.5  # За ничью
                    draws += 1
                else:
                    losses += 1

            # Buchholz коэффициент (сумма очков противников)
            buchholz = 0
            for result in participant_results:
                if result['participant1_id'] == participant.id and result['participant2_id']:
                    opponent_id = result['participant2_id']
                elif result['participant2_id'] == participant.id and result['participant1_id']:
                    opponent_id = result['participant1_id']
                else:
                    continue

                # Находим очки противника
                opponent_results = [r for r in results
                                    if r['participant1_id'] == opponent_id or r['participant2_id'] == opponent_id]
                opponent_points = sum(
                    1 for r in opponent_results if r['winner_id'] == opponent_id
                ) + sum(
                    0.5 for r in opponent_results
                    if r['winner_id'] is None and (r['score1'] == r['score2'])
                )
                buchholz += opponent_points

            standings.append({
                "participant_id": participant.id,
                "points": points,
                "wins": wins,
                "losses": losses,
                "draws": draws,
                "buchholz": buchholz,
                "rating": participant.rating
            })

        return standings

    def have_played_before(self, p1_id: int, p2_id: int, previous_results: List[Dict]) -> bool:
        """
        Проверяет, играли ли участники друг с другом ранее
        """
        for result in previous_results:
            if ((result['participant1_id'] == p1_id and result['participant2_id'] == p2_id) or
                    (result['participant1_id'] == p2_id and result['participant2_id'] == p1_id)):
                return True
        return False