import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import ThursdayPractice from './ThursdayPractice.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ThursdayPractice />
  </StrictMode>,
)