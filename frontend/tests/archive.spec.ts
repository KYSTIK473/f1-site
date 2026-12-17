import { expect, test } from '@playwright/test'

test.skip(process.env.E2E_LIVE_ARCHIVE !== '1', 'Требуется локальный пакет архива F1DB')

test('архив 1950, 2013 и 2024: пропуски, правила очков и история выступлений', async ({ page }) => {
  const cases = [
    { year: 1950, number: 2, winner: 'Juan Manuel Fangio', team: 'Alfa Romeo', points: 'Нет данных (25)' },
    { year: 2013, number: 1, winner: 'Kimi Räikkönen', team: 'Lotus', points: '25 (25)' },
    { year: 2024, number: 1, winner: 'Max Verstappen', team: 'Red Bull', points: '26 (25)' },
  ]
  for (const row of cases) {
    const seasons = await (await page.request.get('/api/seasons?q=' + row.year)).json()
    const season = seasons.items.find((s: { year: number }) => s.year === row.year)
    const rounds = await (await page.request.get('/api/rounds?season_id=' + season.id)).json()
    const round = rounds.items.find((r: { number: number }) => r.number === row.number)
    if (row.year === 1950) {
      const first = rounds.items.find((r: { number: number }) => r.number === 1)
      await page.goto('/catalog/rounds/' + first.id)
      await expect(page.getByText(/совместное вождение/)).toBeVisible()
    }
    await page.goto('/catalog/rounds/' + round.id)
    const win = page.getByRole('row').filter({ has: page.getByRole('link', { name: row.winner }) })
    await expect(win.locator('.points')).toHaveText(row.points)
    await win.getByRole('link', { name: row.winner }).click()
    await expect(page.getByRole('heading', { name: row.winner })).toBeVisible()
    await expect(page.getByRole('table', { name: 'История выступлений' })).toBeVisible()
    await page.goto('/catalog/rounds/' + round.id)
    await win.getByRole('link', { name: row.team }).click()
    await expect(page.getByRole('heading', { name: row.team })).toBeVisible()
    await expect(page.getByRole('table', { name: 'История выступлений' })).toBeVisible()
    await page.goto('/catalog/rounds/' + round.id)
    await page.getByRole('link', { name: round.circuit_name, exact: true }).click()
    await expect(page.getByRole('heading', { name: round.circuit_name })).toBeVisible()
    await expect(page.getByRole('table', { name: 'История выступлений' })).toBeVisible()
  }
})

test('ранний сезон без исторических очков и времени сегментов', async ({ page }) => {
  const seasons = await (await page.request.get('/api/seasons?q=1950')).json()
  const id = seasons.items.find((s: { year: number }) => s.year === 1950).id
  await page.goto('/?season_id=' + id)
  await expect(page.getByText(/Недостаточно данных для расчёта мест/)).toBeVisible()
  await expect(page.getByRole('table', { name: 'Лидеры сезона' })).toHaveCount(0)
  await page.goto('/reports?report=progression&season_id=' + id)
  await expect(page.getByText(/Нет результатов с рассчитанными очками/)).toBeVisible()
  await expect(page.getByRole('table')).toHaveCount(0)
  const rounds = await (await page.request.get('/api/rounds?season_id=' + id)).json()
  const round = rounds.items.find((r: { number: number }) => r.number === 2)
  await page.goto('/catalog/rounds/' + round.id)
  await page.getByRole('button', { name: 'Квалификация' }).click()
  await expect(page.getByRole('link', { name: 'Juan Manuel Fangio' })).toBeVisible()
  await expect(page.getByRole('columnheader', { name: /^Q[123]$/ })).toHaveCount(0)
})
