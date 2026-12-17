import { useState } from 'react'
import { type Page, showField, url, useQuery } from '../api'
import { Notice, Pages, Pending, Table } from '../components/common'
import type { AdminActions } from './admin'

interface Batch {
  id: number
  source: string
  filename: string
  state: string
  created_at: string
  processed: number
  conflicts: number
  error: string | null
}
interface Conflict {
  id: number
  batch_id: number
  entity: string
  entity_id: number
  field: string
  current_value: unknown
  proposed_value: unknown
  state: string
}
const conflictStates: Record<string, string> = {
  open: 'Открытые',
  kept: 'Сохранена правка',
  accepted: 'Принят источник',
}
const batchStates: Record<string, string> = { done: 'Готов', failed: 'Ошибка', running: 'Загрузка' }
export function Imports({ revision, write, busy }: AdminActions) {
  const [batchOffset, setBatchOffset] = useState(0),
    [conflictOffset, setConflictOffset] = useState(0),
    [state, setState] = useState('open')
  const batches = useQuery<Page<Batch>>(
    url('/admin/imports/batches', { offset: batchOffset, limit: 12 }),
    revision,
  )
  const conflicts = useQuery<Page<Conflict>>(
    url('/admin/imports/conflicts', { state, offset: conflictOffset, limit: 12 }),
    revision,
  )
  async function resolve(id: number, decision: string) {
    if (
      await write('/admin/imports/conflicts/' + id + '/resolve', 'POST', { decision }, 'Решение сохранено.')
    )
      setConflictOffset(0)
  }
  return (
    <>
      <section className="panel">
        <div className="panel-head">
          <h2>Очередь расхождений</h2>
          <label>
            Статус
            <select
              value={state}
              onChange={(e) => {
                setState(e.target.value)
                setConflictOffset(0)
              }}
            >
              {Object.entries(conflictStates).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </label>
        </div>
        {!conflicts.data ? (
          <Pending error={conflicts.error} />
        ) : (
          <>
            {conflicts.data.items.length ? (
              <Table
                caption="Расхождения"
                headers={['Пакет', 'Объект и поле', 'Правка администратора', 'Значение источника', 'Решение']}
              >
                {conflicts.data.items.map((c) => (
                  <tr key={c.id}>
                    <td>№{c.batch_id}</td>
                    <td>
                      {c.entity} №{c.entity_id}
                      <br />
                      {c.field === 'grid' ? 'Стартовая позиция' : c.field}
                    </td>
                    <td>{showField(c.field, c.current_value)}</td>
                    <td>{showField(c.field, c.proposed_value)}</td>
                    <td>
                      {c.state === 'open' ? (
                        <div className="actions">
                          <button disabled={busy} onClick={() => resolve(c.id, 'keep')}>
                            Сохранить правку
                          </button>
                          <button disabled={busy} onClick={() => resolve(c.id, 'accept')}>
                            Принять источник
                          </button>
                        </div>
                      ) : (
                        conflictStates[c.state]
                      )}
                    </td>
                  </tr>
                ))}
              </Table>
            ) : (
              <Notice>Расхождений с таким статусом нет.</Notice>
            )}
            <Pages {...conflicts.data} change={setConflictOffset} />
          </>
        )}
      </section>
      <section className="panel">
        <div className="panel-head">
          <h2>Пакеты импорта</h2>
          <button
            className="primary"
            disabled={busy}
            onClick={() =>
              write('/admin/imports/demo', 'POST', undefined, 'Демонстрационный пакет обработан.')
            }
          >
            Загрузить демо-пакет
          </button>
        </div>
        {!batches.data ? (
          <Pending error={batches.error} />
        ) : (
          <>
            {batches.data.items.length ? (
              <Table
                caption="Пакеты импорта"
                headers={['Пакет', 'Дата', 'Источник', 'Файл', 'Статус', 'Записей', 'Конфликтов', 'Ошибка']}
              >
                {batches.data.items.map((b) => (
                  <tr key={b.id}>
                    <td>№{b.id}</td>
                    <td>{new Date(b.created_at).toLocaleString('ru-RU')}</td>
                    <td>{b.source}</td>
                    <td>{b.filename}</td>
                    <td>{batchStates[b.state] || b.state}</td>
                    <td>{b.processed}</td>
                    <td>{b.conflicts}</td>
                    <td>{b.error || '—'}</td>
                  </tr>
                ))}
              </Table>
            ) : (
              <Notice>Пакетов пока нет.</Notice>
            )}
            <Pages {...batches.data} change={setBatchOffset} />
          </>
        )}
      </section>
    </>
  )
}
