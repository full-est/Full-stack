import { useState } from 'react'
import type { Match, Tournament, User } from '../types'
import { Button } from './ui/button'
import { Input } from './ui/input'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from './ui/dialog'

interface BracketViewProps {
  tournament: Tournament
  matches: Match[]
  currentUser: User | null
  onMatchUpdate: (matches: Match[]) => void
}

export function BracketView({ tournament, matches, currentUser, onMatchUpdate }: BracketViewProps) {
  const [selectedMatch, setSelectedMatch] = useState<Match | null>(null)
  const [score1, setScore1] = useState('')
  const [score2, setScore2] = useState('')

  const isJudge = currentUser?.id === tournament.judgeId || currentUser?.role === 'judge'

  const handleSubmitResult = () => {
    if (!selectedMatch) return

    const s1 = parseInt(score1)
    const s2 = parseInt(score2)

    if (isNaN(s1) || isNaN(s2)) {
      alert('Введите корректные результаты')
      return
    }

    const winnerId = s1 > s2 ? selectedMatch.player1Id : s2 > s1 ? selectedMatch.player2Id : null

    const updatedMatches = matches.map(m => 
      m.id === selectedMatch.id 
        ? { ...m, score1: s1, score2: s2, winnerId, completed: true }
        : m
    )

    onMatchUpdate(updatedMatches)
    setSelectedMatch(null)
    setScore1('')
    setScore2('')
  }

  const handleMatchClick = (match: Match) => {
    if (isJudge) {
      setSelectedMatch(match)
      if (match.completed) {
        setScore1(String(match.score1))
        setScore2(String(match.score2))
      } else {
        setScore1('')
        setScore2('')
      }
    }
  }

  if (tournament.format === 'single_elimination') {
    return <SingleEliminationBracket 
      matches={matches} 
      isJudge={isJudge} 
      onMatchClick={handleMatchClick}
      dialog={
        <ResultDialog
          match={selectedMatch}
          score1={score1}
          score2={score2}
          setScore1={setScore1}
          setScore2={setScore2}
          onSubmit={handleSubmitResult}
          onClose={() => setSelectedMatch(null)}
          isJudge={isJudge}
        />
      }
    />
  }

  if (tournament.format === 'double_elimination') {
    return <DoubleEliminationBracket 
      matches={matches} 
      isJudge={isJudge} 
      onMatchClick={handleMatchClick}
      dialog={
        <ResultDialog
          match={selectedMatch}
          score1={score1}
          score2={score2}
          setScore1={setScore1}
          setScore2={setScore2}
          onSubmit={handleSubmitResult}
          onClose={() => setSelectedMatch(null)}
          isJudge={isJudge}
        />
      }
    />
  }

  if (tournament.format === 'swiss') {
    return <SwissBracket 
      matches={matches} 
      isJudge={isJudge} 
      onMatchClick={handleMatchClick}
      dialog={
        <ResultDialog
          match={selectedMatch}
          score1={score1}
          score2={score2}
          setScore1={setScore1}
          setScore2={setScore2}
          onSubmit={handleSubmitResult}
          onClose={() => setSelectedMatch(null)}
          isJudge={isJudge}
        />
      }
    />
  }

  if (tournament.format === 'round_robin') {
    return <RoundRobinBracket 
      matches={matches} 
      isJudge={isJudge} 
      onMatchClick={handleMatchClick}
      dialog={
        <ResultDialog
          match={selectedMatch}
          score1={score1}
          score2={score2}
          setScore1={setScore1}
          setScore2={setScore2}
          onSubmit={handleSubmitResult}
          onClose={() => setSelectedMatch(null)}
          isJudge={isJudge}
        />
      }
    />
  }

  return null
}

function ResultDialog({ match, score1, score2, setScore1, setScore2, onSubmit, onClose, isJudge }: any) {
  return (
    <Dialog open={!!match} onOpenChange={(open) => !open && onClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Результат матча</DialogTitle>
          <DialogDescription>
            {match?.completed ? 'Просмотр результата' : isJudge ? 'Введите счет для матча' : 'Просмотр матча'}
          </DialogDescription>
        </DialogHeader>
        {match && (
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <div className="flex-1">
                <label className="text-sm text-gray-600">{match.player1Name}</label>
                <Input
                  type="number"
                  value={score1}
                  onChange={(e) => setScore1(e.target.value)}
                  disabled={match.completed || !isJudge}
                  className="mt-1"
                />
              </div>
              <span className="text-2xl text-gray-400 mt-6">:</span>
              <div className="flex-1">
                <label className="text-sm text-gray-600">{match.player2Name}</label>
                <Input
                  type="number"
                  value={score2}
                  onChange={(e) => setScore2(e.target.value)}
                  disabled={match.completed || !isJudge}
                  className="mt-1"
                />
              </div>
            </div>
            {!match.completed && isJudge && (
              <Button onClick={onSubmit} className="w-full">
                Сохранить результат
              </Button>
            )}
            {match.completed && (
              <p className="text-center text-green-600">Результат сохранен</p>
            )}
            {!match.completed && !isJudge && (
              <p className="text-center text-gray-500">Ожидает результата</p>
            )}
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}

function SingleEliminationBracket({ matches, isJudge, onMatchClick, dialog }: any) {
  const maxRound = Math.max(...matches.map((m: Match) => m.round), 0)
  const rounds: Match[][] = []

  for (let r = 1; r <= maxRound; r++) {
    rounds.push(matches.filter((m: Match) => m.round === r))
  }

  return (
    <div className="space-y-6">
      <h3 className="text-xl">Олимпийская система</h3>
      <div className="overflow-x-auto">
        <div className="flex gap-8 pb-4">
          {rounds.map((roundMatches, idx) => (
            <div key={idx} className="flex flex-col gap-4 min-w-[250px]">
              <h4 className="text-center text-gray-600">
                {idx === maxRound - 1 ? 'Финал' : idx === maxRound - 2 ? 'Полуфинал' : `Раунд ${idx + 1}`}
              </h4>
              {roundMatches.map((match) => (
                <MatchCard
                  key={match.id}
                  match={match}
                  isJudge={isJudge}
                  onClick={() => onMatchClick(match)}
                />
              ))}
            </div>
          ))}
        </div>
      </div>
      {dialog}
    </div>
  )
}

function DoubleEliminationBracket({ matches, isJudge, onMatchClick, dialog }: any) {
  const winnersMatches = matches.filter((m: Match) => m.bracket === 'winners')
  const losersMatches = matches.filter((m: Match) => m.bracket === 'losers')

  const maxWinnersRound = Math.max(...winnersMatches.map((m: Match) => m.round), 0)
  const maxLosersRound = Math.max(...losersMatches.map((m: Match) => m.round), 0)

  const winnersRounds: Match[][] = []
  const losersRounds: Match[][] = []

  for (let r = 1; r <= maxWinnersRound; r++) {
    winnersRounds.push(winnersMatches.filter((m: Match) => m.round === r))
  }

  for (let r = 1; r <= maxLosersRound; r++) {
    losersRounds.push(losersMatches.filter((m: Match) => m.round === r))
  }

  return (
    <div className="space-y-8">
      <div>
        <h3 className="text-xl mb-4">Сетка победителей</h3>
        <div className="overflow-x-auto">
          <div className="flex gap-8 pb-4">
            {winnersRounds.map((roundMatches, idx) => (
              <div key={idx} className="flex flex-col gap-4 min-w-[250px]">
                <h4 className="text-center text-gray-600">Раунд {idx + 1}</h4>
                {roundMatches.map((match) => (
                  <MatchCard
                    key={match.id}
                    match={match}
                    isJudge={isJudge}
                    onClick={() => onMatchClick(match)}
                  />
                ))}
              </div>
            ))}
          </div>
        </div>
      </div>

      {losersMatches.length > 0 && (
        <div>
          <h3 className="text-xl mb-4">Сетка проигравших</h3>
          <div className="overflow-x-auto">
            <div className="flex gap-8 pb-4">
              {losersRounds.map((roundMatches, idx) => (
                <div key={idx} className="flex flex-col gap-4 min-w-[250px]">
                  <h4 className="text-center text-gray-600">Раунд {idx + 1}</h4>
                  {roundMatches.map((match) => (
                    <MatchCard
                      key={match.id}
                      match={match}
                      isJudge={isJudge}
                      onClick={() => onMatchClick(match)}
                    />
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
      {dialog}
    </div>
  )
}

function SwissBracket({ matches, isJudge, onMatchClick, dialog }: any) {
  const maxRound = Math.max(...matches.map((m: Match) => m.round), 0)
  const rounds: Match[][] = []

  for (let r = 1; r <= maxRound; r++) {
    rounds.push(matches.filter((m: Match) => m.round === r))
  }

  // Подсчет очков для таблицы
  const playerStats = new Map<string, { name: string; wins: number; losses: number }>()

  matches.forEach((match: Match) => {
    if (match.completed) {
      if (!playerStats.has(match.player1Id)) {
        playerStats.set(match.player1Id, { name: match.player1Name, wins: 0, losses: 0 })
      }
      if (!playerStats.has(match.player2Id)) {
        playerStats.set(match.player2Id, { name: match.player2Name, wins: 0, losses: 0 })
      }

      const p1Stats = playerStats.get(match.player1Id)!
      const p2Stats = playerStats.get(match.player2Id)!

      if (match.winnerId === match.player1Id) {
        p1Stats.wins++
        p2Stats.losses++
      } else {
        p2Stats.wins++
        p1Stats.losses++
      }
    }
  })

  const standings = Array.from(playerStats.entries())
    .map(([id, stats]) => ({ id, ...stats }))
    .sort((a, b) => b.wins - a.wins)

  return (
    <div className="space-y-6">
      <h3 className="text-xl">Швейцарская система</h3>

      <div className="bg-white border rounded-lg p-6">
        <h4 className="mb-4">Турнирная таблица</h4>
        <table className="w-full">
          <thead>
            <tr className="border-b">
              <th className="text-left py-2">Место</th>
              <th className="text-left py-2">Участник</th>
              <th className="text-center py-2">Побед</th>
              <th className="text-center py-2">Поражений</th>
            </tr>
          </thead>
          <tbody>
            {standings.map((player, idx) => (
              <tr key={player.id} className="border-b">
                <td className="py-2">{idx + 1}</td>
                <td className="py-2">{player.name}</td>
                <td className="text-center py-2">{player.wins}</td>
                <td className="text-center py-2">{player.losses}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="space-y-4">
        {rounds.map((roundMatches, idx) => (
          <div key={idx} className="bg-white border rounded-lg p-6">
            <h4 className="mb-4">Раунд {idx + 1}</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {roundMatches.map((match) => (
                <MatchCard
                  key={match.id}
                  match={match}
                  isJudge={isJudge}
                  onClick={() => onMatchClick(match)}
                />
              ))}
            </div>
          </div>
        ))}
      </div>
      {dialog}
    </div>
  )
}

function RoundRobinBracket({ matches, isJudge, onMatchClick, dialog }: any) {
  // Подсчет очков для таблицы
  const playerStats = new Map<string, { name: string; wins: number; losses: number; draws: number }>()

  matches.forEach((match: Match) => {
    if (!playerStats.has(match.player1Id)) {
      playerStats.set(match.player1Id, { name: match.player1Name, wins: 0, losses: 0, draws: 0 })
    }
    if (!playerStats.has(match.player2Id)) {
      playerStats.set(match.player2Id, { name: match.player2Name, wins: 0, losses: 0, draws: 0 })
    }

    if (match.completed) {
      const p1Stats = playerStats.get(match.player1Id)!
      const p2Stats = playerStats.get(match.player2Id)!

      if (match.score1! > match.score2!) {
        p1Stats.wins++
        p2Stats.losses++
      } else if (match.score2! > match.score1!) {
        p2Stats.wins++
        p1Stats.losses++
      } else {
        p1Stats.draws++
        p2Stats.draws++
      }
    }
  })

  const standings = Array.from(playerStats.entries())
    .map(([id, stats]) => ({ 
      id, 
      ...stats, 
      points: stats.wins * 3 + stats.draws 
    }))
    .sort((a, b) => b.points - a.points)

  return (
    <div className="space-y-6">
      <h3 className="text-xl">Круговая система</h3>

      <div className="bg-white border rounded-lg p-6">
        <h4 className="mb-4">Турнирная таблица</h4>
        <table className="w-full">
          <thead>
            <tr className="border-b">
              <th className="text-left py-2">Место</th>
              <th className="text-left py-2">Участник</th>
              <th className="text-center py-2">Очки</th>
              <th className="text-center py-2">П</th>
              <th className="text-center py-2">Н</th>
              <th className="text-center py-2">ПР</th>
            </tr>
          </thead>
          <tbody>
            {standings.map((player, idx) => (
              <tr key={player.id} className="border-b">
                <td className="py-2">{idx + 1}</td>
                <td className="py-2">{player.name}</td>
                <td className="text-center py-2">{player.points}</td>
                <td className="text-center py-2">{player.wins}</td>
                <td className="text-center py-2">{player.draws}</td>
                <td className="text-center py-2">{player.losses}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="bg-white border rounded-lg p-6">
        <h4 className="mb-4">Все матчи</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {matches.map((match: Match) => (
            <MatchCard
              key={match.id}
              match={match}
              isJudge={isJudge}
              onClick={() => onMatchClick(match)}
            />
          ))}
        </div>
      </div>
      {dialog}
    </div>
  )
}

function MatchCard({ match, isJudge, onClick }: any) {
  const player1Won = match.winnerId === match.player1Id
  const player2Won = match.winnerId === match.player2Id

  return (
    <div
      onClick={onClick}
      className={`border rounded-lg p-4 transition-all ${
        onClick ? 'cursor-pointer hover:shadow-md hover:border-blue-400' : ''
      } ${match.completed ? 'bg-gray-50 border-gray-200' : 'bg-white border-gray-300'}`}
    >
      <div className={`flex justify-between items-center mb-2 pb-2 ${
        match.completed && !player1Won ? 'opacity-60' : ''
      }`}>
        <span className={`flex-1 ${player1Won ? 'font-semibold text-green-600' : ''}`}>
          {match.player1Name}
        </span>
        {match.completed ? (
          <span className={`text-xl ml-2 min-w-[2rem] text-right ${player1Won ? 'font-semibold text-green-600' : ''}`}>
            {match.score1}
          </span>
        ) : (
          <span className="text-gray-400 ml-2">-</span>
        )}
      </div>
      <div className={`flex justify-between items-center ${
        match.completed && !player2Won ? 'opacity-60' : ''
      }`}>
        <span className={`flex-1 ${player2Won ? 'font-semibold text-green-600' : ''}`}>
          {match.player2Name}
        </span>
        {match.completed ? (
          <span className={`text-xl ml-2 min-w-[2rem] text-right ${player2Won ? 'font-semibold text-green-600' : ''}`}>
            {match.score2}
          </span>
        ) : (
          <span className="text-gray-400 ml-2">-</span>
        )}
      </div>
      {!match.completed && (
        <div className="mt-3 pt-2 border-t text-center text-xs text-gray-500">
          {isJudge ? '👆 Нажмите для ввода результата' : 'Ожидает результата'}
        </div>
      )}
    </div>
  )
}
