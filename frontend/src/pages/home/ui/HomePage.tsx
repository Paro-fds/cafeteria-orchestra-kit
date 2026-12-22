import { useQuery } from '@tanstack/react-query'
import type { ReactNode } from 'react'
import { checkHealth } from '../../../shared/api'

function ApiStatus() {
  // Pas de nouvelle tentative : le délai de checkHealth borne déjà le chargement.
  const { data, isPending } = useQuery({
    queryKey: ['health'],
    queryFn: () => checkHealth(),
    retry: false,
  })

  // Une seule région live stable : seul son contenu change, pour que le
  // changement d'état soit annoncé par les lecteurs d'écran.
  let contenu: ReactNode
  let classe: string
  if (isPending) {
    classe = 'text-stone-700'
    contenu = "Vérification de l'API…"
  } else if (data) {
    classe = 'font-semibold text-green-800'
    contenu = (
      <>
        <span aria-hidden="true">✔ </span>API disponible
      </>
    )
  } else {
    classe = 'font-semibold text-red-800'
    contenu = (
      <>
        <span aria-hidden="true">✖ </span>API indisponible
      </>
    )
  }
  return (
    <p role="status" className={classe}>
      {contenu}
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
