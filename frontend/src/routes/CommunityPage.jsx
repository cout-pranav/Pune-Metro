import { Link, useParams } from 'react-router'
import { useTranslation } from 'react-i18next'

export default function CommunityPage() {
  const { id } = useParams()
  const { t } = useTranslation()

  return (
    <main className="min-h-screen bg-background text-foreground p-6">
      <div className="max-w-2xl mx-auto space-y-4">
        <Link
          to="/"
          className="inline-flex items-center min-h-[44px] text-sm underline"
        >
          {t('listing.backToMap')}
        </Link>
        <p className="text-muted-foreground">{id}</p>
      </div>
    </main>
  )
}
