import { useState } from 'react'
import {
  type Page,
  type Protocol,
  type RecordRow,
  type Result,
  type Session,
  kinds,
  show,
  states,
  statuses,
  url,
  useQuery,
} from '../api'
import { EntitySelect, Notice, Pages, Pending, SeasonSelect } from '../components/common'
import type { AdminActions } from './admin'
import { ResultTable } from './catalog'

export function ProtocolEditor(actions: AdminActions) {
  const [season, setSeason] = useState(''),
    [round, setRound] = useState(''),
    [session, setSession] = useState('')
  const [roundOffset, setRoundOffset] = useState(0)
  const rounds = useQuery<Page<RecordRow>>(
    season ? url('/rounds', { season_id: season, sort: 'number', limit: 100, offset: roundOffset }) : null,
    actions.revision,
  )
  const activeRound = rounds.data?.items.find((r) => String(r.id) === round) || rounds.data?.items[0]
  const sessions = useQuery<Page<Session>>(
    activeRound ? url('/sessions', { round_id: activeRound.id, limit: 100 }) : null,
    actions.revision,
  )
  const activeSession = sessions.data?.items.find((s) => String(s.id) === session) || sessions.data?.items[0]
  return (
    <>
      <div className="toolbar standalone">
        <SeasonSelect
          preferDemo
          value={season}
          onChange={(id) => {
            setSeason(id)
            setRound('')
            setSession('')
            setRoundOffset(0)
          }}
        />
        <label>
          Этап
          <select
            aria-label="Этап"
            value={activeRound?.id || ''}
            onChange={(e) => {
              setRound(e.target.value)
              setSession('')
            }}
          >
            <option value="">Выберите этап</option>
            {rounds.data?.items.map((r) => (
              <option key={r.id} value={r.id}>
                {show(r.number)} · {show(r.name)}
              </option>
            ))}
          </select>
        </label>
        <label>
          Сессия
          <select
            aria-label="Сессия"
            value={activeSession?.id || ''}
            onChange={(e) => setSession(e.target.value)}
          >
            <option value="">Выберите сессию</option>
            {sessions.data?.items.map((r) => (
              <option key={r.id} value={r.id}>
                {kinds[r.kind]} · {states[r.state]}
              </option>
            ))}
          </select>
        </label>
      </div>
      {rounds.data && <Pages {...rounds.data} change={setRoundOffset} />}
      {rounds.error || sessions.error ? (
        <Notice error={rounds.error || sessions.error} />
      ) : !activeSession ? (
        <Notice>Выберите сезон, этап и сессию с протоколом.</Notice>
      ) : (
        <SessionEditor key={activeSession.id} {...actions} id={activeSession.id} season={season} />
      )}
    </>
  )
}
function SessionEditor({ id, season, revision, busy, write }: AdminActions & { id: number; season: string }) {
  const protocol = useQuery<Protocol>('/sessions/' + id + '/protocol', revision)
  const [selected, setSelected] = useState<Result | null>(null)
  const [version, setVersion] = useState(0)
  function reset() {
    setSelected(null)
    setVersion((v) => v + 1)
  }
  if (!protocol.data) return <Pending error={protocol.error} />
  const draft = protocol.data.session.state === 'draft'
  const path = '/admin/sessions/' + id
  async function action(suffix: string, method: string, message: string) {
    if (await write(path + suffix, method, undefined, message)) reset()
  }
  return (
    <>
      <section className="panel">
        <div className="panel-head">
          <div>
            <h2>{kinds[protocol.data.session.kind]}</h2>
            <span className={'state ' + (draft ? '' : 'published')}>
              {states[protocol.data.session.state]}
            </span>
          </div>
          {draft && (
            <button
              className="primary"
              disabled={busy}
              onClick={() => action('/publish', 'POST', 'Протокол утверждён. Очки пересчитаны.')}
            >
              Утвердить протокол
            </button>
          )}
        </div>
        <ResultTable protocol={protocol.data} select={setSelected} />
      </section>
      {(selected || draft) && (
        <section className="panel padded entry-form">
          <div className="section-title">
            <h2>{selected ? 'Результат · ' + selected.driver_name : 'Добавить результат'}</h2>
            {selected && <button onClick={reset}>{draft ? '+ Новая строка' : 'Закрыть'}</button>}
          </div>
          <ResultForm
            key={String(selected?.participation_id) + '-' + version}
            season={season}
            kind={protocol.data.session.kind}
            selected={selected}
            busy={busy}
            draft={draft}
            save={async (driverId, entryId, values) => {
              const ok = draft
                ? await write(
                    path + '/results',
                    'PUT',
                    { driver_id: driverId, entry_id: entryId, values },
                    'Результат сохранён.',
                  )
                : await write(
                    path + '/results/' + selected!.participation_id,
                    'PATCH',
                    { values },
                    'Исправление опубликовано. Очки пересчитаны.',
                  )
              if (ok) reset()
            }}
            remove={() => {
              if (selected && window.confirm('Удалить результат пилота «' + selected.driver_name + '»?'))
                action('/results/' + selected.participation_id, 'DELETE', 'Строка удалена.')
            }}
            disqualify={() => {
              if (
                selected &&
                window.confirm(
                  'Дисквалифицировать «' + selected.driver_name + '» и пересчитать классификацию?',
                )
              )
                action(
                  '/results/' + selected.participation_id + '/disqualify',
                  'POST',
                  'Дисквалификация опубликована. Классификация и очки пересчитаны.',
                )
            }}
          />
        </section>
      )}
    </>
  )
}
type ValueKey = 'position' | 'grid' | 'q1_ms' | 'q2_ms' | 'q3_ms' | 'status' | 'fastest_lap'
const valueLabels: Record<ValueKey, string> = {
  position: 'Позиция',
  grid: 'Стартовая позиция',
  q1_ms: 'Q1 (мс)',
  q2_ms: 'Q2 (мс)',
  q3_ms: 'Q3 (мс)',
  status: 'Статус',
  fastest_lap: 'Быстрый круг',
}
function ResultForm({
  season,
  kind,
  selected,
  busy,
  draft,
  save,
  remove,
  disqualify,
}: {
  season: string
  kind: Session['kind']
  selected: Result | null
  busy: boolean
  draft: boolean
  save: (driverId: number, entryId: number, values: object) => void
  remove: () => void
  disqualify: () => void
}) {
  const [driver, setDriver] = useState(String(selected?.driver_id || '')),
    [entry, setEntry] = useState(String(selected?.entry_id || ''))
  const keys: ValueKey[] =
    kind === 'qualifying'
      ? ['position', 'q1_ms', 'q2_ms', 'q3_ms']
      : ['position', 'grid', 'status', 'fastest_lap']
  const [pitLane, setPitLane] = useState(selected?.grid === 0)
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(keys.map((k) => [k, k === 'grid' && pitLane ? '' : String(selected?.[k] ?? '')])),
  )
  const change = (key: string, value: string) => setValues((prev) => ({ ...prev, [key]: value }))
  const payload: Record<string, unknown> = {}
  for (const key of keys) {
    const val = key === 'grid' && pitLane ? '0' : values[key]
    const parsed =
      val === '' ? null : key === 'status' ? val : key === 'fastest_lap' ? val === 'true' : Number(val)
    if (!selected || parsed !== selected[key]) payload[key] = parsed
  }
  const entryChanged = !!selected && Number(entry) !== selected.entry_id
  return (
    <form
      className="form-grid"
      onSubmit={(e) => {
        e.preventDefault()
        const detail = Object.keys(payload).length ? payload : { position: selected!.position }
        save(Number(driver), Number(entry), detail)
      }}
    >
      {selected && !draft ? (
        <p>Команда · {selected.constructor_name}</p>
      ) : (
        <div className="form-two">
          {!selected && (
            <EntitySelect collection="drivers" title="Пилот" value={driver} change={setDriver} />
          )}
          <EntitySelect
            collection="entries"
            title="Заявка команды"
            seasonId={season}
            value={entry}
            change={setEntry}
          />
        </div>
      )}
      <div className="form-two">
        {keys.map((key) => key === 'grid' ? (
          <div key={key}>
            <label>
              {valueLabels.grid}
              <input
                type="number"
                min={1}
                placeholder={pitLane ? 'Пит-лейн' : 'Нет данных'}
                disabled={pitLane}
                value={pitLane ? '' : values.grid}
                onChange={(e) => change('grid', e.target.value)}
              />
            </label>
            <label className="pit-lane">
              <input type="checkbox" checked={pitLane} onChange={(e) => setPitLane(e.target.checked)} />
              Старт с пит-лейна
            </label>
          </div>
        ) : (
          <label key={key}>
            {valueLabels[key]}
            {key === 'status' ? (
              <select
                aria-label={valueLabels[key]}
                value={values[key]}
                onChange={(e) => change(key, e.target.value)}
              >
                <option value="">Нет данных</option>
                {Object.entries(statuses).map(([v, t]) => (
                  <option value={v} key={v}>
                    {t}
                  </option>
                ))}
              </select>
            ) : key === 'fastest_lap' ? (
              <select
                aria-label={valueLabels[key]}
                value={values[key]}
                onChange={(e) => change(key, e.target.value)}
              >
                <option value="">Нет данных</option>
                <option value="true">Да</option>
                <option value="false">Нет</option>
              </select>
            ) : (
              <input
                type="number"
                step="1"
                min={1}
                placeholder="Нет данных"
                value={values[key]}
                onChange={(e) => change(key, e.target.value)}
              />
            )}
          </label>
        ))}
      </div>
      <div className="actions">
        <button className="primary" disabled={busy || (!Object.keys(payload).length && !entryChanged)}>
          {draft ? 'Сохранить результат' : 'Опубликовать исправление'}
        </button>
        {selected && draft && (
          <button className="danger" type="button" disabled={busy} onClick={remove}>
            Удалить строку
          </button>
        )}
        {selected && !draft && kind !== 'qualifying' && (
          <button
            className="danger"
            type="button"
            disabled={busy || selected.status === 'dsq'}
            onClick={disqualify}
          >
            Дисквалифицировать
          </button>
        )}
      </div>
    </form>
  )
}
