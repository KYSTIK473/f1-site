import { Link, useParams, useSearchParams } from 'react-router-dom'
import {
  type Collection,
  type Page,
  type RecordRow,
  type Result,
  type Protocol,
  type Session,
  type Standings,
  kinds,
  show,
  showField,
  states,
  time,
  titles,
  url,
  useQuery,
} from '../api'
import { Heading, Notice, Pages, Pending, SeasonSelect, Table } from '../components/common'

const publicCollections: Collection[] = ['seasons', 'rounds', 'drivers', 'constructors', 'circuits']
const fields: Record<string, [string, string][]> = {
  seasons: [
    ['year', 'Год'],
    ['name', 'Чемпионат'],
  ],
  rounds: [
    ['number', 'Этап'],
    ['name', 'Гран-при'],
    ['year', 'Сезон'],
    ['race_date', 'Дата гонки (UTC)'],
    ['circuit_name', 'Трасса'],
  ],
  drivers: [
    ['name', 'Пилот'],
    ['nationality', 'Гражданство'],
  ],
  constructors: [
    ['name', 'Команда'],
    ['predecessor_id', 'Предшественник'],
  ],
  circuits: [
    ['name', 'Трасса'],
    ['country', 'Страна'],
  ],
}
const sorts: Record<string, string[]> = {
  seasons: ['year', 'name'],
  rounds: ['number', 'race_date', 'name'],
  drivers: ['name'],
  constructors: ['name'],
  circuits: ['name'],
}
const sortNames: Record<string, string> = {
  year: 'Год',
  number: 'Номер этапа',
  race_date: 'Дата гонки',
  name: 'Название',
}

const raceDateFormat = new Intl.DateTimeFormat('ru-RU', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
})

function RaceDate({ value }: { value: unknown }) {
  if (typeof value !== 'string' || !value) return <>Нет данных</>
  return <time dateTime={value}>{raceDateFormat.format(new Date(value + 'T00:00:00Z'))}</time>
}

function useListParams() {
  const [params, setParams] = useSearchParams()
  function set(values: Record<string, string>, replace = false) {
    setParams(
      (prev) => {
        const next = new URLSearchParams(prev)
        for (const [key, value] of Object.entries(values)) {
          if (value) next.set(key, value)
          else next.delete(key)
        }
        return next
      },
      { replace },
    )
  }
  return { params, set }
}

function RoundList({ rows }: { rows: RecordRow[] }) {
  return (
    <div className="round-list">
      {rows.map((row) => (
        <Link className="round-line" key={row.id} to={'/catalog/rounds/' + row.id}>
          <span className="round-no">{String(row.number).padStart(2, '0')}</span>
          <span className="round-details">
            <strong>{show(row.name)}</strong>
            <small>
              {show(row.circuit_name)} · <span className="sr-only">Дата гонки: </span>
              <RaceDate value={row.race_date} />
            </small>
          </span>
          <span className="line-arrow" aria-hidden="true">
            ↗
          </span>
        </Link>
      ))}
      <p className="table-note">
        При известном времени старта дата гонки указана по UTC. Для ранних сезонов приведена календарная дата
        из архива.
      </p>
    </div>
  )
}
export function Home() {
  const { params, set } = useListParams()
  const season = params.get('season_id') || ''
  const rounds = useQuery<Page<RecordRow>>(
    season ? url('/rounds', { season_id: season, sort: 'number', limit: 6 }) : null,
  )
  const standings = useQuery<Standings>(
    season ? url('/standings', { season_id: season, group: 'drivers' }) : null,
  )
  const leaders = standings.data?.items.filter((r) => r.rank != null).slice(0, 6) || []
  return (
    <>
      <section className="hero" aria-labelledby="hero-title">
        <div className="hero-inner">
          <h1 id="hero-title">
            Архив
            <br />
            <span>Формулы-1</span>
          </h1>
          <p>
            Результаты Гран-при, протоколы сессий
            <br className="optional-break" /> и зачёты чемпионата.
          </p>
          <a href="#calendar" className="button hero-button">
            Календарь этапов <span aria-hidden="true">↓</span>
          </a>
        </div>
      </section>
      <section className="wrap home-section" id="calendar">
        <div className="section-title">
          <h2>Обзор сезона</h2>
          <SeasonSelect value={season} onChange={(id) => set({ season_id: id }, true)} />
        </div>
        <div className="home-grid">
          <section className="panel">
            <div className="panel-head">
              <h3>Календарь Гран-при</h3>
              <Link to={url('/catalog/rounds', { season_id: season })}>
                Все этапы <span aria-hidden="true">↗</span>
              </Link>
            </div>
            {!season ? (
              <Notice>Выберите доступный сезон. Список появится после импорта данных.</Notice>
            ) : !rounds.data ? (
              <Pending error={rounds.error} />
            ) : rounds.data.items.length ? (
              <RoundList rows={rounds.data.items} />
            ) : (
              <Notice>В этом сезоне пока нет этапов.</Notice>
            )}
          </section>
          <section className="panel">
            <div className="panel-head">
              <h3>Личный зачёт</h3>
              <Link to={url('/standings', { season_id: season })}>
                Весь зачёт <span aria-hidden="true">↗</span>
              </Link>
            </div>
            {!season ? (
              <Notice>Ожидается выбор сезона.</Notice>
            ) : !standings.data ? (
              <Pending error={standings.error} />
            ) : leaders.length ? (
              <Table caption="Лидеры сезона" headers={['Поз.', 'Пилот', 'Очки']}>
                {leaders.map((r) => (
                  <tr key={r.id}>
                    <td className="mono">{show(r.rank)}</td>
                    <td>
                      <Link to={'/catalog/drivers/' + r.id}>{r.name}</Link>
                    </td>
                    <td className="num">
                      {show(r.points)}
                      {r.incomplete && ' *'}
                    </td>
                  </tr>
                ))}
              </Table>
            ) : standings.data.items.length ? (
              <Notice>Недостаточно данных для расчёта мест по правилам этого сезона.</Notice>
            ) : (
              <Notice>Зачёт появится после публикации результатов.</Notice>
            )}
            {leaders.length > 0 && standings.data?.items.some((r) => r.incomplete) && (
              <p className="table-note">* Расчёт по доступным фактам.</p>
            )}
          </section>
        </div>
      </section>
    </>
  )
}
export function Catalog() {
  const { kind = 'seasons' } = useParams()
  if (!publicCollections.includes(kind as Collection)) return <NotFound />
  return <CatalogList key={kind} kind={kind as Collection} />
}
function CatalogList({ kind }: { kind: Collection }) {
  const { params, set } = useListParams()
  const q = params.get('q') || '',
    season = params.get('season_id') || ''
  const options = sorts[kind]
  const defaultSort = kind === 'rounds' && !season ? 'race_date' : options[0]
  const sort = options.includes(params.get('sort') || '') ? params.get('sort')! : defaultSort
  const order = params.get('order') || (kind === 'seasons' || sort === 'race_date' ? 'desc' : 'asc')
  const search = params.toString()
  const offset = Math.max(0, Number(params.get('offset')) || 0)
  const list = useQuery<Page<RecordRow>>(
    url('/' + kind, { q, season_id: kind === 'rounds' ? season : null, sort, order, limit: 20, offset }),
  )
  const columns = fields[kind]
  return (
    <div className="wrap">
      <Heading title="Каталог" />
      <nav aria-label="Разделы каталога" className="tabs">
        {publicCollections.map((key) => (
          <Link
            key={key}
            className={key === kind ? 'active' : ''}
            aria-current={key === kind ? 'page' : undefined}
            to={'/catalog/' + key}
          >
            {titles[key]}
          </Link>
        ))}
      </nav>
      <section className="panel">
        <div className="panel-head">
          <h2>{titles[kind]}</h2>
          {list.data && <span className="count">{list.data.total}</span>}
        </div>
        <div className="toolbar">
          <label>
            Поиск
            <input
              type="search"
              placeholder={kind === 'seasons' ? 'Год или название…' : 'Название или имя…'}
              value={q}
              onChange={(e) => set({ q: e.target.value, offset: '' }, true)}
            />
          </label>
          {kind === 'rounds' && (
            <SeasonSelect all value={season} onChange={(id) => set({ season_id: id, offset: '' })} />
          )}
          <label>
            Сортировка
            <select
              value={sort + '-' + order}
              onChange={(e) => {
                const [sort, order] = e.target.value.split('-')
                set({ sort, order, offset: '' })
              }}
            >
              {options.flatMap((key) =>
                ['asc', 'desc'].map((direction) => (
                  <option key={key + direction} value={key + '-' + direction}>
                    {sortNames[key]} {direction === 'asc' ? '↑' : '↓'}
                  </option>
                )),
              )}
            </select>
          </label>
        </div>
        {!list.data ? (
          <Pending error={list.error} />
        ) : (
          <>
            {list.data.items.length ? (
              <Table caption={titles[kind]} headers={columns.map((c) => c[1])}>
                {list.data.items.map((row) => (
                  <tr key={row.id}>
                    {columns.map(([key], i) => (
                      <td key={key}>
                        {key === 'name' || (kind === 'seasons' && i === 0) ? (
                          <Link to={url('/catalog/' + kind + '/' + row.id, { list: search })}>
                            {show(row[key])}
                          </Link>
                        ) : key === 'predecessor_id' && row[key] != null ? (
                          <Link to={'/catalog/constructors/' + row[key]}>
                            {show(row.predecessor_name ?? 'Команда №' + row[key])}
                          </Link>
                        ) : key === 'race_date' ? (
                          <RaceDate value={row[key]} />
                        ) : (
                          show(row[key])
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
              </Table>
            ) : (
              <Notice>По выбранным условиям записей нет.</Notice>
            )}
            <Pages {...list.data} change={(n) => set({ offset: String(n) })} />
          </>
        )}
      </section>
    </div>
  )
}
export function Detail() {
  const { kind = '', id = '' } = useParams()
  if (!publicCollections.includes(kind as Collection) || !/^\d+$/.test(id)) return <NotFound />
  return <DetailView key={kind + id} kind={kind as Collection} id={id} />
}
interface HistoryRow
  extends Pick<Result, 'driver_id' | 'driver_name' | 'constructor_id' | 'constructor_name' | 'position' | 'status'> {
  year: number
  round_id: number
  round_name: string
  session_id: number
  kind: Session['kind']
}
interface DetailRow extends RecordRow {
  sessions?: Session[]
  history?: HistoryRow[]
  omissions?: { kind: string; reason: string }[]
  successors?: { id: number; name: string }[]
}
function DetailView({ kind, id }: { kind: Collection; id: string }) {
  const [params] = useSearchParams()
  const list = new URLSearchParams(params.get('list') || '')
  const back = '/catalog/' + kind + (list.size ? '?' + list.toString() : '')
  const detail = useQuery<DetailRow>('/' + kind + '/' + id)
  if (!detail.data)
    return (
      <div className="wrap">
        <Heading title={titles[kind]} />
        <Pending error={detail.error} />
      </div>
    )
  const row = detail.data
  return (
    <article className="wrap">
      <Heading title={show(row.name)} back={[back, titles[kind]]}>
        <div className="metadata">
          {fields[kind]
            .filter(([key]) => key !== 'name')
            .map(([key, name]) => (
              <span key={key}>
                {name}{' '}
                <b>
                  {key === 'predecessor_id' && row[key] != null ? (
                    <Link to={'/catalog/constructors/' + row[key]}>
                      {show(row.predecessor_name ?? 'Команда №' + row[key])}
                    </Link>
                  ) : key === 'race_date' ? (
                    <RaceDate value={row[key]} />
                  ) : key === 'circuit_name' ? (
                    <Link to={'/catalog/circuits/' + row.circuit_id}>{show(row[key])}</Link>
                  ) : (
                    show(row[key])
                  )}
                </b>
              </span>
            ))}
          {!!row.successors?.length && (
            <span>
              Преемники{' '}
              {row.successors.map((team, index) => (
                <b key={team.id}>
                  {index > 0 && ', '}
                  <Link to={'/catalog/constructors/' + team.id}>{team.name}</Link>
                </b>
              ))}
            </span>
          )}
        </div>
      </Heading>
      {kind === 'rounds' ? (
        <>
          <RoundProtocol sessions={row.sessions || []} />
          {row.omissions?.map((o, i) => (
            <Notice key={i}>
              {kinds[o.kind] || o.kind}. Протокол пропущен при загрузке архива. {o.reason}
            </Notice>
          ))}
        </>
      ) : kind === 'seasons' ? (
        <SeasonDetails id={id} />
      ) : (
        <History kind={kind} rows={row.history || []} />
      )}
    </article>
  )
}
function SeasonDetails({ id }: { id: string }) {
  const { data, error } = useQuery<Page<RecordRow>>('/rounds?season_id=' + id + '&sort=number&limit=100')
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Календарь этапов</h2>
        <Link to={'/standings?season_id=' + id}>Зачёты ↗</Link>
      </div>
      {!data ? (
        <Pending error={error} />
      ) : data.items.length ? (
        <>
          <RoundList rows={data.items} />
          {data.total > data.items.length && (
            <Link className="block-link" to={'/catalog/rounds?season_id=' + id}>
              Все этапы →
            </Link>
          )}
        </>
      ) : (
        <Notice>Этапов пока нет.</Notice>
      )}
    </section>
  )
}
function historyResult({ kind, position, status }: HistoryRow) {
  if (kind === 'qualifying' || !status || (status === 'finished' && position != null)) return show(position)
  const outcome = showField('status', status)
  return position == null ? outcome : position + ' · ' + outcome
}
function History({ kind, rows }: { kind: Collection; rows: HistoryRow[] }) {
  const showDriver = kind !== 'drivers'
  const showTeam = kind !== 'constructors'
  const { params, set } = useListParams()
  const selected = params.get('year') || ''
  const years = [...new Set(rows.map((row) => String(row.year)))].sort().reverse()
  const year = years.includes(selected) ? selected : ''
  const filtered = rows.filter((row) => !year || String(row.year) === year)
  const limit = 25
  const page = Number(params.get('page'))
  const offset = Number.isInteger(page) && page > 0 && page <= Math.ceil(filtered.length / limit)
    ? (page - 1) * limit
    : 0
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>История выступлений</h2>
        <label>
          Сезон{' '}
          <select
            value={year}
            onChange={(e) => set({ year: e.target.value, page: '' }, true)}
          >
            <option value="">Все сезоны</option>
            {years.map((y) => (
              <option key={y}>{y}</option>
            ))}
          </select>
        </label>
      </div>
      {filtered.length ? (
        <Table
          caption="История выступлений"
          headers={[
            ...(year ? [] : ['Сезон']),
            'Гран-при',
            'Сессия',
            ...(showDriver ? ['Пилот'] : []),
            ...(showTeam ? ['Команда'] : []),
            'Результат',
          ]}
        >
          {filtered.slice(offset, offset + limit).map((r) => (
            <tr key={r.session_id + '-' + r.driver_id}>
              {!year && <td>{show(r.year)}</td>}
              <td>
                <Link to={url('/catalog/rounds/' + r.round_id, { session_id: r.session_id })}>
                  {r.round_name}
                </Link>
              </td>
              <td>{kinds[r.kind]}</td>
              {showDriver && (
                <td>
                  <Link to={'/catalog/drivers/' + r.driver_id}>{r.driver_name}</Link>
                </td>
              )}
              {showTeam && (
                <td>
                  <Link to={'/catalog/constructors/' + r.constructor_id}>{r.constructor_name}</Link>
                </td>
              )}
              <td>{historyResult(r)}</td>
            </tr>
          ))}
        </Table>
      ) : (
        <Notice>Опубликованных выступлений пока нет.</Notice>
      )}
      <Pages
        offset={offset}
        limit={limit}
        total={filtered.length}
        change={(n) => set({ page: n ? String(n / limit + 1) : '' }, true)}
      />
    </section>
  )
}
function RoundProtocol({ sessions }: { sessions: Session[] }) {
  const { params, set } = useListParams()
  const chosen = Number(params.get('session_id'))
  const session =
    sessions.find((s) => s.id === chosen) || sessions.find((s) => s.kind === 'race') || sessions[0]
  const { data, error } = useQuery<Protocol>(
    session?.state === 'published' ? '/sessions/' + session.id + '/protocol' : null,
  )
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Протокол этапа</h2>
      </div>
      {!session ? (
        <Notice>Сессий пока нет.</Notice>
      ) : (
        <>
          <div className="tabs compact" aria-label="Выбор сессии">
            {sessions.map((s) => (
              <button
                key={s.id}
                className={s.id === session.id ? 'active' : ''}
                aria-pressed={s.id === session.id}
                onClick={() => set({ session_id: String(s.id) }, true)}
              >
                {kinds[s.kind]}
              </button>
            ))}
          </div>
          {session.state === 'draft' ? (
            <Notice>Черновик. Результаты будут доступны после утверждения протокола.</Notice>
          ) : data ? (
            <ResultTable protocol={data} />
          ) : (
            <Pending error={error} />
          )}
        </>
      )}
    </section>
  )
}
export function ResultTable({ protocol, select }: { protocol: Protocol; select?: (r: Result) => void }) {
  const qualifying = protocol.session.kind === 'qualifying'
  const segments = (['q1_ms', 'q2_ms', 'q3_ms'] as const).filter(
    (key) => qualifying && protocol.items.some((row) => row[key] != null),
  )
  const columns = [
    'Поз.',
    'Пилот',
    'Команда',
    ...(qualifying
      ? segments.map((key) => key.slice(0, 2).toUpperCase())
      : ['Старт', 'Статус', 'Быстрый круг', 'Очки сезона (пересчёт ' + protocol.modern_year + ')']),
    ...(select ? ['Правка'] : []),
  ]
  if (!protocol.items.length) return <Notice>В протоколе пока нет строк.</Notice>
  return (
    <Table caption={'Протокол · ' + states[protocol.session.state]} headers={columns}>
      {protocol.items.map((r) => (
        <tr key={r.participation_id}>
          <td className="mono">
            {r.position == null && ['dnf', 'dns', 'dsq', 'unclassified'].includes(r.status || '')
              ? '—'
              : show(r.position)}
          </td>
          <td>
            <Link to={'/catalog/drivers/' + r.driver_id}>{r.driver_name}</Link>
          </td>
          <td>
            <Link to={'/catalog/constructors/' + r.constructor_id}>{r.constructor_name}</Link>
          </td>
          {qualifying ? (
            <>
              {segments.map((key) => (
                <td key={key} className="num">
                  {time(r[key])}
                </td>
              ))}
            </>
          ) : (
            <>
              <td className="grid-position">{showField('grid', r.grid)}</td>
              <td>{showField('status', r.status)}</td>
              <td>{show(r.fastest_lap)}</td>
              <td className="points">
                {show(r.historical_points)} <small>({show(r.modern_points)})</small>
              </td>
            </>
          )}
          {select && (
            <td>
              <button onClick={() => select(r)}>Выбрать</button>
            </td>
          )}
        </tr>
      ))}
    </Table>
  )
}
export function NotFound() {
  return (
    <div className="wrap">
      <Heading title="Страница не найдена" />
      <Link className="button" to="/">
        Перейти на главную →
      </Link>
    </div>
  )
}
