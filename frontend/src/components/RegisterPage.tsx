import { useState } from 'react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Label } from './ui/label'
import type { User } from '../types'

interface RegisterPageProps {
  onRegister: (user: User) => void
  onSwitchToLogin: () => void
}

export function RegisterPage({ onRegister, onSwitchToLogin }: RegisterPageProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [role, setRole] = useState<'judge' | 'participant'>('participant')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    // Создаем нового пользователя (в демо версии)
    const newUser: User = {
      id: `user-${Date.now()}`,
      email,
      name,
      role
    }

    onRegister(newUser)
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
      <div className="bg-white rounded-lg shadow-sm p-8 w-full max-w-md">
        <h1 className="text-3xl mb-6 text-center">Регистрация</h1>

        <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
          <p className="text-sm text-yellow-900">
            Это демо версия. Для быстрого входа используйте существующие аккаунты на странице входа.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="name">Имя</Label>
            <Input
              id="name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Иван Иванов"
              required
            />
          </div>

          <div>
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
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

          <div>
            <Label htmlFor="role">Роль</Label>
            <select
              id="role"
              value={role}
              onChange={(e) => setRole(e.target.value as 'judge' | 'participant')}
              className="w-full px-3 py-2 border rounded-md"
            >
              <option value="participant">Участник</option>
              <option value="judge">Судья</option>
            </select>
            <p className="text-xs text-gray-600 mt-1">
              Судьи могут создавать турниры и управлять ими. Участники могут подавать заявки.
            </p>
          </div>

          <Button type="submit" className="w-full">
            Зарегистрироваться
          </Button>
        </form>

        <div className="mt-6 text-center">
          <button
            onClick={onSwitchToLogin}
            className="text-blue-600 hover:text-blue-700 text-sm"
          >
            Уже есть аккаунт? Войти
          </button>
        </div>
      </div>
    </div>
  )
}
