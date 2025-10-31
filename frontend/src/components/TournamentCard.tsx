import type { Tournament } from '../types'

interface TournamentCardProps {
  tournament: Tournament
  onClick: () => void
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

export function TournamentCard({ tournament, onClick }: TournamentCardProps) {
  return (
    <div
      onClick={onClick}
      className="border rounded-lg p-6 hover:shadow-lg transition-shadow cursor-pointer bg-white"
    >
      <div className="flex justify-between items-start mb-3">
        <h3 className="text-xl">{tournament.name}</h3>
        <span className={`px-3 py-1 rounded-full text-sm ${
          tournament.status === 'registration' ? 'bg-green-100 text-green-800' :
          tournament.status === 'in_progress' ? 'bg-blue-100 text-blue-800' :
          tournament.status === 'completed' ? 'bg-gray-100 text-gray-800' :
          'bg-yellow-100 text-yellow-800'
        }`}>
          {statusNames[tournament.status]}
        </span>
      </div>
      
      <p className="text-gray-600 mb-4">{tournament.description}</p>
      
      <div className="space-y-2 text-sm text-gray-700">
        <div className="flex justify-between">
          <span>Формат:</span>
          <span className="text-gray-900">{formatNames[tournament.format]}</span>
        </div>
        <div className="flex justify-between">
          <span>Дата:</span>
          <span className="text-gray-900">{new Date(tournament.date).toLocaleDateString('ru-RU')}</span>
        </div>
        <div className="flex justify-between">
          <span>Судья:</span>
          <span className="text-gray-900">{tournament.judgeName}</span>
        </div>
      </div>
    </div>
  )
}
