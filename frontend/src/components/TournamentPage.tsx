import { useState, useEffect } from 'react'
import type { Tournament, Application, Match, User } from '../types'
import { BracketView } from './BracketView'
import { Button } from './ui/button'
import { ArrowLeft, Users, Trophy } from 'lucide-react'
import { Badge } from './ui/badge'
import { getMockMatchesForTournament, getMockApplicationsForTournament } from '../utils/mockData'

interface TournamentPageProps {
  tournamentId: string
  currentUser: User | null
  onBack: () => void
  tournaments: Tournament[]
  setTournaments: (tournaments: Tournament[]) => void
}

const formatNames: Record<string, string> = {
  single_elimination: 'Олимпийская система',
  double_elimination: 'Двойное выбывание',
  swiss: 'Швейцарская система',
  round_robin: 'Круговая система'
}

const statusNames: Record<string, string> = {
  registration: 'Регистрация',
  draw: 'Жеребьевка',
  in_progress: 'В процессе',
  completed: 'Завершен'
}

export function TournamentPage({ tournamentId, currentUser, onBack, tournaments, setTournaments }: TournamentPageProps) {
  const [tournament, setTournament] = useState<Tournament | null>(null)
  const [applications, setApplications] = useState<Application[]>([])
  const [matches, setMatches] = useState<Match[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const tournamentData = tournaments.find(t => t.id === tournamentId)
    const matchesData = getMockMatchesForTournament(tournamentId)
    const applicationsData = getMockApplicationsForTournament(tournamentId)
    
    setTournament(tournamentData || null)
    setMatches(matchesData)
    setApplications(applicationsData)
    setLoading(false)
  }, [tournamentId, tournaments])

  const handleApply = () => {
    if (!currentUser) {
      alert('Войдите в систему для подачи заявки')
      return
    }

    const newApplication: Application = {
      tournamentId,
      userId: currentUser.id,
      userName: currentUser.name,
      status: 'approved',
      createdAt: new Date().toISOString()
    }

    setApplications([...applications, newApplication])
    alert('Заявка успешно подана!')
  }

  const handleDraw = () => {
    if (!tournament) return

    if (!confirm(`Провести жеребьевку для ${applications.length} участников?`)) {
      return
    }

    // Обновляем статус турнира на "в процессе"
    const updatedTournament = { ...tournament, status: 'in_progress' as const }
    setTournament(updatedTournament)
    
    const updatedTournaments = tournaments.map(t => 
      t.id === tournamentId ? updatedTournament : t
    )
    setTournaments(updatedTournaments)

    alert('Жеребьевка проведена! Турнир начат.')
  }

  const handleMatchUpdate = (updatedMatches: Match[]) => {
    setMatches(updatedMatches)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-lg text-gray-600">Загрузка...</div>
      </div>
    )
  }

  if (!tournament) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-lg text-gray-600">Турнир не найден</div>
      </div>
    )
  }

  const isJudge = currentUser?.id === tournament.judgeId || currentUser?.role === 'judge'
  const hasApplied = applications.some(app => app.userId === currentUser?.id)
  const canApply = tournament.status === 'registration' && currentUser && !hasApplied && !isJudge

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="w-5 h-5" />
          Назад к списку турниров
        </button>

        {/* Заголовок турнира */}
        <div className="bg-white rounded-lg shadow-sm p-8 mb-6">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h1 className="text-3xl mb-2">{tournament.name}</h1>
              <p className="text-gray-600">{tournament.description}</p>
            </div>
            <Badge className={
              tournament.status === 'registration' ? 'bg-green-100 text-green-800' :
              tournament.status === 'in_progress' ? 'bg-blue-100 text-blue-800' :
              tournament.status === 'completed' ? 'bg-gray-100 text-gray-800' :
              'bg-yellow-100 text-yellow-800'
            }>
              {statusNames[tournament.status]}
            </Badge>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
            <div>
              <div className="text-sm text-gray-600">Формат</div>
              <div className="text-lg">{formatNames[tournament.format]}</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Дата проведения</div>
              <div className="text-lg">{new Date(tournament.date).toLocaleDateString('ru-RU')}</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Судья</div>
              <div className="text-lg">{tournament.judgeName}</div>
            </div>
          </div>

          {canApply && (
            <div className="mt-6">
              <Button onClick={handleApply} className="w-full md:w-auto">
                Подать заявку
              </Button>
            </div>
          )}

          {hasApplied && tournament.status === 'registration' && (
            <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-green-800">Ваша заявка подана</p>
            </div>
          )}
        </div>

        {/* Список заявок */}
        {tournament.status === 'registration' && (
          <div className="bg-white rounded-lg shadow-sm p-8 mb-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl flex items-center gap-2">
                <Users className="w-5 h-5" />
                Заявки ({applications.length}/{tournament.maxParticipants})
              </h2>
              {isJudge && applications.length >= 2 && (
                <Button onClick={handleDraw}>
                  Провести жеребьевку
                </Button>
              )}
            </div>

            {applications.length === 0 ? (
              <p className="text-gray-600">Пока нет заявок</p>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {applications.map((app, idx) => (
                  <div key={`${app.userId}-${idx}`} className="border rounded-lg p-3 flex items-center gap-2">
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-sm">
                      {idx + 1}
                    </div>
                    <span>{app.userName}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Сетка турнира */}
        {(tournament.status === 'in_progress' || tournament.status === 'completed') && matches.length > 0 && (
          <div className="bg-white rounded-lg shadow-sm p-8">
            <h2 className="text-xl flex items-center gap-2 mb-6">
              <Trophy className="w-5 h-5" />
              Турнирная сетка
            </h2>
            <BracketView
              tournament={tournament}
              matches={matches}
              currentUser={currentUser}
              onMatchUpdate={handleMatchUpdate}
            />
          </div>
        )}
      </div>
    </div>
  )
}
