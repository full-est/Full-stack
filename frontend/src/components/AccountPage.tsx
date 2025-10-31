import { Button } from './ui/button'
import { ArrowLeft, User, Shield } from 'lucide-react'
import type { User as UserType } from '../types'

interface AccountPageProps {
  user: UserType
  onBack: () => void
  onLogout: () => void
}

const roleNames: Record<string, string> = {
  judge: 'Судья',
  participant: 'Участник'
}

export function AccountPage({ user, onBack, onLogout }: AccountPageProps) {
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
          <h1 className="text-3xl mb-6">Мой аккаунт</h1>

          <div className="space-y-6">
            <div className="flex items-center gap-4 pb-6 border-b">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center">
                {user.role === 'judge' ? (
                  <Shield className="w-8 h-8 text-blue-600" />
                ) : (
                  <User className="w-8 h-8 text-blue-600" />
                )}
              </div>
              <div>
                <h2 className="text-xl">{user.name}</h2>
                <p className="text-gray-600">{user.email}</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <div className="text-sm text-gray-600 mb-1">Имя</div>
                <div className="text-lg">{user.name}</div>
              </div>

              <div>
                <div className="text-sm text-gray-600 mb-1">Email</div>
                <div className="text-lg">{user.email}</div>
              </div>

              <div>
                <div className="text-sm text-gray-600 mb-1">Роль</div>
                <div className="text-lg">{roleNames[user.role]}</div>
              </div>

              <div>
                <div className="text-sm text-gray-600 mb-1">ID пользователя</div>
                <div className="text-sm text-gray-500 font-mono">{user.id.slice(0, 8)}...</div>
              </div>
            </div>

            {user.role === 'judge' && (
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Shield className="w-5 h-5 text-blue-600" />
                  <span className="text-blue-900">Права судьи</span>
                </div>
                <p className="text-sm text-blue-800">
                  Вы можете создавать турниры, проводить жеребьевку и вводить результаты матчей.
                </p>
              </div>
            )}

            <div className="pt-6 border-t">
              <Button onClick={onLogout} variant="outline" className="w-full md:w-auto">
                Выйти из аккаунта
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
