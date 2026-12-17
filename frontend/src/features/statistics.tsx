import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ApiError, type Standings, request, show, showField, url, useQuery } from '../api'
import { Heading, Notice, Pages, Pending, SeasonSelect, Table } from '../components/common'

function useFilters() {
  const [params, setParams] = useSearchParams()
  function update(key: string, value: string) {
    setParams(
      (previous) => {
        const next = new URLSearchParams(previous)
        next.set(key, value)
        return next
      },
      { replace: true },
    )
  }
  return { params, update }
}
export function Championship() {
  const { params, update } = useFilters()
  const season = params.get('season_id') || ''
  const group = params.get('group') === 'constructors' ? 'constructors' : 'drivers'
  const list = useQuery<Standings>(season ? url('/standings', { season_id: season, group }) : null)
  return (
    <div className="wrap">
      <Heading title="Зачёты чемпионата" />
      <div className="section-title">
        <div className="tabs compact">
          {[
            ['drivers', 'Личный зачёт'],
            ['constructors', 'Кубок конструкторов'],
          ].map(([k, t]) => (
            <button
              key={k}
              className={k === group ? 'active' : ''}
              aria-pressed={k === group}
              onClick={() => update('group', k)}
            >
              {t}
            </button>
          ))}
        </div>
        <SeasonSelect value={season} onChange={(id) => update('season_id', id)} />
      </div>
      <section className="panel">
        {!season ? (
          <Notice>Для показа зачёта нужен сезон.</Notice>
        ) : !list.data ? (
          <Pending error={list.error} />
        ) : !list.data.items.length ? (
          <Notice>Опубликованных результатов пока нет.</Notice>
        ) : (
          <Table
            caption="Зачёт чемпионата"
            headers={[
              'Место',
              group === 'drivers' ? 'Пилот' : 'Команда',
              'Очки сезона',
              'Пересчёт ' + list.data.modern_year,
              'Полнота',
            ]}
          >
            {list.data.items.map((r) => (
              <tr key={r.id}>
                <td className="mono">{show(r.rank)}</td>
                <td>
                  <Link to={'/catalog/' + group + '/' + r.id}>{r.name}</Link>
                </td>
                <td className="num">{show(r.points)}</td>
                <td className="num">{show(r.modern_points)}</td>
                <td>{r.incomplete ? 'Частичные данные' : 'Полные данные'}</td>
              </tr>
            ))}
          </Table>
        )}
      </section>
      <p className="table-note">
        Зачёт учитывает опубликованные протоколы и полную шкалу дистанции. Регламенты до 2003 года и отдельные
        штрафы чемпионата для пилотов и команд выходят за пределы расчёта.
      </p>
    </div>
  )
}

interface ReportInfo {
  key: string
  title: string
  description: string
}
interface ReportData {
  columns: { key: string; label: string }[]
  items: Record<string, unknown>[]
  refreshed_at: string | null
  total: number
}
export function Reports() {
  const { params, update } = useFilters()
  const list = useQuery<{ items: ReportInfo[] }>('/reports')
  const active = list.data?.items.find((r) => r.key === params.get('report')) || list.data?.items[0]
  const season = params.get('season_id') || ''
  return (
    <div className="wrap">
      <Heading title="Аналитика" />
      {!list.data ? (
        <Pending error={list.error} />
      ) : !active ? (
        <Notice>Отчётов пока нет.</Notice>
      ) : (
        <>
          <div className="report-filters">
            <label>
              Отчёт
              <select value={active.key} onChange={(e) => update('report', e.target.value)}>
                {list.data.items.map((r) => (
                  <option key={r.key} value={r.key}>
                    {r.title}
                  </option>
                ))}
              </select>
            </label>
            <SeasonSelect value={season} onChange={(id) => update('season_id', id)} />
          </div>
          <ReportView key={active.key + ':' + season} report={active} season={season} />
        </>
      )}
    </div>
  )
}
function reportValue(key: string, row: Record<string, unknown>) {
  const value = row[key]
  if (key === 'gained' && row.grid === 0) return '—'
  if (key === 'change' && value === null && row.place != null) return '—'
  if ((key === 'gained' || key === 'change') && typeof value === 'number' && value > 0) return '+' + value
  return showField(key, value)
}
function ReportView({ report, season }: { report: ReportInfo; season: string }) {
  const [offset, setOffset] = useState(0)
  const limit = 30
  const result = useQuery<ReportData>(
    season ? url('/reports/' + report.key, { season_id: season, offset, limit }) : null,
  )
  const columns = result.data?.columns.filter((column) =>
    report.key !== 'reliability' || column.key !== 'known',
  ) || []
  return (
    <section className="panel">
      <div className="panel-head report-title">
        <div>
          <h2>{report.title}</h2>
          <p>{report.description}</p>
        </div>
      </div>
      {!season ? (
        <Notice>Выберите сезон.</Notice>
      ) : !result.data ? (
        <Pending error={result.error} />
      ) : (
        <>
          {result.data.refreshed_at && (
            <p className="table-note">
              Обновлено {new Date(result.data.refreshed_at).toLocaleString('ru-RU')}
            </p>
          )}
          {result.data.items.length ? (
            <Table caption={report.title} headers={columns.map((c) => c.label)}>
              {result.data.items.map((row, i) => (
                <tr key={i}>
                  {columns.map((c) => (
                    <td key={c.key} className={c.key === 'grid' ? 'grid-position' : undefined}>
                      {reportValue(c.key, row)}
                    </td>
                  ))}
                </tr>
              ))}
            </Table>
          ) : (
            <Notice>
              {report.key === 'progression'
                ? 'Нет результатов с рассчитанными очками по правилам этого сезона.'
                : 'Недостаточно данных для отчёта за этот сезон.'}
            </Notice>
          )}
          <Pages
            offset={offset}
            limit={limit}
            total={result.data.total ?? result.data.items.length}
            change={setOffset}
          />
        </>
      )}
    </section>
  )
}

interface Question {
  id: number | string
  question: string
  options: { id: number; name: string }[]
}
interface Answer {
  correct: boolean
  correct_driver_id: number
  explanation: string
}
export function Game() {
  const [question, setQuestion] = useState<Question>(),
    [answer, setAnswer] = useState<Answer>()
  const [busy, setBusy] = useState(false),
    [error, setError] = useState<unknown>()
  async function next() {
    setBusy(true)
    setError(undefined)
    try {
      setQuestion(await request<Question>('/game/questions', { method: 'POST' }))
      setAnswer(undefined)
    } catch (err) {
      setError(err)
    } finally {
      setBusy(false)
    }
  }
  async function guess(id: number) {
    if (!question) return
    setBusy(true)
    setError(undefined)
    try {
      setAnswer(
        await request<Answer>('/game/questions/' + question.id + '/answer', {
          method: 'POST',
          body: { driver_id: id },
        }),
      )
    } catch (err) {
      setError(err)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="wrap">
      <Heading title="Grill the Grid" />
      <section className="game-card">
        <div className="flag-pattern" aria-hidden="true" />
        <div className="game-content">
          <h2>{question?.question || 'Угадайте пилота'}</h2>
          {!question && <p>Выберите пилота по фактам из опубликованных протоколов чемпионата.</p>}
          {question && (
            <div className="answers">
              {question.options.map((option) => (
                <button
                  key={option.id}
                  disabled={busy || !!answer}
                  className={answer?.correct_driver_id === option.id ? 'correct' : ''}
                  onClick={() => guess(option.id)}
                >
                  {option.name}
                </button>
              ))}
            </div>
          )}
          {answer && (
            <div role="status" className="game-answer">
              <strong>
                {answer.correct
                  ? 'Верно!'
                  : 'Верный ответ — ' +
                    question?.options.find((o) => o.id === answer.correct_driver_id)?.name}
              </strong>
              <p>{answer.explanation}</p>
            </div>
          )}
          {error ? <Notice error={error} /> : null}
          {(!question || answer || (error instanceof ApiError && [404, 409].includes(error.status))) && (
            <button className="primary" disabled={busy} onClick={next}>
              {question ? 'Следующий вопрос →' : 'Начать игру →'}
            </button>
          )}
        </div>
      </section>
    </div>
  )
}
