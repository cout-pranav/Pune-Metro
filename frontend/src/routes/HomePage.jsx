import { useTranslation } from 'react-i18next'

export default function HomePage() {
  const { t } = useTranslation()

  return (
    <main className="min-h-screen bg-background text-foreground p-6">
      <a
        href="#map-region"
        className="sr-only focus:not-sr-only focus:inline-block focus:mb-4 focus:px-4 focus:py-2 focus:rounded focus:bg-primary focus:text-primary-foreground"
      >
        {t('app.skipToMap')}
      </a>
      <header className="max-w-4xl mx-auto">
        <h1 className="text-2xl font-bold">{t('app.name')}</h1>
        <p className="text-muted-foreground mt-1">{t('app.tagline')}</p>
      </header>
      <section id="map-region" className="max-w-4xl mx-auto mt-6">
        <p className="text-sm text-muted-foreground">{t('status.loading')}</p>
      </section>
    </main>
  )
}
