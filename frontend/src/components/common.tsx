import { useEffect, useId, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { type Collection, type Page, type RecordRow, label, url, useQuery } from '../api'

export function Notice({ error, children }: { error?: unknown; children?: ReactNode }) {
  if (error)
    return (
      <div className="notice error" role="alert">
        {error instanceof Error ? error.message : String(error)}
      </div>
    )
  return (
    <div className="notice" role="status">
      {children}
    </div>
  )
}
export function Pending({ error }: { error?: Error }) {
  return error ? (
    <Notice error={error} />
  ) : (
    <p className="quiet" role="status">
      Загрузка…
    </p>
  )
}
export function Heading({
  title,
  children,
  back,
}: {
  title: string
  children?: ReactNode
  back?: [string, string]
}) {
  useEffect(() => {
    document.title = title + ' — F1 Stats'
  }, [title])
  return (
    <header className="page-head">
      {back && (
        <Link className="back" to={back[0]}>
          ← {back[1]}
        </Link>
      )}
      <h1>{title}</h1>
      {children}
    </header>
  )
}
export function Table({
  headers,
  children,
  caption,
}: {
  headers: string[]
  children: ReactNode
  caption: string
}) {
  return (
    <div className="table-scroll" tabIndex={0} role="region" aria-label={caption}>
      <table>
        <caption className="sr-only">{caption}</caption>
        <thead>
          <tr>
            {headers.map((h, i) => (
              <th key={i} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}
export function Pages({
  offset,
  limit,
  total,
  change,
}: {
  offset: number
  limit: number
  total: number
  change: (p: number) => void
}) {
  if (total <= limit && offset === 0) return null
  return (
    <nav className="pager" aria-label="Страницы">
      <button type="button" disabled={offset === 0} onClick={() => change(Math.max(0, offset - limit))}>
        ← Назад
      </button>
      <span>
        {total ? Math.min(offset + 1, total) : 0}–{Math.min(offset + limit, total)} из {total}
      </span>
      <button type="button" disabled={offset + limit >= total} onClick={() => change(offset + limit)}>
        Далее →
      </button>
    </nav>
  )
}
export function useDelayed(input: string) {
  const [value, setValue] = useState(input)
  useEffect(() => {
    const timer = setTimeout(() => setValue(input), 230)
    return () => clearTimeout(timer)
  }, [input])
  return value
}
export function SeasonSelect({
  value,
  onChange,
  all = false,
  preferDemo = false,
}: {
  value: string
  onChange: (id: string) => void
  all?: boolean
  preferDemo?: boolean
}) {
  const list = useQuery<Page<RecordRow>>('/seasons?sort=year&order=desc&limit=100')
  // The archive begins in 1950. For installations with more than 100 seasons, expose all pages.
  const [offset, setOffset] = useState(0)
  const [more, setMore] = useState<RecordRow[]>([])
  const next = useQuery<Page<RecordRow>>(
    offset ? '/seasons?sort=year&order=desc&limit=100&offset=' + offset : null,
  )
  useEffect(() => {
    if (next.data)
      setMore((rows) => [...new Map([...rows, ...next.data!.items].map((row) => [row.id, row])).values()])
  }, [next.data])
  const rows = [...(list.data?.items || []), ...more]
  const first = (
    rows.find((row) => (preferDemo ? Number(row.year) === 2099 : Number(row.year) !== 2099)) || rows[0]
  )?.id
  useEffect(() => {
    if (!all && !value && first) onChange(String(first))
  }, [first, value, all, onChange])
  if (list.error || next.error) return <Notice error={list.error || next.error} />
  return (
    <div className="season-control">
      <label className="season-select">
        <span>Сезон</span>
        <select value={value} onChange={(e) => onChange(e.target.value)}>
          <option value="">{all ? 'Все сезоны' : 'Выберите сезон'}</option>
          {rows.map((row) => (
            <option key={row.id} value={row.id}>
              {String(row.year)}
              {Number(row.year) === 2099 ? ' · Демо' : ''}
            </option>
          ))}
        </select>
      </label>
      {list.data && list.data.total > rows.length && (
        <button onClick={() => setOffset(rows.length)}>Ещё сезоны</button>
      )}
    </div>
  )
}

export function EntitySelect({
  collection,
  title,
  value,
  change,
  seasonId,
  roundId,
  required = true,
}: {
  collection: Collection
  title: string
  value: string
  change: (value: string) => void
  seasonId?: string
  roundId?: string
  required?: boolean
}) {
  const [search, setSearch] = useState('')
  const query = useDelayed(search)
  const [offset, setOffset] = useState(0)
  const list = useQuery<Page<RecordRow>>(
    url('/' + collection, { q: query, season_id: seasonId, round_id: roundId, limit: 25, offset }),
  )
  const rows = list.data?.items || []
  const missing = value && !rows.some((row) => String(row.id) === value)
  const selected = useQuery<RecordRow>(missing ? '/' + collection + '/' + value : null)
  const searchId = useId()
  return (
    <fieldset className="lookup">
      <legend>{title}</legend>
      {!['sessions', 'entries'].includes(collection) && (
        <label className="lookup-search" htmlFor={searchId}>
          <span className="sr-only">Поиск — {title}</span>
          <input
            id={searchId}
            placeholder="Поиск…"
            type="search"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value)
              setOffset(0)
            }}
          />
        </label>
      )}
      <select aria-label={title} required={required} value={value} onChange={(e) => change(e.target.value)}>
        <option value="">{required ? 'Выберите из списка' : 'Не указан'}</option>
        {missing && <option value={value}>{selected.data ? label(selected.data) : '№' + value}</option>}
        {rows.map((row) => (
          <option key={row.id} value={row.id}>
            {label(row)}
          </option>
        ))}
      </select>
      {list.error && <Notice error={list.error} />}
      {list.data && <Pages {...list.data} change={setOffset} />}
    </fieldset>
  )
}
