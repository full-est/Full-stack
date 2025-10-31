import type { Tournament, Match, User, Application } from '../types'

export const mockUsers: User[] = [
  {
    id: 'mock-user-judge',
    email: 'judge@demo.ru',
    name: 'Демо Судья',
    role: 'judge'
  },
  {
    id: 'mock-user-participant',
    email: 'participant@demo.ru',
    name: 'Демо Участник',
    role: 'participant'
  }
]

export const mockUser: User = mockUsers[0]

export const mockTournaments: Tournament[] = [
  {
    id: 'tournament-1',
    name: 'Чемпионат по теннису',
    format: 'single_elimination',
    description: 'Олимпийская система - проиграл и выбыл',
    date: '2025-11-01T00:00:00Z',
    maxParticipants: 8,
    judgeId: 'mock-user-judge',
    judgeName: 'Иван Судьин',
    status: 'in_progress',
    createdAt: '2025-10-15T00:00:00Z'
  },
  {
    id: 'tournament-2',
    name: 'Турнир по шахматам',
    format: 'double_elimination',
    description: 'Двойное выбывание - две сетки с шансом на реванш',
    date: '2025-11-05T00:00:00Z',
    maxParticipants: 8,
    judgeId: 'mock-user-judge',
    judgeName: 'Мария Организатор',
    status: 'in_progress',
    createdAt: '2025-10-16T00:00:00Z'
  },
  {
    id: 'tournament-3',
    name: 'Открытый турнир по настольному теннису',
    format: 'swiss',
    description: 'Швейцарская система - пары по рейтингу',
    date: '2025-11-10T00:00:00Z',
    maxParticipants: 8,
    judgeId: 'mock-user-judge',
    judgeName: 'Петр Рефери',
    status: 'in_progress',
    createdAt: '2025-10-17T00:00:00Z'
  },
  {
    id: 'tournament-4',
    name: 'Мини-лига по футболу',
    format: 'round_robin',
    description: 'Круговая система - каждый с каждым',
    date: '2025-11-15T00:00:00Z',
    maxParticipants: 6,
    judgeId: 'mock-user-judge',
    judgeName: 'Анна Координатор',
    status: 'in_progress',
    createdAt: '2025-10-18T00:00:00Z'
  },
  {
    id: 'tournament-5',
    name: 'Весенний турнир по бадминтону',
    format: 'single_elimination',
    description: 'Быстрый формат на выбывание',
    date: '2025-12-01T00:00:00Z',
    maxParticipants: 16,
    judgeId: 'mock-user-judge',
    judgeName: 'Сергей Главный',
    status: 'registration',
    createdAt: '2025-10-19T00:00:00Z'
  }
]

// Mock заявки для турниров
export const mockApplications: Application[] = [
  {
    tournamentId: 'tournament-5',
    userId: 'mock-user-participant',
    userName: 'Демо Участник',
    status: 'approved',
    createdAt: '2025-10-20T00:00:00Z'
  },
  {
    tournamentId: 'tournament-5',
    userId: 'user-2',
    userName: 'Игорь Петров',
    status: 'pending',
    createdAt: '2025-10-21T00:00:00Z'
  },
  {
    tournamentId: 'tournament-5',
    userId: 'user-3',
    userName: 'Светлана Сидорова',
    status: 'approved',
    createdAt: '2025-10-22T00:00:00Z'
  }
]

// Mock матчи для Олимпийской системы (8 участников)
export const mockMatchesSingleElimination: Match[] = [
  // Раунд 1 (четвертьфиналы)
  {
    id: 'match-1-1',
    tournamentId: 'tournament-1',
    round: 1,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Алексей Иванов',
    player2Id: 'player-2',
    player2Name: 'Дмитрий Петров',
    score1: 3,
    score2: 1,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-1-2',
    tournamentId: 'tournament-1',
    round: 1,
    bracket: 'main',
    player1Id: 'player-3',
    player1Name: 'Сергей Сидоров',
    player2Id: 'player-4',
    player2Name: 'Михаил Кузнецов',
    score1: 2,
    score2: 3,
    winnerId: 'player-4',
    completed: true
  },
  {
    id: 'match-1-3',
    tournamentId: 'tournament-1',
    round: 1,
    bracket: 'main',
    player1Id: 'player-5',
    player1Name: 'Андрей Смирнов',
    player2Id: 'player-6',
    player2Name: 'Павел Морозов',
    score1: 3,
    score2: 2,
    winnerId: 'player-5',
    completed: true
  },
  {
    id: 'match-1-4',
    tournamentId: 'tournament-1',
    round: 1,
    bracket: 'main',
    player1Id: 'player-7',
    player1Name: 'Владимир Новиков',
    player2Id: 'player-8',
    player2Name: 'Игорь Волков',
    score1: 1,
    score2: 3,
    winnerId: 'player-8',
    completed: true
  },
  // Раунд 2 (полуфиналы)
  {
    id: 'match-2-1',
    tournamentId: 'tournament-1',
    round: 2,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Алексей Иванов',
    player2Id: 'player-4',
    player2Name: 'Михаил Кузнецов',
    score1: 3,
    score2: 0,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-2-2',
    tournamentId: 'tournament-1',
    round: 2,
    bracket: 'main',
    player1Id: 'player-5',
    player1Name: 'Андрей Смирнов',
    player2Id: 'player-8',
    player2Name: 'Игорь Волков',
    score1: 2,
    score2: 1,
    winnerId: 'player-5',
    completed: true
  },
  // Раунд 3 (финал)
  {
    id: 'match-3-1',
    tournamentId: 'tournament-1',
    round: 3,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Алексей Иванов',
    player2Id: 'player-5',
    player2Name: 'Андрей Смирнов',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  }
]

// Mock матчи для Двойного выбывания
export const mockMatchesDoubleElimination: Match[] = [
  // Сетка победителей - Раунд 1
  {
    id: 'match-de-w1-1',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'winners',
    player1Id: 'player-1',
    player1Name: 'Екатерина Белова',
    player2Id: 'player-2',
    player2Name: 'Ольга Чернова',
    score1: 1,
    score2: 0,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-de-w1-2',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'winners',
    player1Id: 'player-3',
    player1Name: 'Наталья Зеленая',
    player2Id: 'player-4',
    player2Name: 'Татьяна Синяя',
    score1: 0,
    score2: 1,
    winnerId: 'player-4',
    completed: true
  },
  {
    id: 'match-de-w1-3',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'winners',
    player1Id: 'player-5',
    player1Name: 'Анна Красная',
    player2Id: 'player-6',
    player2Name: 'Мария Желтая',
    score1: 1,
    score2: 0,
    winnerId: 'player-5',
    completed: true
  },
  {
    id: 'match-de-w1-4',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'winners',
    player1Id: 'player-7',
    player1Name: 'Елена Серая',
    player2Id: 'player-8',
    player2Name: 'Ирина Фиолетовая',
    score1: 1,
    score2: 0,
    winnerId: 'player-7',
    completed: true
  },
  // Сетка победителей - Раунд 2
  {
    id: 'match-de-w2-1',
    tournamentId: 'tournament-2',
    round: 2,
    bracket: 'winners',
    player1Id: 'player-1',
    player1Name: 'Екатерина Белова',
    player2Id: 'player-4',
    player2Name: 'Татьяна Синяя',
    score1: 1,
    score2: 0,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-de-w2-2',
    tournamentId: 'tournament-2',
    round: 2,
    bracket: 'winners',
    player1Id: 'player-5',
    player1Name: 'Анна Красная',
    player2Id: 'player-7',
    player2Name: 'Елена Серая',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  // Сетка проигравших - Раунд 1
  {
    id: 'match-de-l1-1',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'losers',
    player1Id: 'player-2',
    player1Name: 'Ольга Чернова',
    player2Id: 'player-3',
    player2Name: 'Наталья Зеленая',
    score1: 1,
    score2: 0,
    winnerId: 'player-2',
    completed: true
  },
  {
    id: 'match-de-l1-2',
    tournamentId: 'tournament-2',
    round: 1,
    bracket: 'losers',
    player1Id: 'player-6',
    player1Name: 'Мария Желтая',
    player2Id: 'player-8',
    player2Name: 'Ирина Фиолетовая',
    score1: 0,
    score2: 1,
    winnerId: 'player-8',
    completed: true
  },
  // Сетка проигравших - Раунд 2
  {
    id: 'match-de-l2-1',
    tournamentId: 'tournament-2',
    round: 2,
    bracket: 'losers',
    player1Id: 'player-2',
    player1Name: 'Ольга Чернова',
    player2Id: 'player-4',
    player2Name: 'Татьяна Синяя',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  }
]

// Mock матчи для Швейцарской системы
export const mockMatchesSwiss: Match[] = [
  // Раунд 1
  {
    id: 'match-swiss-1-1',
    tournamentId: 'tournament-3',
    round: 1,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Константин Орлов',
    player2Id: 'player-2',
    player2Name: 'Денис Соколов',
    score1: 11,
    score2: 7,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-swiss-1-2',
    tournamentId: 'tournament-3',
    round: 1,
    bracket: 'main',
    player1Id: 'player-3',
    player1Name: 'Роман Ястреб',
    player2Id: 'player-4',
    player2Name: 'Максим Беркут',
    score1: 9,
    score2: 11,
    winnerId: 'player-4',
    completed: true
  },
  {
    id: 'match-swiss-1-3',
    tournamentId: 'tournament-3',
    round: 1,
    bracket: 'main',
    player1Id: 'player-5',
    player1Name: 'Артем Коршун',
    player2Id: 'player-6',
    player2Name: 'Олег Кречет',
    score1: 11,
    score2: 8,
    winnerId: 'player-5',
    completed: true
  },
  {
    id: 'match-swiss-1-4',
    tournamentId: 'tournament-3',
    round: 1,
    bracket: 'main',
    player1Id: 'player-7',
    player1Name: 'Виктор Сокол',
    player2Id: 'player-8',
    player2Name: 'Николай Ворон',
    score1: 11,
    score2: 6,
    winnerId: 'player-7',
    completed: true
  },
  // Раунд 2 (пары по результатам)
  {
    id: 'match-swiss-2-1',
    tournamentId: 'tournament-3',
    round: 2,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Константин Орлов',
    player2Id: 'player-4',
    player2Name: 'Максим Беркут',
    score1: 11,
    score2: 9,
    winnerId: 'player-1',
    completed: true
  },
  {
    id: 'match-swiss-2-2',
    tournamentId: 'tournament-3',
    round: 2,
    bracket: 'main',
    player1Id: 'player-5',
    player1Name: 'Артем Коршун',
    player2Id: 'player-7',
    player2Name: 'Виктор Сокол',
    score1: 10,
    score2: 11,
    winnerId: 'player-7',
    completed: true
  },
  {
    id: 'match-swiss-2-3',
    tournamentId: 'tournament-3',
    round: 2,
    bracket: 'main',
    player1Id: 'player-2',
    player1Name: 'Денис Соколов',
    player2Id: 'player-3',
    player2Name: 'Роман Ястреб',
    score1: 11,
    score2: 8,
    winnerId: 'player-2',
    completed: true
  },
  {
    id: 'match-swiss-2-4',
    tournamentId: 'tournament-3',
    round: 2,
    bracket: 'main',
    player1Id: 'player-6',
    player1Name: 'Олег Кречет',
    player2Id: 'player-8',
    player2Name: 'Николай Ворон',
    score1: 11,
    score2: 7,
    winnerId: 'player-6',
    completed: true
  },
  // Раунд 3
  {
    id: 'match-swiss-3-1',
    tournamentId: 'tournament-3',
    round: 3,
    bracket: 'main',
    player1Id: 'player-1',
    player1Name: 'Константин Орлов',
    player2Id: 'player-7',
    player2Name: 'Виктор Сокол',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-swiss-3-2',
    tournamentId: 'tournament-3',
    round: 3,
    bracket: 'main',
    player1Id: 'player-4',
    player1Name: 'Максим Беркут',
    player2Id: 'player-2',
    player2Name: 'Денис Соколов',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-swiss-3-3',
    tournamentId: 'tournament-3',
    round: 3,
    bracket: 'main',
    player1Id: 'player-5',
    player1Name: 'Артем Коршун',
    player2Id: 'player-6',
    player2Name: 'Олег Кречет',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-swiss-3-4',
    tournamentId: 'tournament-3',
    round: 3,
    bracket: 'main',
    player1Id: 'player-3',
    player1Name: 'Роман Ястреб',
    player2Id: 'player-8',
    player2Name: 'Николай Ворон',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  }
]

// Mock матчи для Круговой системы (6 участников = 15 матчей)
export const mockMatchesRoundRobin: Match[] = [
  {
    id: 'match-rr-1',
    tournamentId: 'tournament-4',
    round: 1,
    bracket: 'main',
    player1Id: 'team-1',
    player1Name: 'Команда Альфа',
    player2Id: 'team-2',
    player2Name: 'Команда Бета',
    score1: 3,
    score2: 1,
    winnerId: 'team-1',
    completed: true
  },
  {
    id: 'match-rr-2',
    tournamentId: 'tournament-4',
    round: 2,
    bracket: 'main',
    player1Id: 'team-1',
    player1Name: 'Команда Альфа',
    player2Id: 'team-3',
    player2Name: 'Команда Гамма',
    score1: 2,
    score2: 2,
    winnerId: null,
    completed: true
  },
  {
    id: 'match-rr-3',
    tournamentId: 'tournament-4',
    round: 3,
    bracket: 'main',
    player1Id: 'team-1',
    player1Name: 'Команда Альфа',
    player2Id: 'team-4',
    player2Name: 'Команда Дельта',
    score1: 4,
    score2: 0,
    winnerId: 'team-1',
    completed: true
  },
  {
    id: 'match-rr-4',
    tournamentId: 'tournament-4',
    round: 4,
    bracket: 'main',
    player1Id: 'team-1',
    player1Name: 'Команда Альфа',
    player2Id: 'team-5',
    player2Name: 'Команда Эпсилон',
    score1: 2,
    score2: 1,
    winnerId: 'team-1',
    completed: true
  },
  {
    id: 'match-rr-5',
    tournamentId: 'tournament-4',
    round: 5,
    bracket: 'main',
    player1Id: 'team-1',
    player1Name: 'Команда Альфа',
    player2Id: 'team-6',
    player2Name: 'Команда Зета',
    score1: 1,
    score2: 1,
    winnerId: null,
    completed: true
  },
  {
    id: 'match-rr-6',
    tournamentId: 'tournament-4',
    round: 6,
    bracket: 'main',
    player1Id: 'team-2',
    player1Name: 'Команда Бета',
    player2Id: 'team-3',
    player2Name: 'Команда Гамма',
    score1: 2,
    score2: 3,
    winnerId: 'team-3',
    completed: true
  },
  {
    id: 'match-rr-7',
    tournamentId: 'tournament-4',
    round: 7,
    bracket: 'main',
    player1Id: 'team-2',
    player1Name: 'Команда Бета',
    player2Id: 'team-4',
    player2Name: 'Команда Дельта',
    score1: 1,
    score2: 0,
    winnerId: 'team-2',
    completed: true
  },
  {
    id: 'match-rr-8',
    tournamentId: 'tournament-4',
    round: 8,
    bracket: 'main',
    player1Id: 'team-2',
    player1Name: 'Команда Бета',
    player2Id: 'team-5',
    player2Name: 'Команда Эпсилон',
    score1: 2,
    score2: 2,
    winnerId: null,
    completed: true
  },
  {
    id: 'match-rr-9',
    tournamentId: 'tournament-4',
    round: 9,
    bracket: 'main',
    player1Id: 'team-2',
    player1Name: 'Команда Бета',
    player2Id: 'team-6',
    player2Name: 'Команда Зета',
    score1: 3,
    score2: 1,
    winnerId: 'team-2',
    completed: true
  },
  {
    id: 'match-rr-10',
    tournamentId: 'tournament-4',
    round: 10,
    bracket: 'main',
    player1Id: 'team-3',
    player1Name: 'Команда Гамма',
    player2Id: 'team-4',
    player2Name: 'Команда Дельта',
    score1: 2,
    score2: 0,
    winnerId: 'team-3',
    completed: true
  },
  {
    id: 'match-rr-11',
    tournamentId: 'tournament-4',
    round: 11,
    bracket: 'main',
    player1Id: 'team-3',
    player1Name: 'Команда Гамма',
    player2Id: 'team-5',
    player2Name: 'Команда Эпсилон',
    score1: 1,
    score2: 2,
    winnerId: 'team-5',
    completed: true
  },
  {
    id: 'match-rr-12',
    tournamentId: 'tournament-4',
    round: 12,
    bracket: 'main',
    player1Id: 'team-3',
    player1Name: 'Команда Гамма',
    player2Id: 'team-6',
    player2Name: 'Команда Зета',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-rr-13',
    tournamentId: 'tournament-4',
    round: 13,
    bracket: 'main',
    player1Id: 'team-4',
    player1Name: 'Команда Дельта',
    player2Id: 'team-5',
    player2Name: 'Команда Эпсилон',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-rr-14',
    tournamentId: 'tournament-4',
    round: 14,
    bracket: 'main',
    player1Id: 'team-4',
    player1Name: 'Команда Дельта',
    player2Id: 'team-6',
    player2Name: 'Команда Зета',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  },
  {
    id: 'match-rr-15',
    tournamentId: 'tournament-4',
    round: 15,
    bracket: 'main',
    player1Id: 'team-5',
    player1Name: 'Команда Эпсилон',
    player2Id: 'team-6',
    player2Name: 'Команда Зета',
    score1: null,
    score2: null,
    winnerId: null,
    completed: false
  }
]

export function getMockMatchesForTournament(tournamentId: string): Match[] {
  switch (tournamentId) {
    case 'tournament-1':
      return mockMatchesSingleElimination
    case 'tournament-2':
      return mockMatchesDoubleElimination
    case 'tournament-3':
      return mockMatchesSwiss
    case 'tournament-4':
      return mockMatchesRoundRobin
    default:
      return []
  }
}

export function getMockApplicationsForTournament(tournamentId: string): Application[] {
  return mockApplications.filter(app => app.tournamentId === tournamentId)
}
