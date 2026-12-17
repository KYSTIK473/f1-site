import { useEffect, useState } from 'react'

export interface Page<T> {
  items: T[]
  total: number
  limit: number
  offset: number
}
export interface RecordRow {
  id: number
  [key: string]: unknown
}
export type Collection =
  | 'seasons'
  | 'rounds'
  | 'circuits'
  | 'drivers'
  | 'constructors'
  | 'sessions'
  | 'entries'
  | 'rules'
export interface User {
  username: string
  csrf_token: string
}
export type SessionKind = 'race' | 'sprint' | 'qualifying'
export interface Session extends RecordRow {
  round_id: number
  kind: SessionKind
  state: 'draft' | 'published'
}
export interface Result {
  participation_id: number
  driver_id: number
  entry_id: number
  driver_name: string
  constructor_id: number
  constructor_name: string
  grid: number | null
  position: number | null
  status: string | null
  fastest_lap: boolean | null
  q1_ms: number | null
  q2_ms: number | null
  q3_ms: number | null
  historical_points: number | string | null
  modern_points: number | string | null
}
export interface Protocol {
  session: Session
  items: Result[]
  modern_year: number
}
export interface Standing {
  id: number
  name: string
  rank: number | null
  points: string | number | null
  modern_points: string | number | null
  incomplete: boolean
}
export interface Standings {
  items: Standing[]
  modern_year: number
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}

export function url(path: string, params: Record<string, string | number | null | undefined> = {}) {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') query.set(key, String(value))
  })
  return path + (query.size ? '?' + query.toString() : '')
}

export async function request<T>(
  path: string,
  options: { method?: string; body?: unknown; csrf?: string; signal?: AbortSignal } = {},
): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (options.csrf) headers['X-CSRF-Token'] = options.csrf
  const response = await fetch('/api' + path, {
    method: options.method || 'GET',
    headers,
    credentials: 'same-origin',
    signal: options.signal,
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    const details = payload?.detail
    const message =
      typeof details === 'string'
        ? details
        : Array.isArray(details)
          ? details
              .map((issue) => [issue.loc?.slice(1).join('.'), issue.msg].filter(Boolean).join(' — '))
              .join('. ')
          : response.statusText
    throw new ApiError(response.status, message || 'Сервер не смог обработать запрос')
  }
  return response.status === 204 ? (undefined as T) : (response.json() as Promise<T>)
}

export function useQuery<T>(path: string | null, revision = 0) {
  const key = JSON.stringify([path, revision])
  const [result, setResult] = useState<{ key: string; data?: T; error?: Error }>({ key: '' })
  useEffect(() => {
    if (!path) return
    const abort = new AbortController()
    request<T>(path, { signal: abort.signal }).then(
      (data) => {
        if (!abort.signal.aborted) setResult({ key, data })
      },
      (error) => {
        if (!abort.signal.aborted) setResult({ key, error })
      },
    )
    return () => abort.abort()
  }, [key, path])
  return result.key === key ? result : { data: undefined, error: undefined }
}

export const kinds: Record<string, string> = { race: 'Гонка', sprint: 'Спринт', qualifying: 'Квалификация' }
export const states: Record<string, string> = { published: 'Утверждён', draft: 'Черновик' }
export const statuses: Record<string, string> = {
  finished: 'Финиш',
  classified: 'Классифицирован',
  unclassified: 'Не классифицирован',
  dnf: 'Сход',
  dns: 'Не стартовал',
  dsq: 'Дисквалификация',
}
export const titles: Record<Collection, string> = {
  seasons: 'Сезоны',
  rounds: 'Этапы',
  circuits: 'Трассы',
  drivers: 'Пилоты',
  constructors: 'Команды',
  sessions: 'Сессии',
  entries: 'Заявки',
  rules: 'Правила очков',
}
export function show(value: unknown): string {
  if (value === null || value === undefined || value === '') return 'Нет данных'
  if (typeof value === 'boolean') return value ? 'Да' : 'Нет'
  return String(value)
}
export function showField(key: string, value: unknown): string {
  if (key === 'grid' && value === 0) return 'Пит-лейн'
  if (key === 'kind' && value) return kinds[String(value)] || show(value)
  if (key === 'status' && value) return statuses[String(value)] || show(value)
  return show(value)
}
export function time(ms: number | null) {
  if (ms === null || ms === undefined) return 'Нет данных'
  return (
    Math.floor(ms / 60000) +
    ':' +
    String(Math.floor(ms / 1000) % 60).padStart(2, '0') +
    '.' +
    String(ms % 1000).padStart(3, '0')
  )
}
export function label(record: RecordRow) {
  const name = record.name || record.constructor_name
  if (name) return record.year ? record.year + ' · ' + name : String(name)
  if (record.kind) return [record.round_name, kinds[String(record.kind)]].filter(Boolean).join(' · ')
  return '№' + record.id
}
