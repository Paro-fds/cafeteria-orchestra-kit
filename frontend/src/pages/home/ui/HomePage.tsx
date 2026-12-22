import { useQuery } from '@tanstack/react-query'
import { checkHealth } from '../../../shared/api'

function ApiStatus() {
  // Pas de nouvelle tentative : le délai de checkHealth borne déjà le chargement.
  const { data, isPending } = useQuery({
    queryKey: ['health'],
    queryFn: () => checkHealth(),
    retry: false,
  })

  if (isPending) {
    return (
      <p role="status" className="text-stone-700">
        Vérification de l'API…
      </p>
    )
  }
  return data ? (
    <p role="status" className="font-semibold text-green-800">
      <span aria-hidden="true">✔ </span>API disponible
    </p>
  ) : (
    <p role="status" className="font-semibold text-red-800">
      <span aria-hidden="true">✖ </span>API indisponible
    </p>
  )
}

export function HomePage() {
  return (
    <main className="min-h-screen bg-amber-50 text-stone-900">
      <div className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 px-6 py-12">
        <h1 className="text-3xl font-bold text-amber-800 sm:text-4xl">
          Plateforme de Cafétéria Fédérée
        </h1>
        <p className="text-lg">
          Le point d'accès unifié aux cafétérias de l'Université d'État d'Haïti.
        </p>
        <ApiStatus />
      </div>
    </main>
  )
}
