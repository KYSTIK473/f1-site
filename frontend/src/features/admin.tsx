import { useEffect, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  ApiError,
  type Collection,
  type Page,
  type RecordRow,
  type User,
  kinds,
  label,
  request,
  show,
  showField,
  states,
  titles,
  url,
  useQuery,
} from '../api'
import { EntitySelect, Heading, Notice, Pages, Pending, Table } from '../components/common'
import { ProtocolEditor } from './protocol-editor'
import { Imports } from './imports'

export interface AdminActions {
  revision: number
  busy: boolean
  write: (path: string, method: string, body: unknown, message: string) => Promise<boolean>
}
const panels = { catalog: 'Справочники', protocols: 'Протоколы', imports: 'Импорт', audit: 'Аудит' }
export function Admin() {
  const [user, setUser] = useState<User | null>(),
    [error, setError] = useState<Error>()
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    const abort = new AbortController()
    request<User>('/auth/me', { signal: abort.signal }).then(setUser, (err) => {
      if (abort.signal.aborted) return
      if (err instanceof ApiError && err.status === 401) setUser(null)
      else setError(err)
    })
    return () => abort.abort()
  }, [attempt])
  return (
    <div className="wrap">
      <Heading title="Управление чемпионатом" />
      {error ? (
        <>
          <Notice error={error} />
          <button
            onClick={() => {
              setError(undefined)
              setAttempt((n) => n + 1)
            }}
          >
            Повторить
          </button>
        </>
      ) : user === undefined ? (
        <Pending />
      ) : !user ? (
        <Login onSuccess={setUser} />
      ) : (
        <Dashboard user={user} logout={() => setUser(null)} />
      )}
    </div>
  )
}
function Login({ onSuccess }: { onSuccess: (user: User) => void }) {
  const [error, setError] = useState<unknown>(),
    [busy, setBusy] = useState(false)
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError(undefined)
    try {
      onSuccess(
        await request<User>('/auth/login', {
          method: 'POST',
          body: Object.fromEntries(new FormData(event.currentTarget)),
        }),
      )
    } catch (err) {
      setError(err)
    } finally {
      setBusy(false)
    }
  }
  return (
    <form className="panel padded login" onSubmit={submit}>
      <h2>Вход администратора</h2>
      <label>
        Имя пользователя
        <input name="username" autoComplete="username" required />
      </label>
      <label>
        Пароль
        <input type="password" name="password" autoComplete="current-password" required />
      </label>
      {error ? <Notice error={error} /> : null}
      <button className="primary" disabled={busy}>
        Войти →
      </button>
    </form>
  )
}
function Dashboard({ user, logout }: { user: User; logout: () => void }) {
  const [params, setParams] = useSearchParams()
  const panel = params.get('tab') || 'catalog'
  const [revision, setRevision] = useState(0),
    [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState(''),
    [error, setError] = useState<unknown>()
  async function write(path: string, method: string, body: unknown, message: string) {
    setBusy(true)
    setNotice('')
    setError(undefined)
    try {
      await request(path, { method, body, csrf: user.csrf_token })
      setNotice(message)
      setRevision((n) => n + 1)
      return true
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) logout()
      else {
        setError(err)
        if (err instanceof ApiError && err.status === 409) setRevision((n) => n + 1)
      }
      return false
    } finally {
      setBusy(false)
    }
  }
  const actions = { revision, busy, write }
  return (
    <>
      <div className="admin-bar">
        <nav className="tabs compact" aria-label="Разделы управления">
          {Object.entries(panels).map(([key, title]) => (
            <button
              key={key}
              className={key === panel ? 'active' : ''}
              aria-pressed={key === panel}
              onClick={() => {
                setParams({ tab: key })
                setError(undefined)
                setNotice('')
              }}
            >
              {title}
            </button>
          ))}
        </nav>
        <button
          disabled={busy}
          onClick={async () => {
            if (await write('/auth/logout', 'POST', undefined, '')) logout()
          }}
        >
          Выйти · {user.username}
        </button>
      </div>
      {notice && <Notice>{notice}</Notice>}
      {error ? <Notice error={error} /> : null}
      {panel === 'protocols' ? (
        <ProtocolEditor {...actions} />
      ) : panel === 'imports' ? (
        <Imports {...actions} />
      ) : panel === 'audit' ? (
        <Audit {...actions} />
      ) : (
        <CatalogEditor {...actions} />
      )}
    </>
  )
}

interface Field {
  key: string
  name: string
  type?: 'number' | 'kind' | 'boolean' | 'date'
  optional?: boolean
  ref?: Collection
}
const catalogFields: Partial<Record<Collection, Field[]>> = {
  seasons: [
    { key: 'year', name: 'Год', type: 'number' },
    { key: 'name', name: 'Название' },
    { key: 'rule_id', name: 'Версия правил', ref: 'rules' },
  ],
  rounds: [
    { key: 'season_id', name: 'Сезон', ref: 'seasons' },
    { key: 'circuit_id', name: 'Трасса', ref: 'circuits' },
    { key: 'number', name: 'Номер этапа', type: 'number' },
    { key: 'race_date', name: 'Дата гонки (UTC)', type: 'date', optional: true },
    { key: 'name', name: 'Название' },
  ],
  circuits: [
    { key: 'name', name: 'Название' },
    { key: 'country', name: 'Страна', optional: true },
  ],
  drivers: [
    { key: 'name', name: 'Имя пилота' },
    { key: 'nationality', name: 'Гражданство', optional: true },
  ],
  constructors: [
    { key: 'name', name: 'Название' },
    { key: 'predecessor_id', name: 'Предшественник', ref: 'constructors', optional: true },
  ],
  sessions: [
    { key: 'round_id', name: 'Этап', ref: 'rounds' },
    { key: 'kind', name: 'Тип сессии', type: 'kind' },
    { key: 'full_points', name: 'Полная шкала дистанции', type: 'boolean', optional: true },
  ],
  entries: [
    { key: 'season_id', name: 'Сезон', ref: 'seasons' },
    { key: 'constructor_id', name: 'Команда', ref: 'constructors' },
  ],
}
function CatalogEditor(actions: AdminActions) {
  const [kind, setKind] = useState<Collection>('drivers')
  return (
    <>
      <div className="toolbar standalone">
        <label>
          Справочник
          <select aria-label="Справочник" value={kind} onChange={(e) => setKind(e.target.value as Collection)}>
            {Object.keys(catalogFields).map((k) => (
              <option key={k} value={k}>
                {titles[k as Collection]}
              </option>
            ))}
          </select>
        </label>
      </div>
      <EntityEditor key={kind} kind={kind} {...actions} />
    </>
  )
}
function EntityEditor({ kind, revision, busy, write }: AdminActions & { kind: Collection }) {
  const [search, setSearch] = useState(''),
    [offset, setOffset] = useState(0)
  const [record, setRecord] = useState<RecordRow | null>(null),
    [generation, setGeneration] = useState(0)
  const list = useQuery<Page<RecordRow>>(url('/' + kind, { q: search, offset, limit: 12 }), revision)
  const formFields = catalogFields[kind]!
  function clear() {
    setRecord(null)
    setGeneration((n) => n + 1)
  }
  async function remove() {
    if (record && window.confirm('Удалить запись «' + label(record) + '»?')) {
      if (await write('/admin/' + kind + '/' + record.id, 'DELETE', undefined, 'Запись удалена.')) clear()
    }
  }
  return (
    <div className="admin-grid">
      <section className="panel">
        <div className="panel-head">
          <h2>{titles[kind]}</h2>
          <button onClick={clear}>+ Создать</button>
        </div>
        <div className="toolbar">
          <label>
            Поиск по справочнику
            <input
              type="search"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value)
                setOffset(0)
              }}
            />
          </label>
        </div>
        {!list.data ? (
          <Pending error={list.error} />
        ) : (
          <>
            <ul className="entity-list">
              {list.data.items.map((row) => (
                <li key={row.id}>
                  <button className={record?.id === row.id ? 'selected' : ''} onClick={() => setRecord(row)}>
                    <span className="mono">№{row.id}</span> {label(row)}{' '}
                    {row.state ? '· ' + states[String(row.state)] : ''}
                  </button>
                </li>
              ))}
            </ul>
            {!list.data.items.length && <Notice>Записей нет.</Notice>}
            <Pages {...list.data} change={setOffset} />
          </>
        )}
      </section>
      <section className="panel padded">
        <h2>{record ? 'Редактирование №' + record.id : 'Новая запись'}</h2>
        <CatalogForm
          key={String(record?.id) + '-' + generation}
          fields={formFields}
          record={record}
          busy={busy}
          save={async (values) => {
            if (
              await write(
                '/admin/' + kind + (record ? '/' + record.id : ''),
                record ? 'PATCH' : 'POST',
                values,
                'Изменения сохранены.',
              )
            )
              clear()
          }}
          remove={remove}
        />
      </section>
    </div>
  )
}
function CatalogForm({
  fields,
  record,
  busy,
  save,
  remove,
}: {
  fields: Field[]
  record: RecordRow | null
  busy: boolean
  save: (values: object) => void
  remove: () => void
}) {
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(
      fields.map((f) => [
        f.key,
        String(
          record ? (record[f.key] ?? '') : f.type === 'kind' ? 'race' : f.type === 'boolean' ? 'true' : '',
        ),
      ]),
    ),
  )
  const set = (key: string, value: string) => setValues((prev) => ({ ...prev, [key]: value }))
  const payload: Record<string, unknown> = {}
  for (const field of fields) {
    const value = values[field.key].trim()
    const parsed =
      value === ''
        ? null
        : field.ref || field.type === 'number'
          ? Number(value)
          : field.type === 'boolean'
            ? value === 'true'
            : value
    if (!record || parsed !== (record[field.key] ?? null)) payload[field.key] = parsed
  }
  return (
    <form
      className="form-grid"
      onSubmit={(e) => {
        e.preventDefault()
        save(payload)
      }}
    >
      {fields.map((field) =>
        field.ref ? (
          <EntitySelect
            key={field.key}
            collection={field.ref}
            title={field.name}
            value={values[field.key]}
            required={!field.optional}
            change={(v) => set(field.key, v)}
          />
        ) : (
          <label key={field.key}>
            {field.name}
            {field.type === 'kind' ? (
              <select value={values[field.key]} onChange={(e) => set(field.key, e.target.value)}>
                {Object.entries(kinds).map(([k, t]) => (
                  <option key={k} value={k}>
                    {t}
                  </option>
                ))}
              </select>
            ) : field.type === 'boolean' ? (
              <select value={values[field.key]} onChange={(e) => set(field.key, e.target.value)}>
                <option value="">Нет данных</option>
                <option value="true">Да</option>
                <option value="false">Нет</option>
              </select>
            ) : (
              <input
                type={field.type || 'text'}
                min={field.type === 'number' ? 1 : undefined}
                required={!field.optional}
                value={values[field.key]}
                onChange={(e) => set(field.key, e.target.value)}
              />
            )}
          </label>
        ),
      )}
      <div className="actions">
        <button className="primary" disabled={busy || !Object.keys(payload).length}>
          {record ? 'Сохранить' : 'Создать запись'}
        </button>
        {record && (
          <button className="danger" type="button" disabled={busy} onClick={remove}>
            Удалить
          </button>
        )}
      </div>
    </form>
  )
}

interface AuditRow {
  id: number
  entity: string
  entity_id: number
  operation: string
  actor: string
  before_data: unknown
  after_data: unknown
  created_at: string
}
function auditValue(key: string, value: unknown) {
  return key === 'grid' && value === 0 ? showField(key, value) : value
}
function Audit({ revision, busy, write }: AdminActions) {
  const [limit, setLimit] = useState(50)
  const result = useQuery<{ items: AuditRow[] }>('/admin/audit?limit=' + limit, revision)
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Журнал аудита</h2>
        <button
          disabled={busy}
          onClick={() =>
            write('/admin/reports/refresh', 'POST', undefined, 'Карьерная статистика обновлена.')
          }
        >
          Обновить статистику
        </button>
      </div>
      <div className="toolbar">
        <label>
          Последние операции
          <select value={limit} onChange={(e) => setLimit(Number(e.target.value))}>
            {[10, 25, 50, 100].map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </label>
      </div>
      {!result.data ? (
        <Pending error={result.error} />
      ) : !result.data.items.length ? (
        <Notice>Журнал пока пуст.</Notice>
      ) : (
        <Table headers={['Время', 'Автор', 'Операция', 'Объект', 'Изменения']} caption="Журнал аудита">
          {result.data.items.map((r) => (
            <tr key={r.id}>
              <td>{new Date(r.created_at).toLocaleString('ru-RU')}</td>
              <td>{show(r.actor)}</td>
              <td>{show(r.operation)}</td>
              <td>
                {r.entity} №{r.entity_id}
              </td>
              <td>
                <details>
                  <summary>До и после</summary>
                  <b>До</b>
                  <pre>{JSON.stringify(r.before_data, auditValue, 2)}</pre>
                  <b>После</b>
                  <pre>{JSON.stringify(r.after_data, auditValue, 2)}</pre>
                </details>
              </td>
            </tr>
          ))}
        </Table>
      )}
    </section>
  )
}
