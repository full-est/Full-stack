import { useState, useEffect } from 'react'
import { Search, Trophy, User, Plus } from 'lucide-react'
import { Button } from './components/ui/button'
import { Input } from './components/ui/input'
import { TournamentCard } from './components/TournamentCard'
import { TournamentPage } from './components/TournamentPage'
import { CreateTournamentPage } from './components/CreateTournamentPage'
import { LoginPage } from './components/LoginPage'
import { RegisterPage } from './components/RegisterPage'
import { AccountPage } from './components/AccountPage'
import type { Tournament, User as UserType } from './types'
import { mockTournaments, mockUsers } from './utils/mockData'

type Page = 'home' | 'tournament' | 'create' | 'login' | 'register' | 'account'

export default function App() {
  const [page, setPage] = useState<Page>('home')
  const [tournaments, setTournaments] = useState<Tournament[]>(mockTournaments)
  const [filteredTournaments, setFilteredTournaments] = useState<Tournament[]>(mockTournaments)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedTournamentId, setSelectedTournamentId] = useState<string | null>(null)
  const [currentUser, setCurrentUser] = useState<UserType | null>(null)

  useEffect(() => {
    if (searchQuery.trim() === '') {
      setFilteredTournaments(tournaments)
    } else {
      const query = searchQuery.toLowerCase()
      const filtered = tournaments.filter(
        (t) =>
          t.name.toLowerCase().includes(query) ||
          t.description.toLowerCase().includes(query) ||
          t.judgeName.toLowerCase().includes(query)
      )
      setFilteredTournaments(filtered)
    }
  }, [searchQuery, tournaments])

  const handleTournamentClick = (tournamentId: string) => {
    setSelectedTournamentId(tournamentId)
    setPage('tournament')
  }

  const handleCreateTournament = () => {
    if (!currentUser) {
      setPage('login')
      return
    }
    if (currentUser.role !== 'judge') {
      alert('Только судьи могут создавать турниры')
      return
    }
    setPage('create')
  }

  const handleAccountClick = () => {
    if (!currentUser) {
      setPage('login')
    } else {
      setPage('account')
    }
  }

  const handleLogin = (user: UserType) => {
    setCurrentUser(user)
    setPage('home')
  }

  const handleLogout = () => {
    setCurrentUser(null)
    setPage('home')
  }

  const handleBackToHome = () => {
    setPage('home')
  }

  const handleTournamentCreated = (tournament: Tournament) => {
    setTournaments([tournament, ...tournaments])
    setPage('home')
  }

  if (page === 'login') {
    return (
      <LoginPage
        onLogin={handleLogin}
        onSwitchToRegister={() => setPage('register')}
      />
    )
  }

  if (page === 'register') {
    return (
      <RegisterPage
        onRegister={handleLogin}
        onSwitchToLogin={() => setPage('login')}
      />
    )
  }

  if (page === 'account' && currentUser) {
    return (
      <AccountPage
        user={currentUser}
        onBack={handleBackToHome}
        onLogout={handleLogout}
      />
    )
  }

  if (page === 'create' && currentUser) {
    return (
      <CreateTournamentPage
        currentUser={currentUser}
        onBack={handleBackToHome}
        onCreated={handleTournamentCreated}
      />
    )
  }

  if (page === 'tournament' && selectedTournamentId) {
    return (
      <TournamentPage
        tournamentId={selectedTournamentId}
        currentUser={currentUser}
        onBack={handleBackToHome}
        tournaments={tournaments}
        setTournaments={setTournaments}
      />
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Trophy className="w-8 h-8 text-blue-600" />
              <h1 className="text-2xl">Система управления турнирами</h1>
            </div>
            <div className="flex items-center gap-4">
              <Button onClick={handleAccountClick} variant="outline" className="flex items-center gap-2">
                <User className="w-4 h-4" />
                {currentUser ? currentUser.name : 'Мой аккаунт'}
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Search and Create */}
        <div className="mb-8 flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <Input
              type="text"
              placeholder="Поиск турниров..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          {currentUser?.role === 'judge' && (
            <Button onClick={handleCreateTournament} className="flex items-center gap-2">
              <Plus className="w-4 h-4" />
              Создать турнир
            </Button>
          )}
        </div>


        {/* User info banner */}
        {currentUser && (
          <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
            <p className="text-green-900">
              Добро пожаловать, <span>{currentUser.name}</span>!
              {currentUser.role === 'judge' && ' Вы можете создавать турниры, проводить жеребьевку и вводить результаты матчей.'}
              {currentUser.role === 'participant' && ' Вы можете подавать заявки на участие в турнирах и просматривать сетки.'}
            </p>
          </div>
        )}

        {/* Tournaments list */}
        <div className="mb-6">
          <h2 className="text-xl mb-4">
            {searchQuery ? `Результаты поиска (${filteredTournaments.length})` : 'Все турниры'}
          </h2>
        </div>

        {filteredTournaments.length === 0 ? (
          <div className="text-center py-12">
            <Trophy className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 text-lg mb-2">
              {searchQuery ? 'Турниры не найдены' : 'Пока нет турниров'}
            </p>
            <p className="text-gray-500 text-sm">
              {currentUser?.role === 'judge' && !searchQuery && 'Создайте первый турнир!'}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredTournaments.map((tournament) => (
              <TournamentCard
                key={tournament.id}
                tournament={tournament}
                onClick={() => handleTournamentClick(tournament.id)}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
