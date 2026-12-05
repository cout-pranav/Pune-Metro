import { Loader2, Search } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

export default function SearchBar({
  value,
  onChange,
  onSubmit,
  isPending = false,
}) {
  const { t } = useTranslation()

  const handleSubmit = (event) => {
    event.preventDefault()
    const trimmed = value.trim()
    if (!trimmed || isPending) return
    onSubmit(trimmed)
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-center gap-2 w-full"
      role="search"
    >
      <Input
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={t('search.placeholder')}
        aria-label={t('search.inputLabel')}
        maxLength={300}
        disabled={isPending}
        className="min-h-[44px] flex-1 bg-background text-sm"
      />
      <Button
        type="submit"
        disabled={isPending || !value.trim()}
        aria-label={t('search.submit')}
        className="min-h-[44px] min-w-[44px] px-4 shrink-0"
      >
        {isPending ? (
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        ) : (
          <Search className="h-4 w-4" aria-hidden="true" />
        )}
        <span className="hidden sm:inline ml-1.5">
          {isPending ? t('search.searching') : t('search.submit')}
        </span>
      </Button>
    </form>
  )
}
