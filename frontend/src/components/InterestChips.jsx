import { useQuery } from '@tanstack/react-query'
import { Bike, BookOpen, Footprints, HeartHandshake, Trees } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { fetchCategories } from '@/lib/api'
import { CATEGORIES } from '@/lib/categories'

const ICON_MAP = {
  'book-open': BookOpen,
  footprints: Footprints,
  bike: Bike,
  trees: Trees,
  'heart-handshake': HeartHandshake,
}

const FALLBACK_CATEGORIES = Object.values(CATEGORIES)

export default function InterestChips({ selected = [], onChange }) {
  const { t } = useTranslation()
  const { data } = useQuery({
    queryKey: ['categories'],
    queryFn: fetchCategories,
    staleTime: 10 * 60 * 1000,
  })

  const categories = Array.isArray(data) && data.length > 0 ? data : FALLBACK_CATEGORIES

  return (
    <div
      className="w-full overflow-x-auto pb-1 -mx-1 px-1"
      role="region"
      aria-label={t('categories.filterLabel')}
    >
      <ToggleGroup
        multiple
        value={selected}
        onValueChange={(next) => {
          if (onChange) onChange(Array.isArray(next) ? next : [])
        }}
        className="flex flex-nowrap sm:flex-wrap gap-2 w-max sm:w-full"
        aria-label={t('categories.filterLabel')}
      >
        {categories.map((cat) => {
          const meta = CATEGORIES[cat.key] || cat
          const Icon = ICON_MAP[cat.icon || meta.icon] || BookOpen
          const color = cat.color || meta.color || '#2563eb'
          const isSelected = selected.includes(cat.key)
          const label = cat.label_mr || t(`categories.${cat.key}`)

          return (
            <ToggleGroupItem
              key={cat.key}
              value={cat.key}
              aria-label={label}
              className="min-h-[44px] px-3.5 py-2 rounded-full border text-sm font-medium transition-colors whitespace-nowrap gap-1.5 cursor-pointer"
              style={
                isSelected
                  ? {
                      backgroundColor: color,
                      borderColor: color,
                      color: '#ffffff',
                    }
                  : {
                      backgroundColor: 'var(--background)',
                      borderColor: `${color}55`,
                      color: 'var(--foreground)',
                    }
              }
            >
              <Icon
                className="h-4 w-4 shrink-0"
                style={{ color: isSelected ? '#ffffff' : color }}
                aria-hidden="true"
              />
              <span>{label}</span>
            </ToggleGroupItem>
          )
        })}
      </ToggleGroup>
    </div>
  )
}
