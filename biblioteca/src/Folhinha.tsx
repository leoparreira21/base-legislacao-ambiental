// Folhinha da legislação ambiental (desenho enviado por Leo): marca, nos resultados da consulta,
// as normas ambientais. O talo claro usa a cor do fundo (vazado por máscara).
import { useId } from 'react'

export default function Folhinha() {
  const id = useId()
  return (
    <svg
      viewBox="0 0 244 234"
      role="img"
      aria-label="Legislação ambiental"
      className="ml-1.5 inline-block h-[1.05em] w-[1.1em] align-[-0.15em] text-[#0ca50f] dark:text-[#3fc142]"
    >
      <title>Legislação ambiental</title>
      <mask id={id}>
        <rect width="244" height="234" fill="#fff" />
        <path d="M126 88C88 114 52 144 24 178" fill="none" stroke="#000" strokeWidth="15" strokeLinecap="round" />
      </mask>
      <path
        mask={`url(#${id})`}
        fill="currentColor"
        d="M244 0C246 90 216 213 114 213C54 213 17 170 17 116C17 60 58 20 112 20C160 20 204 12 244 0Z"
      />
      <path fill="currentColor" d="M29 162L51 190C36 204 24 218 21 234H0C2 206 14 180 29 162Z" />
    </svg>
  )
}
