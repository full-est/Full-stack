import { useState } from 'react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Label } from './ui/label'
import { mockUsers } from '../utils/mockData'
import type { User } from '../types'

interface LoginPageProps {
  onLogin: (user: User) => void
  onSwitchToRegister: () => void
}

export function LoginPage({ onLogin, onSwitchToRegister }: LoginPageProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    const user = mockUsers.find(u => u.email === email)
    
    if (!user) {
      setError('Пользователь не найден. Используйте демо аккаунты: judge@demo.ru или participant@demo.ru')
      return
    }

    // В демо версии любой пароль подходит
    onLogin(user)
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
      <div className="bg-white rounded-lg shadow-sm p-8 w-full max-w-md">
        <h1 className="text-3xl mb-6 text-center">Вход в систему</h1>

        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-blue-900 mb-2">Демо аккаунты:</p>
          <ul className="text-sm text-blue-800 space-y-1">
            <li>• Судья: <code className="bg-blue-100 px-2 py-1 rounded">judge@demo.ru</code></li>
            <li>• Участник: <code className="bg-blue-100 px-2 py-1 rounded">participant@demo.ru</code></li>
          </ul>
          <p className="text-xs text-blue-700 mt-2">Пароль может быть любым</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-800 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="judge@demo.ru"
              required
            />
          </div>

          <div>
            <Label htmlFor="password">Пароль</Label>
            <Input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>

          <Button type="submit" className="w-full">
            Войти
          </Button>
        </form>

        <div className="mt-6 text-center">
          <button
            onClick={onSwitchToRegister}
            className="text-blue-600 hover:text-blue-700 text-sm"
          >
            Нет аккаунта? Зарегистрироваться
          </button>
        </div>
      </div>
    </div>
  )
}
