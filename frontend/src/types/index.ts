export type TournamentFormat = 'single_elimination' | 'double_elimination' | 'swiss' | 'round_robin'

export type TournamentStatus = 'registration' | 'draw' | 'in_progress' | 'completed'

export type UserRole = 'judge' | 'participant'

export interface User {
  id: string
  email: string
  name: string
  role: UserRole
}

export interface Tournament {
  id: string
  name: string
  format: TournamentFormat
  description: string
  date: string
  maxParticipants: number
  judgeId: string
  judgeName: string
  status: TournamentStatus
  createdAt: string
}

export interface Application {
  tournamentId: string
  userId: string
  userName: string
  status: 'pending' | 'approved' | 'rejected'
  createdAt: string
}

export interface Match {
  id: string
  tournamentId: string
  round: number
  bracket: 'main' | 'winners' | 'losers'
  player1Id: string
  player1Name: string
  player2Id: string
  player2Name: string
  score1: number | null
  score2: number | null
  winnerId: string | null
  completed: boolean
}
