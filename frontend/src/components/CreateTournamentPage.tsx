import { useState } from 'react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Textarea } from './ui/textarea'
import { Label } from './ui/label'
import { ArrowLeft } from 'lucide-react'
import type { TournamentFormat, Tournament, User } from '../types'

interface CreateTournamentPageProps {
  currentUser: User
  onBack: () => void
  onCreated: (tournament: Tournament) => void
}

const formats: { value: TournamentFormat; label: string; description: string }[] = [
  {
    value: 'single_elimination',
    label: 'Олимпийская система',
    description: 'Проиграл — выбываешь. Победитель проходит дальше, пока не останется один финалист.'
  },
  {
    value: 'double_elimination',
    label: 'Двойное выбывание',
    description: 'Есть две сетки: "победителей" и "проигравших". Проигравший один раз падает в нижнюю сетку.'
  },
  {
    value: 'swiss',
    label: 'Швейцарская система',
    description: 'Участники играют фиксированное количество раундов. Пары подбираются по рейтингу.'
  },
  {
    value: 'round_robin',
    label: 'Круговая система',
    description: 'Каждый участник играет с каждым. Победитель определяется по наибольшему количеству очков.'
  }
]

export function CreateTournamentPage({ currentUser, onBack, onCreated }: CreateTournamentPageProps) {
  const [name, setName] = useState('')
  const [format, setFormat] = useState<TournamentFormat>('single_elimination')
  const [description, setDescription] = useState('')
  const [date, setDate] = useState('')
  const [maxParticipants, setMaxParticipants] = useState('16')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    if (!name || !date) {
      alert('Заполните все обязательные поля')
      return
    }

    const newTournament: Tournament = {
      id: `tournament-${Date.now()}`,
      name,
      format,
      description,
      date: new Date(date).toISOString(),
      maxParticipants: parseInt(maxParticipants),
      judgeId: currentUser.id,
      judgeName: currentUser.name,
      status: 'registration',
      createdAt: new Date().toISOString()
    }

    onCreated(newTournament)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-3xl mx-auto px-4 py-8">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="w-5 h-5" />
          Назад
        </button>

        <div className="bg-white rounded-lg shadow-sm p-8">
          <h1 className="text-3xl mb-6">Создание турнира</h1>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <Label htmlFor="name">Название турнира *</Label>
              <Input
                id="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Введите название турнира"
                required
              />
            </div>

            <div>
              <Label htmlFor="description">Описание</Label>
              <Textarea
                id="description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Краткое описание турнира"
                rows={3}
              />
            </div>

            <div>
              <Label>Формат турнира *</Label>
              <div className="space-y-3 mt-2">
                {formats.map((f) => (
                  <label
                    key={f.value}
                    className={`block border rounded-lg p-4 cursor-pointer transition-colors ${
                      format === f.value
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <input
                        type="radio"
                        name="format"
                        value={f.value}
                        checked={format === f.value}
                        onChange={(e) => setFormat(e.target.value as TournamentFormat)}
                        className="mt-1"
                      />
                      <div className="flex-1">
                        <div className="mb-1">{f.label}</div>
                        <div className="text-sm text-gray-600">{f.description}</div>
                      </div>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <Label htmlFor="date">Дата проведения *</Label>
                <Input
                  id="date"
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  required
                />
              </div>

              <div>
                <Label htmlFor="maxParticipants">Максимум участников</Label>
                <Input
                  id="maxParticipants"
                  type="number"
                  value={maxParticipants}
                  onChange={(e) => setMaxParticipants(e.target.value)}
                  min="2"
                  max="128"
                />
              </div>
            </div>

            <div className="flex gap-3">
              <Button type="submit" className="flex-1">
                Создать турнир
              </Button>
              <Button type="button" variant="outline" onClick={onBack}>
                Отмена
              </Button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
