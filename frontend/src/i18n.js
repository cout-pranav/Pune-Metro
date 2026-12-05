import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import mr from '@/locales/mr.json'

i18n.use(initReactI18next).init({
  resources: {
    mr: { translation: mr },
  },
  lng: 'mr',
  fallbackLng: 'mr',
  interpolation: {
    escapeValue: false,
  },
})

export default i18n
